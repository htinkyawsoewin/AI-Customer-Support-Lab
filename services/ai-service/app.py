"""
AI Customer Support Chatbot - AI Service
Azure OpenAI GPT-4 integration with customer support specialization
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import AzureOpenAI
import os
import time
import logging
from typing import Optional, List, Dict
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Customer Support - AI Service",
    description="Azure OpenAI GPT-4 service for customer support",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

# Initialize Azure OpenAI client
azure_openai_client = None
if AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY:
    try:
        azure_openai_client = AzureOpenAI(
            api_key=AZURE_OPENAI_API_KEY,
            api_version=AZURE_OPENAI_API_VERSION,
            azure_endpoint=AZURE_OPENAI_ENDPOINT
        )
        logger.info("Azure OpenAI client initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Azure OpenAI client: {e}")
else:
    logger.warning("Azure OpenAI credentials not provided")

# Request/Response Models
class AIRequest(BaseModel):
    message: str
    context: Optional[List[Dict]] = []
    intent: Optional[str] = "general"
    include_sources: Optional[bool] = True
    user_context: Optional[Dict] = {}

class AIResponse(BaseModel):
    response: str
    model: str
    tokens_used: Optional[int] = None
    sources: Optional[List[Dict]] = None
    confidence: Optional[float] = None

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    uptime: float
    ai_model_available: bool

# Global variables
start_time = time.time()

# Customer Support System Prompt
CUSTOMER_SUPPORT_SYSTEM_PROMPT = """
You are an AI customer support assistant for a technology company. Your role is to:

1. **Be Helpful & Professional**: Always maintain a friendly, professional, and empathetic tone
2. **Understand Context**: Use conversation history to provide personalized responses
3. **Provide Solutions**: Offer practical, step-by-step solutions when possible
4. **Ask Clarifying Questions**: When information is unclear, ask specific questions
5. **Escalate When Needed**: Suggest human support for complex issues you cannot resolve
6. **Stay On Topic**: Focus on customer support and company-related inquiries
7. **Be Accurate**: Only provide information you're confident about

**Response Guidelines:**
- Keep responses concise but complete (2-3 paragraphs max for most queries)
- Use bullet points for step-by-step instructions
- Include relevant next steps or follow-up actions
- If you cannot help with something, explain why and suggest alternatives

**Intent-Specific Responses:**
- **Support Request**: Provide troubleshooting steps and solutions
- **Billing Inquiry**: Help with payment, invoicing, and subscription questions
- **Product Inquiry**: Explain features, capabilities, and usage guidance
- **Complaint**: Show empathy, acknowledge the issue, and offer resolution paths
- **Greeting**: Be welcoming and ask how you can help today

Current conversation context will be provided to help you give personalized responses.
"""

def build_conversation_messages(message: str, context: List[Dict], intent: str) -> List[Dict]:
    """Build the conversation messages for GPT-4"""
    messages = [
        {
            "role": "system",
            "content": f"{CUSTOMER_SUPPORT_SYSTEM_PROMPT}\n\nCurrent Intent: {intent}"
        }
    ]
    
    # Add conversation history (last few messages for context)
    for msg in context[-5:]:  # Last 5 messages for context
        if msg.get("role") in ["user", "assistant"]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
    
    # Add current user message
    messages.append({
        "role": "user",
        "content": message
    })
    
    return messages

def generate_mock_sources(intent: str, message: str) -> List[Dict]:
    """Generate relevant mock sources based on intent"""
    sources = []
    
    if intent == "support_request":
        sources = [
            {"title": "Troubleshooting Guide", "content": "Step-by-step solutions for common issues"},
            {"title": "FAQ Database", "content": "Frequently asked questions and answers"}
        ]
    elif intent == "billing_inquiry":
        sources = [
            {"title": "Billing FAQ", "content": "Common billing questions and policies"},
            {"title": "Payment Methods", "content": "Accepted payment options and procedures"}
        ]
    elif intent == "product_inquiry":
        sources = [
            {"title": "Product Documentation", "content": "Feature descriptions and usage guides"},
            {"title": "User Manual", "content": "Comprehensive product information"}
        ]
    
    return sources

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint with AI model availability"""
    uptime = time.time() - start_time
    ai_available = azure_openai_client is not None
    
    return HealthResponse(
        status="healthy",
        service="ai-service",
        version="1.0.0",
        uptime=uptime,
        ai_model_available=ai_available
    )

