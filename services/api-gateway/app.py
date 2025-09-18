from fastapi import FastAPI, HTTPException# services/api-gateway/app.py# services/api-gateway/app.py

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel""""""

from typing import Optional, List, Dict

import httpxAI Customer Support Chatbot - API GatewayAI Customer Support Chatbot - API Gateway

import logging

from datetime import datetime



app = FastAPI(title="AI Customer Support API Gateway")Entry point for all client requests with authentication and routingEntry point for all client requests with authentication and routing



# CORS""""""

app.add_middleware(

    CORSMiddleware,from fastapi import FastAPI, HTTPException, Request, Dependsfrom fastapi import FastAPI, HTTPException, Request, Depends, Header

    allow_origins=["*"],

    allow_credentials=True,from fastapi.middleware.cors import CORSMiddlewarefrom fastapi.middleware.cors import CORSMiddleware

    allow_methods=["*"],

    allow_headers=["*"],from fastapi.responses import JSONResponsefrom fastapi.responses import JSONResponse

)

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentialsfrom fastapi.staticfiles import StaticFiles

# Logging

logging.basicConfig(level=logging.INFO)from pydantic import BaseModelfrom fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

logger = logging.getLogger(__name__)

from typing import Optional, List, Dictfrom pydantic import BaseModel

# Services

CHAT_SERVICE_URL = "http://chat-service:8080"import osfrom typing import Optional, List, Dict



class ChatMessage(BaseModel):import httpximport os

    message: str

    session_id: Optional[str] = Noneimport loggingimport httpx



class ChatResponse(BaseModel):from datetime import datetimeimport logging

    response: str

    session_id: strimport time



@app.get("/health")# Initialize FastAPI appfrom datetime import datetime

async def health():

    return {"status": "healthy", "timestamp": datetime.now().isoformat()}app = FastAPI(



@app.post("/api/chat", response_model=ChatResponse)    title="AI Customer Support Chatbot API Gateway",import osimport logging

async def chat(message: ChatMessage):

    try:    description="Gateway service for AI-powered customer support chatbot",

        async with httpx.AsyncClient(timeout=30.0) as client:

            response = await client.post(    version="1.0.0"import timeimport time

                f"{CHAT_SERVICE_URL}/chat",

                json=message.dict())

            )

            if response.status_code != 200:import loggingimport jwt

                raise HTTPException(status_code=500, detail="Chat service error")

            return ChatResponse(**response.json())# Security

    except Exception as e:

        logger.error(f"Error: {str(e)}")security = HTTPBearer(auto_error=False)from typing import Optionalfrom typing import List, Dict, Optional

        raise HTTPException(status_code=500, detail="Internal server error")



@app.get("/api/status")

async def status():# Configure loggingfrom pydantic import BaseModelfrom datetime import datetime

    return {

        "status": "online", logging.basicConfig(level=logging.INFO)

        "timestamp": datetime.now().isoformat()

    }logger = logging.getLogger(__name__)import json



if __name__ == "__main__":

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)# CORS middleware# Configure loggingimport hashlib

app.add_middleware(

    CORSMiddleware,logging.basicConfig(level=logging.INFO)

    allow_origins=["*"],

    allow_credentials=True,logger = logging.getLogger(__name__)# Redis imports (optional)

    allow_methods=["*"],

    allow_headers=["*"],try:

)

app = FastAPI(    import redis

# Environment variables

CHAT_SERVICE_URL = os.getenv("CHAT_SERVICE_URL", "http://chat-service:8080")    title="AI Customer Support - API Gateway",    REDIS_AVAILABLE = True

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8080")

AUTH_ENABLED = os.getenv("AUTH_ENABLED", "false").lower() == "true"    description="API Gateway for AI-powered customer support chatbot",except ImportError:



# Request/Response Models    version="1.0.0"    REDIS_AVAILABLE = False

class ChatMessage(BaseModel):

    message: str)    redis = None

    session_id: Optional[str] = None

    include_sources: Optional[bool] = True



class ChatResponse(BaseModel):# Security# Configure logging

    response: str

    session_id: strsecurity = HTTPBearer(auto_error=False)logging.basicConfig(level=logging.INFO)

    sources: Optional[List[Dict]] = None

    intent: Optional[str] = Nonelogger = logging.getLogger(__name__)



