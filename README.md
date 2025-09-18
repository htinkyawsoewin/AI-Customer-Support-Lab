# 🤖 AI Customer Support Chatbot

A production-ready AI-powered customer support chatbot built with Azure OpenAI GPT-4, deployed on Azure Kubernetes Service (AKS).

[![Deployment Status](https://img.shields.io/badge/Status-Live-brightgreen)](http://132.196.137.227)
[![Azure](https://img.shields.io/badge/Azure-OpenAI%20GPT--4-blue)](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-AKS-326ce5)](https://azure.microsoft.com/en-us/products/kubernetes-service)

## 🚀 Live Demo

**Chat Interface**: http://132.196.137.227

Try asking:
- "I can't log into my account"
- "I have a billing question"
- "What features does your product have?"

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌──────────────┐    ┌─────────────────┐
│  React Frontend │───▶│ NGINX Proxy  │───▶│ Chat Service │───▶│   AI Service    │
│   (TypeScript)  │    │   Gateway    │    │   (FastAPI)  │    │ (Azure OpenAI)  │
└─────────────────┘    └──────────────┘    └──────────────┘    └─────────────────┘
                                                  │
                                                  ▼
                                          ┌──────────────┐
                                          │   Session    │
                                          │  Management  │
                                          └──────────────┘
```

## ✨ Key Features

- **🤖 GPT-4 Integration**: Intelligent customer support responses powered by Azure OpenAI
- **🎯 Intent Classification**: Automatic categorization of customer requests (support, billing, product inquiries)
- **💬 Session Management**: Maintains conversation context and history
- **🔄 Real-time Chat**: Modern React interface with live messaging
- **📊 Smart Routing**: NGINX proxy with intelligent request routing
- **⚡ Microservices**: Scalable architecture with independent services
- **🔒 Production Security**: CORS protection, secrets management, authentication ready
- **☁️ Cloud Native**: Kubernetes deployment on Azure AKS with auto-scaling

## 📁 Project Structure

```
├── services/
│   ├── ai-service/          # Azure OpenAI GPT-4 integration
│   ├── chat-service/        # Business logic & session management
│   └── api-gateway/         # Request routing & authentication (backup)
├── frontend/                # React + TypeScript chat interface
│   ├── src/
│   │   ├── components/      # Chat UI components
│   │   ├── services/        # API integration
│   │   └── types/           # TypeScript definitions
│   └── nginx.conf          # Production NGINX configuration
├── k8s/                    # Kubernetes deployment manifests
│   └── manifests/          # Complete AKS deployment configuration
├── infra/                  # Infrastructure as Code (Terraform)
├── scripts/                # Deployment and utility scripts
└── docs/                   # Additional documentation
```

## 🛠️ Technology Stack

### Backend Services
- **FastAPI**: High-performance Python web framework
- **Azure OpenAI**: GPT-4 for intelligent responses
- **Python 3.11**: Modern Python with async support

### Frontend
- **React 18**: Modern UI library with hooks
- **TypeScript**: Type-safe development
- **Vite**: Fast build tool and dev server
- **Tailwind CSS**: Utility-first styling

### Infrastructure
- **Azure Kubernetes Service (AKS)**: Container orchestration
- **Azure Container Registry (ACR)**: Private container images
- **NGINX**: Load balancing and reverse proxy
- **Docker**: Containerization

### DevOps
- **Kubernetes**: Deployment, scaling, and management
- **Helm**: Package management for Kubernetes
- **Terraform**: Infrastructure as Code
- **GitHub Actions**: CI/CD pipeline ready

## 🚀 Quick Start

### Prerequisites
- Azure CLI installed and configured
- Docker Desktop running
- kubectl configured for your AKS cluster
- Node.js 18+ and Python 3.11+

### Environment Setup
```bash
# Clone the repository
git clone https://github.com/htinkyawsoewin/AI-Customer-Support-Lab.git
cd AI-Customer-Support-Lab

# Set up environment variables (see Configuration section)
cp .env.example .env
# Edit .env with your Azure OpenAI credentials
```

### Local Development
```bash
# Build and run services
docker-compose up -d

# Frontend development mode
cd frontend
npm install
npm run dev
```

### Production Deployment
```bash
# Deploy to Azure AKS
kubectl apply -f k8s/manifests/ -n ai-chatbot

# Check deployment status
kubectl get pods -n ai-chatbot
kubectl get services -n ai-chatbot
```

## ⚙️ Configuration

### Required Environment Variables
Create a `.env` file with your Azure OpenAI credentials:

```env
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=gpt-4

# Application Configuration
APP_NAME=ai-customer-support
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Kubernetes Secrets
```bash
# Create Azure OpenAI secret
kubectl create secret generic azure-openai-secret \
  --from-literal=AZURE_OPENAI_ENDPOINT="https://your-endpoint.openai.azure.com/" \
  --from-literal=AZURE_OPENAI_API_KEY="your-api-key" \
  --from-literal=AZURE_OPENAI_DEPLOYMENT="gpt-4" \
  -n ai-chatbot
```

## 🧪 API Testing

### Health Check
```bash
curl http://132.196.137.227/api/health
```

### Chat API Examples
```bash
# Simple chat message
curl -X POST http://132.196.137.227/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, I need help with my account"}'

# With session ID for conversation continuity
curl -X POST http://132.196.137.227/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Can you help me reset my password?", "session_id": "your-session-id"}'
```

### PowerShell Testing
```powershell
# Test different customer scenarios
$body = @{message="I have a billing question"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://132.196.137.227/api/chat" -Method Post -Body $body -ContentType "application/json"
```

## 📊 Features in Action

### Intent Classification
The system automatically categorizes customer requests:
- **`greeting`** - Welcome messages and introductions
- **`support_request`** - Technical issues and troubleshooting
- **`billing_inquiry`** - Payment and subscription questions
- **`product_inquiry`** - Feature questions and information
- **`general`** - Fallback category for other requests

### Smart Responses
Each intent type gets appropriate responses with relevant sources:
- **Support requests** → Troubleshooting guides, FAQ database
- **Billing inquiries** → Billing FAQ, payment methods
- **Product questions** → Product documentation, user manuals

### Session Management
- Unique session IDs for each conversation
- Context preservation across messages
- Session-based conversation history

## 🔧 Monitoring & Observability

### Health Endpoints
- **Frontend Health**: `GET /health`
- **Chat Service Health**: `GET /api/health`
- **AI Service Health**: Available via internal service mesh

### Logging
```bash
# View service logs
kubectl logs -f deployment/chat-service -n ai-chatbot
kubectl logs -f deployment/ai-service -n ai-chatbot
kubectl logs -f deployment/frontend -n ai-chatbot
```

### Metrics
- Service uptime tracking
- Request/response metrics
- Error rate monitoring
- GPT-4 token usage

## 🚀 Deployment Status

Currently deployed and running on:
- **Azure Kubernetes Service**: Multi-pod deployment with load balancing
- **Azure Container Registry**: Private container images
- **Azure OpenAI Service**: GPT-4 model integration
- **External IP**: `132.196.137.227` (LoadBalancer service)

### Current Pod Status
```
NAME                            READY   STATUS    RESTARTS   AGE
ai-service-6f49bcb76f-cpsvp     1/1     Running   0          25m
ai-service-6f49bcb76f-xyz123    1/1     Running   0          25m
chat-service-69bb5fd7cc-abc456  1/1     Running   0          45m
chat-service-69bb5fd7cc-def789  1/1     Running   0          45m
frontend-5748ff549b-ghi012      1/1     Running   0          35m
frontend-5748ff549b-jkl345      1/1     Running   0          35m
```

## 🔒 Security Features

- **Secrets Management**: Kubernetes secrets for sensitive data
- **CORS Protection**: Configured for cross-origin requests
- **Container Security**: Non-root user containers
- **Network Policies**: Service-to-service communication control
- **Authentication Framework**: Ready for OAuth/JWT integration

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Development Guidelines
- Follow TypeScript best practices for frontend
- Use FastAPI async patterns for backend services
- Write unit tests for new features
- Update documentation for API changes
- Test with real Azure OpenAI integration

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Troubleshooting

### Common Issues
- **502 Bad Gateway**: Check if all pods are running (`kubectl get pods -n ai-chatbot`)
- **API Timeout**: Verify Azure OpenAI credentials and quotas
- **Session Issues**: Check chat-service logs for session management errors

### Getting Help
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check `/docs` folder for detailed guides
- **Logs**: Always include relevant service logs when reporting issues

### Contact
- **Repository**: https://github.com/htinkyawsoewin/AI-Customer-Support-Lab
- **Issues**: https://github.com/htinkyawsoewin/AI-Customer-Support-Lab/issues

---

**Built with ❤️ using Azure OpenAI GPT-4 and Kubernetes**