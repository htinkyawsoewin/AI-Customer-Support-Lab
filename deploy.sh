#!/bin/bash

# AI Customer Support Chatbot - Build and Deploy Script
# This script builds all services and deploys to Azure Kubernetes Service

set -e

# Configuration
ACR_NAME="acrchatbotdevv2"
NAMESPACE="ai-chatbot"
IMAGE_TAG="$(date +%Y%m%d-%H%M%S)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 AI Customer Support Chatbot - Build & Deploy${NC}"
echo "=================================================="

# Function to print status
print_status() {
    echo -e "${YELLOW}➤ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check prerequisites
print_status "Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed or not running"
    exit 1
fi

if ! command -v kubectl &> /dev/null; then
    print_error "kubectl is not installed"
    exit 1
fi

if ! command -v az &> /dev/null; then
    print_error "Azure CLI is not installed"
    exit 1
fi

print_success "Prerequisites check passed"

# Login to Azure Container Registry
print_status "Logging into Azure Container Registry..."
az acr login --name $ACR_NAME
print_success "ACR login successful"

# Build and push AI Service
print_status "Building AI Service..."
docker build -t $ACR_NAME.azurecr.io/ai-service:$IMAGE_TAG -t $ACR_NAME.azurecr.io/ai-service:latest ./services/ai-service/
docker push $ACR_NAME.azurecr.io/ai-service:$IMAGE_TAG
docker push $ACR_NAME.azurecr.io/ai-service:latest
print_success "AI Service built and pushed"

# Build and push Chat Service
print_status "Building Chat Service..."
docker build -t $ACR_NAME.azurecr.io/chat-service:$IMAGE_TAG -t $ACR_NAME.azurecr.io/chat-service:latest ./services/chat-service/
docker push $ACR_NAME.azurecr.io/chat-service:$IMAGE_TAG
docker push $ACR_NAME.azurecr.io/chat-service:latest
print_success "Chat Service built and pushed"

# Build and push API Gateway
print_status "Building API Gateway..."
docker build -t $ACR_NAME.azurecr.io/api-gateway:$IMAGE_TAG -t $ACR_NAME.azurecr.io/api-gateway:latest ./services/api-gateway/
docker push $ACR_NAME.azurecr.io/api-gateway:$IMAGE_TAG
docker push $ACR_NAME.azurecr.io/api-gateway:latest
print_success "API Gateway built and pushed"

# Build and push Frontend
print_status "Building Frontend..."
docker build -t $ACR_NAME.azurecr.io/frontend:$IMAGE_TAG -t $ACR_NAME.azurecr.io/frontend:latest ./frontend/
docker push $ACR_NAME.azurecr.io/frontend:$IMAGE_TAG
docker push $ACR_NAME.azurecr.io/frontend:latest
print_success "Frontend built and pushed"

# Deploy to Kubernetes
print_status "Deploying to Kubernetes..."

# Check if namespace exists, create if it doesn't
if ! kubectl get namespace $NAMESPACE &> /dev/null; then
    kubectl create namespace $NAMESPACE
    print_success "Namespace $NAMESPACE created"
fi

# Apply Kubernetes manifests
kubectl apply -f ./k8s/manifests/deployment.yaml
print_success "Kubernetes manifests applied"

# Wait for deployments to be ready
print_status "Waiting for deployments to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/ai-service -n $NAMESPACE
kubectl wait --for=condition=available --timeout=300s deployment/chat-service -n $NAMESPACE
kubectl wait --for=condition=available --timeout=300s deployment/api-gateway -n $NAMESPACE
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n $NAMESPACE

print_success "All deployments are ready!"

# Get service information
print_status "Getting service information..."
echo ""
echo "🌐 Service Endpoints:"
echo "===================="

# Get LoadBalancer IP
LB_IP=$(kubectl get service frontend -n $NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Pending...")
if [ "$LB_IP" != "Pending..." ] && [ -n "$LB_IP" ]; then
    echo "Frontend (LoadBalancer): http://$LB_IP"
else
    echo "Frontend (LoadBalancer): Pending... (run 'kubectl get svc -n $NAMESPACE' to check)"
fi

# Get Ingress information
INGRESS_HOST=$(kubectl get ingress ai-chatbot-ingress -n $NAMESPACE -o jsonpath='{.spec.rules[0].host}' 2>/dev/null || echo "Not configured")
if [ "$INGRESS_HOST" != "Not configured" ]; then
    echo "Frontend (Ingress): https://$INGRESS_HOST"
fi

echo ""
echo "🔍 Useful Commands:"
echo "==================="
echo "Check pods:     kubectl get pods -n $NAMESPACE"
echo "Check services: kubectl get svc -n $NAMESPACE"
echo "Check logs:     kubectl logs -n $NAMESPACE -l app=<service-name>"
echo "Port forward:   kubectl port-forward -n $NAMESPACE svc/frontend 8080:80"

echo ""
print_success "🎉 Deployment completed successfully!"
print_status "Your AI Customer Support Chatbot is now running on AKS with GPT-4!"