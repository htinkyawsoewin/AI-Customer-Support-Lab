# scripts/deploy.sh
#!/bin/bash

# Deployment script for AI Chatbot infrastructure and application
set -e

# Configuration
ENVIRONMENT=${1:-dev}
TERRAFORM_DIR="infra"
HELM_CHART_DIR="k8s/helm/chatbot"

echo "🚀 Deploying AI Chatbot to $ENVIRONMENT environment"

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo "❌ Error: Environment must be 'dev' or 'prod'"
    exit 1
fi

# Check prerequisites
echo "🔍 Checking prerequisites..."

# Check if required tools are installed
command -v terraform >/dev/null 2>&1 || { echo "❌ Terraform not installed"; exit 1; }
command -v az >/dev/null 2>&1 || { echo "❌ Azure CLI not installed"; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not installed"; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "❌ Helm not installed"; exit 1; }

# Check Azure login
az account show >/dev/null 2>&1 || { echo "❌ Not logged into Azure CLI"; exit 1; }

echo "✅ Prerequisites check passed"

# Deploy Infrastructure
echo "🏗️  Deploying infrastructure with Terraform..."

cd $TERRAFORM_DIR

# Initialize Terraform
terraform init

# Validate configuration
terraform validate

# Plan deployment
echo "📋 Planning Terraform deployment..."
terraform plan -var-file=env/${ENVIRONMENT}.tfvars -out=tfplan

# Apply infrastructure
echo "🔨 Applying Terraform configuration..."
#terraform apply tfplan

# Get outputs
echo "📤 Getting infrastructure outputs..."
ACR_LOGIN_SERVER=$(terraform output -raw acr_login_server)
AKS_CLUSTER_NAME=$(terraform output -raw aks_cluster_name)
RESOURCE_GROUP=$(terraform output -raw resource_group_name)
KEY_VAULT_NAME=$(terraform output -raw key_vault_name)

cd ..

# Get AKS credentials
echo "🔑 Getting AKS credentials..."
az aks get-credentials --resource-group $RESOURCE_GROUP --name $AKS_CLUSTER_NAME --overwrite-existing

# Install required addons
echo "🔌 Installing AKS addons..."

# Install CSI driver for Key Vault
kubectl apply -f https://raw.githubusercontent.com/Azure/secrets-store-csi-driver-provider-azure/master/deployment/provider-azure-installer.yaml

# Install NGINX Ingress Controller
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx \
    --namespace ingress-nginx \
    --create-namespace \
    --set controller.service.type=LoadBalancer

# Wait for ingress controller
echo "⏳ Waiting for NGINX Ingress Controller to be ready..."
kubectl wait --namespace ingress-nginx \
    --for=condition=ready pod \
    --selector=app.kubernetes.io/component=controller \
    --timeout=300s

# Build and push Docker images
echo "🐳 Building and pushing Docker images..."

# Login to ACR
az acr login --name ${ACR_LOGIN_SERVER%%.azurecr.io}

# Build and push each service
SERVICES=("api-gateway" "rag-orchestrator" "llm-adapter" "intent-classifier" "faq-indexer")
IMAGE_TAG=$(date +%Y%m%d-%H%M%S)

for service in "${SERVICES[@]}"; do
    echo "Building $service..."
    #docker build -t $ACR_LOGIN_SERVER/$service:$IMAGE_TAG services/$service/
    docker buildx build -t $ACR_LOGIN_SERVER/$service:$IMAGE_TAG services/$service/
    docker push $ACR_LOGIN_SERVER/$service:$IMAGE_TAG
done

# Deploy application with Helm
echo "⚡ Deploying application with Helm..."

# Create namespace
kubectl create namespace chatbot-$ENVIRONMENT --dry-run=client -o yaml | kubectl apply -f -

# Install/upgrade Helm chart
helm upgrade --install chatbot-$ENVIRONMENT $HELM_CHART_DIR \
    --namespace chatbot-$ENVIRONMENT \
    --set image.repository=$ACR_LOGIN_SERVER \
    --set image.tag=$IMAGE_TAG \
    --set azure.keyVault.name=$KEY_VAULT_NAME \
    --set ingress.hosts[0].host=chatbot-$ENVIRONMENT.technexis.io \
    --wait \
    --timeout=10m

# Run post-deployment checks
echo "🔍 Running post-deployment checks..."

# Check pod status
kubectl get pods -n chatbot-$ENVIRONMENT

# Check services
kubectl get services -n chatbot-$ENVIRONMENT

# Check ingress
kubectl get ingress -n chatbot-$ENVIRONMENT

# Wait for pods to be ready
echo "⏳ Waiting for all pods to be ready..."
kubectl wait --for=condition=ready pod --all -n chatbot-$ENVIRONMENT --timeout=300s

# Health check
echo "🏥 Performing health checks..."
sleep 30

# Get ingress IP
INGRESS_IP=$(kubectl get ingress chatbot-$ENVIRONMENT -n chatbot-$ENVIRONMENT -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

if [ ! -z "$INGRESS_IP" ]; then
    echo "🌐 Testing health endpoint at http://$INGRESS_IP/health"
    curl -f "http://$INGRESS_IP/health" || echo "⚠️  Health check failed"
else
    echo "⚠️  Could not determine ingress IP"
fi

echo ""
echo "✅ Deployment completed successfully!"
echo ""
echo "📋 Deployment Summary:"
echo "   Environment: $ENVIRONMENT"
echo "   Resource Group: $RESOURCE_GROUP"
echo "   AKS Cluster: $AKS_CLUSTER_NAME"
echo "   ACR: $ACR_LOGIN_SERVER"
echo "   Image Tag: $IMAGE_TAG"
echo "   Namespace: chatbot-$ENVIRONMENT"
if [ ! -z "$INGRESS_IP" ]; then
echo "   Ingress IP: $INGRESS_IP"
fi
echo ""
echo "🔗 Next steps:"
echo "   1. Configure DNS to point chatbot-$ENVIRONMENT.company.com to $INGRESS_IP"
echo "   2. Upload training documents to the storage account"
echo "   3. Run the FAQ indexer to populate the search index"
echo "   4. Monitor the application using Application Insights"
