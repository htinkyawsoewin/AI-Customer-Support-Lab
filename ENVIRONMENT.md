# 🚀 Environment Configuration Guide

This guide helps you set up the environment variables needed to run the AI Customer Support Chatbot.

## 📋 Quick Start

### 1. Copy the Template
```bash
cp .env.example .env
```

### 2. Edit the Configuration
Open `.env` in your favorite editor and update the values:

```bash
# Use your preferred editor
code .env          # VS Code
nano .env          # Nano
vim .env           # Vim
```

### 3. Validate Configuration
```bash
chmod +x scripts/setup-env.sh
./scripts/setup-env.sh
```

### 4. Deploy
```bash
./scripts/deploy.sh dev
```

## 🔑 Required Configuration

### Claude AI (Required)
```bash
CLAUDE_API_KEY=sk-ant-api03-your-actual-key-here
```
- Get your API key from: https://console.anthropic.com/
- This is the primary LLM for the chatbot

### JWT Secret (Required)
```bash
JWT_SECRET_KEY=your-super-secure-random-string-min-32-characters
```
- Generate a secure random string (at least 32 characters)
- Used for authentication tokens

## 🔧 Optional Configuration

### Azure OpenAI (Fallback LLM)
```bash
AZURE_OPENAI_ENDPOINT=https://your-instance.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

### Azure AI Search (Document Search)
```bash
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_API_KEY=your-key-here
AZURE_SEARCH_INDEX=chatbot-docs
```

### Redis (Production Sessions)
```bash
REDIS_ENABLED=true
REDIS_URL=redis://your-redis:6379
```

## 🛡️ Security Best Practices

### ✅ DO
- Keep `.env` files private (never commit to git)
- Use strong, unique secrets for each environment
- Rotate keys regularly
- Use Azure Key Vault for production
- Enable authentication in production (`AUTH_ENABLED=true`)

### ❌ DON'T
- Commit `.env` files to version control
- Share secrets in plain text
- Use default/weak passwords
- Leave debug mode on in production

## 🌍 Environment-Specific Configurations

### Development
```bash
ENVIRONMENT=dev
AUTH_ENABLED=false
REDIS_ENABLED=false
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

### Staging
```bash
ENVIRONMENT=staging
AUTH_ENABLED=true
REDIS_ENABLED=true
DEBUG_MODE=false
LOG_LEVEL=INFO
```

### Production
```bash
ENVIRONMENT=prod
AUTH_ENABLED=true
REDIS_ENABLED=true
NETWORK_POLICY_ENABLED=true
AZURE_KEYVAULT_ENABLED=true
DEBUG_MODE=false
LOG_LEVEL=WARNING
```

## 🔍 Troubleshooting

### Common Issues

**1. "Claude API key invalid"**
- Verify your API key is correct
- Check you have sufficient credits
- Ensure the key has proper permissions

**2. "Azure services unavailable"**
- Check your Azure subscription is active
- Verify resource endpoints and keys
- Ensure services are deployed in the same region

**3. "Deployment fails with authentication error"**
- Run `az login` to authenticate with Azure
- Check your subscription permissions
- Verify Terraform has necessary permissions

### Validation Commands
```bash
# Check environment setup
./scripts/setup-env.sh

# Test Helm template rendering
helm template k8s/helm/ai-chatbot --debug

# Check Azure CLI authentication
az account show

# Test Docker build
docker build services/api-gateway -t test-build
```

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Validate your environment with `./scripts/setup-env.sh`
3. Review the deployment logs
4. Check Azure resource status in the portal

## 🔗 Related Files

- `.env.example` - Template with all available options
- `scripts/setup-env.sh` - Environment validation script
- `scripts/deploy.sh` - Main deployment script
- `.gitignore` - Ensures secrets aren't committed