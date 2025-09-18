"""
AI Customer Support Chatbot - Chat Service
Handles chat logic, session management, and coordinates with AI service
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os
import time
import uuid
import logging
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Customer Support - Chat Service",
    description="Chat processing and session management service",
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

# Service configuration
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8080")

# Request/Response Models
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: str
    sources: Optional[list] = None

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    user_context: Optional[dict] = None
    include_sources: Optional[bool] = True

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str
    sources: Optional[list] = None
    intent: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    uptime: float

# In-memory session storage (use Redis in production)
chat_sessions = {}
start_time = time.time()

def get_or_create_session(session_id: Optional[str], user_id: Optional[str]) -> str:
    """Get existing session or create new one"""
    if not session_id:
        session_id = str(uuid.uuid4())
    
    if session_id not in chat_sessions:
        chat_sessions[session_id] = {
            "user_id": user_id or "anonymous",
            "created_at": datetime.now().isoformat(),
            "messages": [],
            "context": {}
        }
        logger.info(f"Created new session: {session_id}")
    
    return session_id

def add_message_to_session(session_id: str, role: str, content: str, sources: Optional[list] = None):
    """Add message to session history"""
    if session_id in chat_sessions:
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            sources=sources
        )
        chat_sessions[session_id]["messages"].append(message.dict())

def get_session_context(session_id: str) -> List[dict]:
    """Get conversation context for AI service"""
    if session_id not in chat_sessions:
        return []
    
    messages = chat_sessions[session_id]["messages"]
    # Return last 10 messages for context (adjust as needed)
    return messages[-10:] if len(messages) > 10 else messages

def determine_intent(message: str) -> str:
    """
    Simple intent classification (enhance with ML model if needed)
    """
    message_lower = message.lower()
    
    # Customer support intents
    if any(word in message_lower for word in ["help", "support", "problem", "issue", "trouble"]):
        return "support_request"
    elif any(word in message_lower for word in ["price", "cost", "billing", "payment", "invoice"]):
        return "billing_inquiry"
    elif any(word in message_lower for word in ["product", "feature", "how to", "tutorial", "guide"]):
        return "product_inquiry"
    elif any(word in message_lower for word in ["cancel", "refund", "return", "complaint"]):
        return "complaint"
    elif any(word in message_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
        return "greeting"
    else:
        return "general"

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    uptime = time.time() - start_time
    return HealthResponse(
        status="healthy",
        service="chat-service",
        version="1.0.0",
        uptime=uptime
    )

@app.post("/process", response_model=ChatResponse)
async def process_chat(request: ChatRequest):
    """
    Main chat processing endpoint
    """
    try:
        # Get or create session
        session_id = get_or_create_session(request.session_id, request.user_id)
        
        # Add user message to session
        add_message_to_session(session_id, "user", request.message)
        
        # Determine intent
        intent = determine_intent(request.message)
        logger.info(f"Detected intent: {intent} for message: {request.message[:50]}...")
        
        # Get conversation context
        context = get_session_context(session_id)
        
        # Prepare request for AI service
        ai_request = {
            "message": request.message,
            "context": context,
            "intent": intent,
            "include_sources": request.include_sources,
            "user_context": request.user_context or {}
        }
        
        # Call AI service
        async with httpx.AsyncClient() as client:
            ai_response = await client.post(
                f"{AI_SERVICE_URL}/generate",
                json=ai_request,
                timeout=30.0
            )
            
            if ai_response.status_code != 200:
                logger.error(f"AI service error: {ai_response.status_code} - {ai_response.text}")
                raise HTTPException(
                    status_code=ai_response.status_code,
                    detail=f"AI service error: {ai_response.text}"
                )
            
            ai_data = ai_response.json()
        
        # Add assistant response to session
        add_message_to_session(
            session_id, 
            "assistant", 
            ai_data["response"], 
            ai_data.get("sources")
        )
        
        # Return response
        return ChatResponse(
            response=ai_data["response"],
            session_id=session_id,
            timestamp=datetime.now().isoformat(),
            sources=ai_data.get("sources"),
            intent=intent
        )
        
    except httpx.TimeoutException:
        logger.error("AI service timeout")
        raise HTTPException(status_code=504, detail="AI service timeout")
    except httpx.RequestError as e:
        logger.error(f"AI service connection error: {e}")
        raise HTTPException(status_code=503, detail="AI service unavailable")
    except Exception as e:
        logger.error(f"Unexpected error in chat processing: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/sessions/{session_id}/history")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "messages": chat_sessions[session_id]["messages"],
        "created_at": chat_sessions[session_id]["created_at"]
    }

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session"""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
        return {"message": f"Session {session_id} deleted"}
    else:
        raise HTTPException(status_code=404, detail="Session not found")

@app.get("/sessions")
async def list_sessions():
    """List all active sessions (for debugging/admin)"""
    return {
        "total_sessions": len(chat_sessions),
        "sessions": [
            {
                "session_id": sid,
                "created_at": session["created_at"],
                "message_count": len(session["messages"]),
                "user_id": session["user_id"]
            }
            for sid, session in chat_sessions.items()
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)