class HealthResponse(BaseModel):# CORS middleware

    status: str

    timestamp: strapp.add_middleware(app = FastAPI(title="AI Chatbot API Gateway")

    services: Dict[str, str]

    CORSMiddleware,

# HTTP client

http_client = httpx.AsyncClient(timeout=30.0)    allow_origins=["*"],  # Configure properly in production# Configure CORS



async def verify_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):    allow_credentials=True,app.add_middleware(

    """Verify authentication token if auth is enabled"""

    if not AUTH_ENABLED:    allow_methods=["*"],    CORSMiddleware,

        return True

        allow_headers=["*"],    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),

    if not credentials:

        raise HTTPException(status_code=401, detail="Authentication required"))    allow_credentials=True,

    

    # Simple token verification (extend with JWT validation as needed)    allow_methods=["*"],

    token = credentials.credentials

    if not token or token == "":# Trusted hosts middleware    allow_headers=["*"],

        raise HTTPException(status_code=401, detail="Invalid token")

    app.add_middleware()

    return True

    TrustedHostMiddleware,

async def check_service_health(service_url: str) -> str:

    """Check if a service is healthy"""    allowed_hosts=["*"]  # Configure properly in production# Serve static frontend files (optional)

    try:

        async with httpx.AsyncClient(timeout=5.0) as client:)# app.mount("/static", StaticFiles(directory="static"), name="static")

            response = await client.get(f"{service_url}/health")

            if response.status_code == 200:

                return "healthy"

            else:# Service URLs# Service URLs

                return "unhealthy"

    except Exception:CHAT_SERVICE_URL = os.getenv("CHAT_SERVICE_URL", "http://chat-service:8080")RAG_URL = os.getenv("RAG_URL", "http://rag-orchestrator:8080")

        return "unreachable"

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8080")AUTH_ENABLED = os.getenv("AUTH_ENABLED", "false").lower() == "true"

@app.get("/health", response_model=HealthResponse)

async def health_check():

    """Health check endpoint"""

    chat_health = await check_service_health(CHAT_SERVICE_URL)# Request/Response Models# Authentication configuration

    ai_health = await check_service_health(AI_SERVICE_URL)

    class ChatRequest(BaseModel):JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")

    return HealthResponse(

        status="healthy",    message: strJWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

        timestamp=datetime.now().isoformat(),

        services={    session_id: Optional[str] = None

            "chat_service": chat_health,

            "ai_service": ai_health    user_id: Optional[str] = None# Rate limiting configuration

        }

    )    include_sources: Optional[bool] = TrueRATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "60"))



@app.post("/api/chat", response_model=ChatResponse)RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds

async def chat(

    message: ChatMessage,class ChatResponse(BaseModel):

    authenticated: bool = Depends(verify_token)

):    response: str# Redis configuration (fallback to in-memory if not available)

    """Main chat endpoint"""

    try:    session_id: strREDIS_URL = os.getenv("REDIS_URL")

        logger.info(f"Received chat message: {message.message[:100]}...")

            timestamp: str

        # Forward request to chat service

        async with httpx.AsyncClient(timeout=30.0) as client:    sources: Optional[list] = None# Initialize Redis client if available

            response = await client.post(

                f"{CHAT_SERVICE_URL}/chat",    intent: Optional[str] = Noneredis_client = None

                json=message.dict(),

            )if REDIS_AVAILABLE and REDIS_URL:

            

            if response.status_code != 200:class HealthResponse(BaseModel):    try:

                logger.error(f"Chat service error: {response.status_code}")

                raise HTTPException(    status: str        redis_client = redis.from_url(REDIS_URL, decode_responses=True)

                    status_code=response.status_code,

                    detail="Chat service unavailable"    service: str        redis_client.ping()  # Test connection

                )

                version: str        logger.info("Redis connected successfully")

            result = response.json()

            logger.info(f"Chat service response received for session: {result.get('session_id')}")    uptime: float    except Exception as e:

            

            return ChatResponse(**result)    dependencies: dict        logger.warning(f"Redis connection failed: {e}. Using in-memory storage.")

            

    except httpx.TimeoutException:        redis_client = None

        logger.error("Chat service timeout")

        raise HTTPException(status_code=504, detail="Request timeout")# Global variables for tracking

    except Exception as e:

        logger.error(f"Chat endpoint error: {str(e)}")start_time = time.time()# Fallback to in-memory storage

        raise HTTPException(status_code=500, detail="Internal server error")

rate_limit_storage = {}

@app.get("/api/session/{session_id}")

