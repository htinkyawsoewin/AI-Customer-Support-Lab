#!/bin/bash
# scripts/setup-backend.sh
# Create Terraform backend resources

set -e

# Configuration
RESOURCE_GROUP_NAME="rg-terraform-state"
LOCATION="Australia East"
CONTAINER_NAME="tfstate"

# Generate unique storage account name (must be globally unique)
STORAGE_ACCOUNT_NAME="sttfstatechatbot$(openssl rand -hex 3)"

echo "🚀 Setting up Terraform backend..."
echo "Resource Group: $RESOURCE_GROUP_NAME"
echo "Storage Account: $STORAGE_ACCOUNT_NAME"
echo "Location: $LOCATION"

# Check if Azure CLI is logged in
if ! az account show > /dev/null 2>&1; then
    echo "❌ Please login to Azure CLI first:"
    echo "   az login"
    exit 1
fi

# Create resource group
echo "📦 Creating resource group..."
az group create \
    --name "$RESOURCE_GROUP_NAME" \
    --location "$LOCATION" \
    --output table

# Create storage account
echo "💾 Creating storage account..."
az storage account create \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --name "$STORAGE_ACCOUNT_NAME" \
    --sku Standard_LRS \
    --encryption-services blob \
    --https-only true \
    --min-tls-version TLS1_2 \
    --allow-blob-public-access false \
    --output table

# Wait for storage account to be ready
echo "⏳ Waiting for storage account to be ready..."
sleep 30

# Get storage account key
echo "🔑 Getting storage account key..."
ACCOUNT_KEY=$(az storage account keys list \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --account-name "$STORAGE_ACCOUNT_NAME" \
    --query '[0].value' \
    --output tsv)

if [ -z "$ACCOUNT_KEY" ]; then
    echo "❌ Failed to get storage account key"
    exit 1
fi

# Create blob container
echo "📁 Creating blob container..."
az storage container create \
    --name "$CONTAINER_NAME" \
    --account-name "$STORAGE_ACCOUNT_NAME" \
    --account-key "$ACCOUNT_KEY" \
    --public-access off \
    --output table

echo ""
echo "✅ Backend setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Update your infra/main.tf backend configuration:"
echo ""
echo "backend \"azurerm\" {"
echo "  resource_group_name  = \"$RESOURCE_GROUP_NAME\""
echo "  storage_account_name = \"$STORAGE_ACCOUNT_NAME\""
echo "  container_name       = \"$CONTAINER_NAME\""
echo "  key                  = \"chatbot.terraform.tfstate\""
echo "}"
echo ""
echo "2. Run terraform init to initialize with the backend"
echo "3. Continue with terraform plan and apply"
echo ""

# Save configuration to file for reference
cat > backend-config.txt << EOF
# Terraform Backend Configuration
# Add this to your infra/main.tf:

backend "azurerm" {
  resource_group_name  = "$RESOURCE_GROUP_NAME"
  storage_account_name = "$STORAGE_ACCOUNT_NAME"
  container_name       = "$CONTAINER_NAME"
  key                  = "chatbot.terraform.tfstate"
}
EOF

echo "📝 Configuration saved to backend-config.txt"