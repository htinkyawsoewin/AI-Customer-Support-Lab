# AI Customer Support Chatbot - Build and Deploy Script (PowerShell)
# This script builds all services and deploys to Azure Kubernetes Service

param(
    [string]$AcrName = "acrchatbotdevv2",
    [string]$Namespace = "ai-chatbot",
    [string]$ImageTag = (Get-Date -Format "yyyyMMdd-HHmmss"),
    [switch]$SkipBuild = $false,
    [switch]$Force = $false
)

$ErrorActionPreference = "Stop"

# Colors for output
function Write-Status {
    param([string]$Message)
    Write-Host "➤ $Message" -ForegroundColor Yellow
}

function Write-Success {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-ErrorCustom {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

Write-Host "🚀 AI Customer Support Chatbot - Build & Deploy" -ForegroundColor Green
Write-Host "=================================================="

try {
    # Check prerequisites
    Write-Status "Checking prerequisites..."

    $dockerVersion = docker --version 2>$null
    if (-not $dockerVersion) {
        throw "Docker is not installed or not running"
    }

    $kubectlVersion = kubectl version --client 2>$null
    if (-not $kubectlVersion) {
        throw "kubectl is not installed"
    }

    $azVersion = az version 2>$null
    if (-not $azVersion) {
        throw "Azure CLI is not installed"
    }

    Write-Success "All prerequisites are available"

    # Get Azure OpenAI configuration from environment
    $azureOpenAiEndpoint = $env:AZURE_OPENAI_ENDPOINT
    $azureOpenAiApiKey = $env:AZURE_OPENAI_API_KEY
    $azureOpenAiDeployment = if ($env:AZURE_OPENAI_DEPLOYMENT) { $env:AZURE_OPENAI_DEPLOYMENT } else { "gpt-4" }

    if (-not $azureOpenAiEndpoint -or -not $azureOpenAiApiKey) {
        throw "Azure OpenAI environment variables not set. Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY"
    }

    Write-Success "Azure OpenAI configuration found"

    # Login to Azure (if needed)
    Write-Status "Checking Azure login..."
    $azAccount = az account show 2>$null
    if (-not $azAccount) {
        Write-Status "Logging into Azure..."
        az login
    }
    Write-Success "Azure login verified"

    # Login to ACR
    Write-Status "Logging into Azure Container Registry..."
    az acr login --name $AcrName

    if (-not $SkipBuild) {
        Write-Host ""
        Write-Status "Building Docker images..."

        # Define services and their paths
        $services = @{
            "ai-service" = "services/ai-service"
            "chat-service" = "services/chat-service"
            "api-gateway" = "services/api-gateway"
            "frontend" = "frontend"
        }

        foreach ($service in $services.GetEnumerator()) {
            $serviceName = $service.Key
            $servicePath = $service.Value
            $imageName = "$AcrName.azurecr.io/$serviceName"
            $fullImageName = "$imageName`:$ImageTag"

            Write-Status "Building $serviceName..."
            
            if (Test-Path $servicePath) {
                docker build -t $fullImageName $servicePath
                if ($LASTEXITCODE -ne 0) {
                    throw "Failed to build $serviceName"
                }

                Write-Status "Pushing $serviceName to ACR..."
                docker push $fullImageName
                if ($LASTEXITCODE -ne 0) {
                    throw "Failed to push $serviceName"
                }

                Write-Success "$serviceName built and pushed successfully"
            } else {
                Write-ErrorCustom "Service path $servicePath not found"
                throw "Service path $servicePath not found"
            }
        }
    }

    Write-Host ""
    Write-Status "Deploying to Kubernetes..."

    # Create namespace if it doesn't exist
    kubectl get namespace $Namespace 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Status "Creating namespace $Namespace..."
        kubectl create namespace $Namespace
    }

    # Create Azure OpenAI secret
    Write-Status "Creating Azure OpenAI secret..."
    kubectl delete secret azure-openai-secret -n $Namespace --ignore-not-found=true
    kubectl create secret generic azure-openai-secret -n $Namespace `
        --from-literal=endpoint=$azureOpenAiEndpoint `
        --from-literal=api-key=$azureOpenAiApiKey `
        --from-literal=deployment=$azureOpenAiDeployment

    # Update Kubernetes manifests with image tag
    Write-Status "Updating Kubernetes manifests..."
    
    $manifestContent = Get-Content "k8s/manifests/deployment.yaml" -Raw
    $manifestContent = $manifestContent -replace 'acrchatbotdevv2\.azurecr\.io/([^:]+):latest', "acrchatbotdevv2.azurecr.io/`$1:$ImageTag"
    $manifestContent | Set-Content "k8s/manifests/deployment-updated.yaml"

    # Apply Kubernetes manifests
    Write-Status "Applying Kubernetes manifests..."
    kubectl apply -f "k8s/manifests/deployment-updated.yaml" -n $Namespace

    # Wait for deployments to be ready
    Write-Status "Waiting for deployments to be ready..."
    $deployments = @("ai-service", "chat-service", "api-gateway", "frontend")
    
    foreach ($deployment in $deployments) {
        Write-Status "Waiting for $deployment to be ready..."
        kubectl wait --for=condition=available deployment/$deployment -n $Namespace --timeout=300s
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorCustom "Deployment $deployment failed to become ready"
            throw "Deployment $deployment failed"
        }
    }

    Write-Host ""
    Write-Success "All deployments are ready!"

    # Get service information
    Write-Status "Getting service information..."
    kubectl get svc -n $Namespace

    Write-Host ""
    Write-Host "🔍 Useful Commands:" -ForegroundColor Cyan
    Write-Host "==================="
    Write-Host "Check pods:     kubectl get pods -n $Namespace"
    Write-Host "Check services: kubectl get svc -n $Namespace"
    Write-Host "Check logs:     kubectl logs -n $Namespace -l app=<service-name>"
    Write-Host "Port forward:   kubectl port-forward -n $Namespace svc/frontend 8080:80"
    Write-Host "Delete all:     kubectl delete namespace $Namespace"

    Write-Host ""
    Write-Success "🎉 Deployment completed successfully!"
    Write-Status "Your AI Customer Support Chatbot is now running on AKS with GPT-4!"
    
} catch {
    Write-ErrorCustom "Deployment failed: $($_.Exception.Message)"
    exit 1
}