async def get_session(def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):conversation_storage = {}

    session_id: str,

    authenticated: bool = Depends(verify_token)    """

):

    """Get session information"""    Optional authentication - can be enhanced with JWT validation# Security

    try:

        async with httpx.AsyncClient(timeout=10.0) as client:    For now, just extract user info if providedsecurity = HTTPBearer(auto_error=False)

            response = await client.get(f"{CHAT_SERVICE_URL}/session/{session_id}")

                """

            if response.status_code == 404:

                raise HTTPException(status_code=404, detail="Session not found")    if credentials:class ChatRequest(BaseModel):

            elif response.status_code != 200:

                raise HTTPException(status_code=500, detail="Service error")        # TODO: Implement JWT validation    message: str

            

            return response.json()        return {"user_id": "authenticated_user"}    user_id: Optional[str] = None

            

    except httpx.TimeoutException:    return {"user_id": "anonymous"}    session_id: Optional[str] = None

        raise HTTPException(status_code=504, detail="Request timeout")

    except HTTPException:    include_sources: bool = True

        raise

    except Exception as e:@app.get("/health", response_model=HealthResponse)

        logger.error(f"Session endpoint error: {str(e)}")

        raise HTTPException(status_code=500, detail="Internal server error")async def health_check():class ChatResponse(BaseModel):



@app.get("/api/status")    """Health check endpoint with dependency status"""    response: str

async def get_status():

    """Get API status"""    uptime = time.time() - start_time    sources: List[Dict] = []

    return {

        "status": "online",        session_id: str

        "timestamp": datetime.now().isoformat(),

        "version": "1.0.0",    # Check dependencies    timestamp: str

        "auth_enabled": AUTH_ENABLED

    }    dependencies = {}    intent: Optional[str] = None



# Error handlers    

@app.exception_handler(404)

async def not_found_handler(request: Request, exc):    try:class HealthResponse(BaseModel):

    return JSONResponse(

        status_code=404,        async with httpx.AsyncClient() as client:    status: str

        content={"detail": "Endpoint not found"}

    )            # Check Chat Service    service: str



@app.exception_handler(500)            chat_response = await client.get(f"{CHAT_SERVICE_URL}/health", timeout=5.0)    version: str

async def internal_error_handler(request: Request, exc):

    logger.error(f"Internal error: {str(exc)}")            dependencies["chat_service"] = "healthy" if chat_response.status_code == 200 else "unhealthy"    uptime: float

    return JSONResponse(

        status_code=500,    except Exception as e:

        content={"detail": "Internal server error"}

    )        dependencies["chat_service"] = f"error: {str(e)}"# Track service start time



if __name__ == "__main__":    start_time = time.time()

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)    try:

        async with httpx.AsyncClient() as client:# Authentication helpers

            # Check AI Servicedef verify_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[str]:

            ai_response = await client.get(f"{AI_SERVICE_URL}/health", timeout=5.0)    """Verify JWT token and return user_id if valid"""

            dependencies["ai_service"] = "healthy" if ai_response.status_code == 200 else "unhealthy"    if not AUTH_ENABLED:

    except Exception as e:        return "anonymous-user"

        dependencies["ai_service"] = f"error: {str(e)}"    

        if not credentials:

    return HealthResponse(        if AUTH_ENABLED:

        status="healthy",            raise HTTPException(status_code=401, detail="Authentication required")

        service="api-gateway",        return "anonymous-user"

        version="1.0.0",    

        uptime=uptime,    try:

        dependencies=dependencies        payload = jwt.decode(credentials.credentials, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])

    )        user_id = payload.get("sub")

        if user_id is None:

@app.post("/chat", response_model=ChatResponse)            raise HTTPException(status_code=401, detail="Invalid token")