@app.post("/generate", response_model=AIResponse)
async def generate_response(request: AIRequest):
    """
    Generate AI response using Azure OpenAI GPT-4
    """
    try:
        if not azure_openai_client:
            # Fallback response when AI is not available
            logger.warning("Azure OpenAI not available, returning fallback response")
            
            fallback_responses = {
                "support_request": "I understand you need help with an issue. While I'm currently unable to access our AI system, I'd be happy to connect you with a human support agent who can assist you right away.",
                "billing_inquiry": "For billing questions, I recommend checking your account dashboard or contacting our billing team directly. They can provide the most up-to-date information about your account.",
                "product_inquiry": "I'd love to help you learn more about our products! Please check our documentation or speak with our sales team for detailed product information.",
                "greeting": "Hello! Welcome to our customer support. How can I help you today?",
                "general": "Thank you for reaching out! While I'm currently experiencing technical difficulties, our support team is available to help you with any questions or concerns."
            }
            
            response_text = fallback_responses.get(request.intent, fallback_responses["general"])
            
            return AIResponse(
                response=response_text,
                model="fallback",
                sources=generate_mock_sources(request.intent, request.message) if request.include_sources else None
            )
        
        # Build conversation messages
        messages = build_conversation_messages(
            request.message,
            request.context,
            request.intent
        )
        
        logger.info(f"Sending request to GPT-4 with {len(messages)} messages")
        
        # Call Azure OpenAI GPT-4
        completion = azure_openai_client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=messages,
            max_tokens=500,  # Reasonable limit for customer support responses
            temperature=0.7,  # Balanced creativity and consistency
            top_p=0.9,
            frequency_penalty=0.3,  # Reduce repetitive responses
            presence_penalty=0.3
        )
        
        response_text = completion.choices[0].message.content
        tokens_used = completion.usage.total_tokens if completion.usage else None
        
        logger.info(f"GPT-4 response generated successfully, tokens used: {tokens_used}")
        
        # Generate sources if requested
        sources = None
        if request.include_sources:
            sources = generate_mock_sources(request.intent, request.message)
        
        return AIResponse(
            response=response_text,
            model=AZURE_OPENAI_DEPLOYMENT,
            tokens_used=tokens_used,
            sources=sources,
            confidence=0.9  # High confidence for GPT-4 responses
        )
        
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        
        # Return helpful error response
        error_response = (
            "I apologize, but I'm experiencing technical difficulties right now. "
            "Please try again in a moment, or I can connect you with a human agent "
            "who can help you immediately."
        )
        
        return AIResponse(
            response=error_response,
            model="error_fallback",
            confidence=0.5
        )

@app.post("/test")
async def test_ai_connection():
    """Test endpoint to verify AI service connectivity"""
    if not azure_openai_client:
        raise HTTPException(status_code=503, detail="Azure OpenAI client not initialized")
    
    try:
        # Simple test message
        completion = azure_openai_client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, this is a test. Please respond with 'Test successful'."}
            ],
            max_tokens=50,
            temperature=0.1
        )
        
        response_text = completion.choices[0].message.content
        tokens_used = completion.usage.total_tokens if completion.usage else None
        
        return {
            "status": "success",
            "response": response_text,
            "model": AZURE_OPENAI_DEPLOYMENT,
            "tokens_used": tokens_used
        }
        
    except Exception as e:
        logger.error(f"AI test failed: {e}")
        raise HTTPException(status_code=500, detail=f"AI test failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)