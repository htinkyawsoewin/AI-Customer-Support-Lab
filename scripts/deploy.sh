#!/bin/bash
set -e

ENVIRONMENT=${1:-dev}
TERRAFORM_DIR="infra"
HELM_CHART_DIR="k8s/helm/ai-chatbot"
NAMESPACE="ai-chatbot"

echo "🚀 Deploying AI Chatbot to $ENVIRONMENT environment"

# Environment variables (set these before running)
echo "🔧 Checking environment variables..."
if [ -z "$CLAUDE_API_KEY" ]; then
  echo "⚠️  CLAUDE_API_KEY not set. Using dummy key (change in production)"
fi
if [ -z "$JWT_SECRET_KEY" ]; then
  echo "⚠️  JWT_SECRET_KEY not set. Using default (change in production)"
fi

# Prerequisite checks
command -v terraform >/dev/null 2>&1 || { echo "❌ Terraform not installed"; exit 1; }
command -v az >/dev/null 2>&1 || { echo "❌ Azure CLI not installed"; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not installed"; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "❌ Helm not installed"; exit 1; }
command -v docker >/dev/null 2>&1 || { echo "❌ Docker not installed"; exit 1; }

az account show >/dev/null 2>&1 || { echo "❌ Not logged into Azure CLI"; exit 1; }

echo "✅ Prerequisites check passed"

# Deploy infrastructure
cd $TERRAFORM_DIR
terraform init
terraform validate
terraform plan -var-file=env/${ENVIRONMENT}.tfvars -out=tfplan
terraform apply -auto-approve tfplan
cd ..

# Get AKS credentials
AKS_RG=$(terraform -chdir=$TERRAFORM_DIR output -raw resource_group_name)
AKS_NAME=$(terraform -chdir=$TERRAFORM_DIR output -raw aks_cluster_name)
az aks get-credentials --resource-group "$AKS_RG" --name "$AKS_NAME" --overwrite-existing

# Build and push Docker images
ACR_NAME=$(terraform -chdir=$TERRAFORM_DIR output -raw acr_name)
IMAGE_TAG=$(date +%Y%m%d-%H%M%S)
SERVICES=("api-gateway" "rag-orchestrator" "llm-adapter" "intent-classifier" "faq-indexer")

az acr login --name $ACR_NAME

for service in "${SERVICES[@]}"; do
  docker build -t $ACR_NAME.azurecr.io/$service:$IMAGE_TAG services/$service
  docker push $ACR_NAME.azurecr.io/$service:$IMAGE_TAG
done

# Deploy with Helm
helm upgrade --install ai-chatbot $HELM_CHART_DIR \
  --namespace $NAMESPACE --create-namespace \
  --set image.registry=$ACR_NAME.azurecr.io \
  --set image.tag=$IMAGE_TAG \
  --set azure.claude.enabled=true \
  --set azure.claude.apiKey="${CLAUDE_API_KEY:-dummy-key-change-me}" \
  --set azure.claude.model="claude-3-sonnet-20240229" \
  --set auth.enabled=false \
  --set auth.jwtSecretKey="${JWT_SECRET_KEY:-change-this-in-production}" \
  --set redis.enabled=false \
  --set redis.url="${REDIS_URL:-redis://redis:6379}" \
  --set rateLimit.requests=60 \
  --set rateLimit.window=60 \
  --set networkPolicy.enabled=false \
  --set apiGateway.name=api-gateway \
  --set ragOrchestrator.name=rag-orchestrator \
  --set intentClassifier.name=intent-classifier \
  --set global.namespace=$NAMESPACE

# Wait for all pods to be ready
echo "⏳ Waiting for all pods to be ready..."
kubectl wait --for=condition=Ready pods --all -n $NAMESPACE --timeout=300s

# Get API Gateway service IP
echo "🔍 Getting API Gateway endpoint..."
API_GW_SVC="api-gateway"

# First try LoadBalancer IP
API_GW_IP=$(kubectl get svc $API_GW_SVC -n $NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "")

# If no LoadBalancer IP, try external IP
if [ -z "$API_GW_IP" ]; then
  API_GW_IP=$(kubectl get svc $API_GW_SVC -n $NAMESPACE -o jsonpath='{.spec.externalIPs[0]}' 2>/dev/null || echo "")
fi

# If still no IP, try ingress
if [ -z "$API_GW_IP" ]; then
  API_GW_IP=$(kubectl get ingress -n $NAMESPACE -o jsonpath='{.items[0].status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "")
fi

# Fallback to port-forward for testing
if [ -z "$API_GW_IP" ]; then
  echo "⚠️ No external IP found. Using port-forward for testing..."
  kubectl port-forward svc/$API_GW_SVC -n $NAMESPACE 8080:80 &
  PORT_FORWARD_PID=$!
  sleep 5
  API_GW_ENDPOINT="localhost:8080"
else
  API_GW_ENDPOINT="$API_GW_IP"
fi

echo "🌐 API Gateway Endpoint: $API_GW_ENDPOINT"

# End-to-end test: health check
echo "🔎 Testing /health endpoint..."
if curl -sf "http://$API_GW_ENDPOINT/health"; then
  echo "✅ /health endpoint OK"
else
  echo "❌ /health endpoint failed"
  kubectl logs -l app=api-gateway -n $NAMESPACE --tail=20
  exit 1
fi

# End-to-end test: chat endpoint
echo "🔎 Testing /chat endpoint..."
CHAT_RESPONSE=$(curl -s -X POST "http://$API_GW_ENDPOINT/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "user_id": "e2e-test"}')

if echo "$CHAT_RESPONSE" | grep -q "response"; then
  echo "✅ /chat endpoint OK"
  echo "Response preview: $(echo $CHAT_RESPONSE | head -c 100)..."
else
  echo "❌ /chat endpoint failed"
  echo "Full response: $CHAT_RESPONSE"
  kubectl logs -l app=api-gateway -n $NAMESPACE --tail=20
  exit 1
fi

# Clean up port-forward if used
if [ ! -z "$PORT_FORWARD_PID" ]; then
  kill $PORT_FORWARD_PID 2>/dev/null || true
fi

echo "🎉 End-to-end deployment and test succeeded!"
echo "📍 Access your chatbot at: http://$API_GW_ENDPOINT"