async def chat(        return user_id

    request: ChatRequest,    except jwt.PyJWTError:

    current_user: dict = Depends(get_current_user)        raise HTTPException(status_code=401, detail="Invalid token")

):

    """def get_current_user(user_id: str = Depends(verify_token)) -> str:

    Main chat endpoint - routes to chat service    """Get current authenticated user"""

    """    return user_id

    try:

        # Add user context to request@app.get("/", response_model=HealthResponse)

        chat_data = request.dict()async def root():

        chat_data["user_context"] = current_user    """Root endpoint with service information"""

            return HealthResponse(

        # Forward to chat service        status="healthy",

        async with httpx.AsyncClient() as client:        service="api-gateway",

            response = await client.post(        version="1.0.0",

                f"{CHAT_SERVICE_URL}/process",        uptime=time.time() - start_time

                json=chat_data,    )

                timeout=30.0

            )@app.get("/health", response_model=HealthResponse)

            async def health_check():

            if response.status_code != 200:    """Health check endpoint for Kubernetes probes - simplified to avoid circular dependencies"""

                logger.error(f"Chat service error: {response.status_code} - {response.text}")    health_issues = []

                raise HTTPException(    

                    status_code=response.status_code,    # Only check Redis connection if configured (don't check downstream services)

                    detail=f"Chat service error: {response.text}"    if redis_client:

                )        try:

                        redis_client.ping()

            return response.json()        except Exception as e:

                        health_issues.append(f"Redis connection failed: {str(e)}")

    except httpx.TimeoutException:    

        logger.error("Chat service timeout")    # Return appropriate status

        raise HTTPException(status_code=504, detail="Chat service timeout")    if health_issues:

    except httpx.RequestError as e:        raise HTTPException(

        logger.error(f"Chat service connection error: {e}")            status_code=503, 

        raise HTTPException(status_code=503, detail="Chat service unavailable")            detail={"status": "unhealthy", "issues": health_issues}

    except Exception as e:        )

        logger.error(f"Unexpected error in chat: {e}")    

        raise HTTPException(status_code=500, detail="Internal server error")    return HealthResponse(

        status="healthy",

@app.get("/sessions/{session_id}/history")        service="api-gateway",

async def get_chat_history(        version="1.0.0",

    session_id: str,        uptime=time.time() - start_time

    current_user: dict = Depends(get_current_user)    )

):

    """Get chat history for a session"""@app.get("/health/full", response_model=HealthResponse)

    try:async def full_health_check():

        async with httpx.AsyncClient() as client:    """Full health check including dependent services"""

            response = await client.get(    health_issues = []

                f"{CHAT_SERVICE_URL}/sessions/{session_id}/history",    

                timeout=10.0    # Check dependent services

            )    try:

                    rag_health = requests.get(f"{RAG_URL}/health", timeout=5)

            if response.status_code != 200:        if rag_health.status_code != 200:

                raise HTTPException(            health_issues.append("RAG service unhealthy")

                    status_code=response.status_code,    except requests.exceptions.RequestException as e:

                    detail=f"Failed to get chat history: {response.text}"        health_issues.append(f"Cannot reach RAG service: {str(e)}")

                )    

                # Check Redis connection if configured

            return response.json()    if redis_client:

                    try:

    except Exception as e:            redis_client.ping()

        logger.error(f"Error getting chat history: {e}")        except Exception as e:

        raise HTTPException(status_code=500, detail="Failed to get chat history")            health_issues.append(f"Redis connection failed: {str(e)}")

    

@app.middleware("http")    # Return appropriate status

async def log_requests(request: Request, call_next):    if health_issues:

    """Log all requests for monitoring"""        raise HTTPException(

    start_time = time.time()            status_code=503, 

                detail={"status": "unhealthy", "issues": health_issues}

    response = await call_next(request)        )

        

    process_time = time.time() - start_time    return HealthResponse(

    logger.info(        status="healthy",

        f"{request.method} {request.url.path} - "        service="api-gateway",

        f"Status: {response.status_code} - "        version="1.0.0",

        f"Time: {process_time:.4f}s"        uptime=time.time() - start_time

    )    )

    

    return responsedef check_rate_limit(user_id: str) -> bool:

    """Rate limiting with Redis support"""

if __name__ == "__main__":    current_time = time.time()

    import uvicorn    

    uvicorn.run(app, host="0.0.0.0", port=8080)    if redis_client:
        # Redis-based rate limiting
        key = f"rate_limit:{user_id}"
        pipe = redis_client.pipeline()
        
        # Get current data
        data = redis_client.hgetall(key)
        
        if not data:
            # First request
            pipe.hset(key, mapping={"count": 1, "first_request": current_time})
            pipe.expire(key, RATE_LIMIT_WINDOW)
            pipe.execute()
            return True
        
        first_request = float(data.get("first_request", current_time))
        count = int(data.get("count", 0))
        
        if current_time - first_request > RATE_LIMIT_WINDOW:
            # Reset window
            pipe.hset(key, mapping={"count": 1, "first_request": current_time})
            pipe.expire(key, RATE_LIMIT_WINDOW)
            pipe.execute()
            return True
        
        if count >= RATE_LIMIT_REQUESTS:
            return False
        
        # Increment count
        pipe.hincrby(key, "count", 1)
        pipe.execute()
        return True
    
    else:
        # Fallback to in-memory rate limiting
        # Clean up old entries
        for key in list(rate_limit_storage.keys()):
            if current_time - rate_limit_storage[key]["first_request"] > RATE_LIMIT_WINDOW:
                del rate_limit_storage[key]
        
        if user_id not in rate_limit_storage:
            rate_limit_storage[user_id] = {
                "count": 1,
                "first_request": current_time
            }
            return True
        
        user_data = rate_limit_storage[user_id]
        if current_time - user_data["first_request"] > RATE_LIMIT_WINDOW:
            # Reset window
            rate_limit_storage[user_id] = {
                "count": 1,
                "first_request": current_time
            }
            return True
        
        if user_data["count"] >= RATE_LIMIT_REQUESTS:
            return False
        
        user_data["count"] += 1
        return True

