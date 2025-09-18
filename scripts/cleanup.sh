# scripts/cleanup.sh
#!/bin/bash

# Cleanup script for AI Chatbot resources
set -e

ENVIRONMENT=${1:-dev}
TERRAFORM_DIR="infra"
NAMESPACE="ai-chatbot"

echo "🧹 Cleaning up AI Chatbot $ENVIRONMENT environment"
echo "📋 Target namespace: $NAMESPACE"

# Load environment variables if .env exists
if [ -f ".env" ]; then
    echo "📂 Loading environment variables..."
    export $(grep -v '^#' .env | grep -v '^$' | xargs) 2>/dev/null || true
fi

# Show what will be deleted
echo ""
echo "📋 Resources that will be deleted:"
echo "   • Helm release: ai-chatbot"
echo "   • Kubernetes namespace: $NAMESPACE"
echo "   • All pods, services, and deployments in namespace"
echo "   • Terraform infrastructure (AKS, ACR, etc.)"
echo "   • Docker images in ACR"
echo ""

# Confirm deletion
read -p "⚠️  Are you sure you want to delete all resources? This cannot be undone. (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "❌ Cleanup cancelled"
    exit 1
fi

echo "🚀 Starting cleanup process..."

# Delete Helm release (correct name and namespace)
echo "🗑️  Removing Helm release..."
helm uninstall ai-chatbot --namespace $NAMESPACE || {
    echo "⚠️  Helm release 'ai-chatbot' not found or already deleted"
}

# Show remaining resources before namespace deletion
echo "🔍 Checking remaining resources in namespace..."
kubectl get all -n $NAMESPACE 2>/dev/null || echo "   No resources found or namespace doesn't exist"

# Delete namespace
echo "🗑️  Removing namespace..."
kubectl delete namespace $NAMESPACE --ignore-not-found=true --timeout=120s || {
    echo "⚠️  Timeout or error deleting namespace, continuing..."
}

# Clean up Docker images from ACR (optional)
echo "🐳 Cleaning up Docker images..."
if command -v az >/dev/null 2>&1; then
    # Get ACR name from Terraform if available
    if [ -d "$TERRAFORM_DIR" ] && [ -f "$TERRAFORM_DIR/terraform.tfstate" ]; then
        ACR_NAME=$(terraform -chdir=$TERRAFORM_DIR output -raw acr_name 2>/dev/null || echo "")
        
        if [ ! -z "$ACR_NAME" ]; then
            echo "🗑️  Cleaning up ACR images in $ACR_NAME..."
            
            # Delete images for each service
            SERVICES=("api-gateway" "rag-orchestrator" "llm-adapter" "intent-classifier" "faq-indexer")
            
            for service in "${SERVICES[@]}"; do
                echo "   Deleting images for $service..."
                az acr repository delete --name $ACR_NAME --repository $service --yes 2>/dev/null || {
                    echo "   ⚠️  No images found for $service or already deleted"
                }
            done
        else
            echo "   ⚠️  Could not determine ACR name, skipping image cleanup"
        fi
    else
        echo "   ⚠️  No Terraform state found, skipping ACR cleanup"
    fi
else
    echo "   ⚠️  Azure CLI not found, skipping ACR cleanup"
fi

# Delete Terraform resources
echo "🗑️  Destroying Terraform infrastructure..."
cd $TERRAFORM_DIR

# Validate terraform directory
if [ ! -f "main.tf" ]; then
    echo "❌ No Terraform configuration found in $TERRAFORM_DIR"
    echo "   Skipping infrastructure cleanup"
    cd ..
else
    # Check if terraform state exists
    if [ -f "terraform.tfstate" ] || [ -f ".terraform/terraform.tfstate" ]; then
        echo "   Found Terraform state, proceeding with destroy..."
        
        # Initialize terraform (in case of version changes)
        terraform init -input=false
        
        # Destroy with appropriate var file
        if [ -f "env/${ENVIRONMENT}.tfvars" ]; then
            echo "   Using environment file: env/${ENVIRONMENT}.tfvars"
            terraform destroy -var-file=env/${ENVIRONMENT}.tfvars -auto-approve
        else
            echo "   No environment file found, using default values"
            terraform destroy -auto-approve
        fi
    else
        echo "   ⚠️  No Terraform state found, infrastructure may already be deleted"
    fi
    
    cd ..
fi

# Final verification
echo ""
echo "🔍 Final verification..."

# Check if namespace still exists
if kubectl get namespace $NAMESPACE >/dev/null 2>&1; then
    echo "⚠️  Namespace $NAMESPACE still exists"
    kubectl get all -n $NAMESPACE 2>/dev/null || true
else
    echo "✅ Namespace $NAMESPACE successfully deleted"
fi

# Check Terraform state
if [ -f "$TERRAFORM_DIR/terraform.tfstate" ]; then
    RESOURCES=$(terraform -chdir=$TERRAFORM_DIR show -json 2>/dev/null | jq -r '.values.root_module.resources // [] | length' 2>/dev/null || echo "unknown")
    if [ "$RESOURCES" = "0" ]; then
        echo "✅ All Terraform resources successfully destroyed"
    else
        echo "⚠️  Some Terraform resources may still exist (count: $RESOURCES)"
    fi
fi

echo ""
echo "✅ Cleanup completed!"
echo "💡 If you want to completely start over:"
echo "   • Delete .terraform/ directory: rm -rf $TERRAFORM_DIR/.terraform/"
echo "   • Delete state files: rm -f $TERRAFORM_DIR/terraform.tfstate*"
echo "   • Check Azure portal for any remaining resources"