def get_or_create_session(user_id: str, session_id: Optional[str]) -> str:
    """Get existing session or create new one with Redis support"""
    if redis_client:
        # Redis-based session management
        if session_id:
            session_data = redis_client.hgetall(f"session:{session_id}")
            if session_data and session_data.get("user_id") == user_id:
                return session_id
        
        # Create new session
        session_id = hashlib.md5(f"{user_id}-{time.time()}".encode()).hexdigest()
        session_data = {
            "user_id": user_id,
            "history": json.dumps([]),
            "created_at": datetime.utcnow().isoformat()
        }
        redis_client.hset(f"session:{session_id}", mapping=session_data)
        redis_client.expire(f"session:{session_id}", 86400)  # 24 hours
        return session_id
    
    else:
        # Fallback to in-memory session management
        if session_id and session_id in conversation_storage:
            return session_id
        
        # Create new session
        session_id = hashlib.md5(f"{user_id}-{time.time()}".encode()).hexdigest()
        conversation_storage[session_id] = {
            "user_id": user_id,
            "history": [],
            "created_at": datetime.utcnow().isoformat()
        }
        return session_id

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: str = Depends(get_current_user)):
    """
    Main chat endpoint that handles user messages
    """
    try:
        # Use authenticated user ID or provided user ID
        user_id = current_user if AUTH_ENABLED else (request.user_id or f"anonymous-{hashlib.md5(str(time.time()).encode()).hexdigest()[:8]}")
        
        # Rate limiting
        if not check_rate_limit(user_id):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please wait before sending more messages."
            )
        
        # Session management
        session_id = get_or_create_session(user_id, request.session_id)
        session = conversation_storage[session_id]
        
        # Add user message to history
        session["history"].append({
            "role": "user",
            "content": request.message,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Keep only last 10 messages in history
        if len(session["history"]) > 20:
            session["history"] = session["history"][-20:]
        
        # Call RAG orchestrator
        rag_payload = {
            "user_id": user_id,
            "message": request.message,
            "history": session["history"][:-1]  # Exclude current message
        }
        
        logger.info(f"Sending request to RAG orchestrator for user {user_id}")
        
        rag_response = requests.post(
            f"{RAG_URL}/answer",
            json=rag_payload,
            timeout=30
        )
        rag_response.raise_for_status()
        
        rag_data = rag_response.json()
        
        # Add assistant response to history
        session["history"].append({
            "role": "assistant",
            "content": rag_data.get("response", ""),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Prepare response
        response = ChatResponse(
            response=rag_data.get("response", "I couldn't generate a response."),
            sources=rag_data.get("sources", []) if request.include_sources else [],
            session_id=session_id,
            timestamp=datetime.utcnow().isoformat(),
            intent=rag_data.get("intent")
        )
        
        # Log metrics
        logger.info(f"Chat response generated for user {user_id}, session {session_id}")
        
        return response
        
    except requests.exceptions.Timeout:
        logger.error("RAG service timeout")
        raise HTTPException(status_code=504, detail="Service timeout. Please try again.")
    except requests.exceptions.RequestException as e:
        logger.error(f"RAG service error: {str(e)}")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable.")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error.")

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get conversation history for a session"""
    if session_id not in conversation_storage:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = conversation_storage[session_id]
    return {
        "session_id": session_id,
        "user_id": session["user_id"],
        "history": session["history"],
        "created_at": session["created_at"]
    }

@app.delete("/sessions/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session"""
    if session_id in conversation_storage:
        del conversation_storage[session_id]
        return {"message": "Session cleared successfully"}
    
    raise HTTPException(status_code=404, detail="Session not found")

@app.get("/metrics")
async def get_metrics():
    """Basic metrics endpoint"""
    return {
        "uptime_seconds": time.time() - start_time,
        "active_sessions": len(conversation_storage),
        "rate_limit_tracked_users": len(rate_limit_storage)
    }

# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global error handler: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)