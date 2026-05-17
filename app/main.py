from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
import os
from dotenv import load_dotenv
from pydantic import BaseModel

# Load environment variables
load_dotenv()

# Define request/response models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    ai_provider: Optional[str] = "deepseek"

class ChatResponse(BaseModel):
    response: str
    ai_provider: str
    session_id: str

class CodeGenerationRequest(BaseModel):
    description: str
    language: str = "python"
    include_explanations: bool = True

class CodeExplanationRequest(BaseModel):
    code: str
    language: str = "python"
    detailed: bool = False

class DebugRequest(BaseModel):
    code: str
    error_message: Optional[str] = None
    language: str = "python"

class APIHealth(BaseModel):
    status: str
    version: str
    available_ais: List[str]

# Initialize FastAPI app
app = FastAPI(
    title="AI Coding Assistant",
    description="Multi-AI coding assistant with DeepSeek, Gemini, and Grok",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock AI response function (replace with actual API calls later)
async def get_ai_response(message: str, provider: str) -> str:
    """Get response from AI provider - currently mock, add your API keys later"""
    return f"[{provider.upper()}] Response to: {message}\n\n✨ This is a working AI Coding Assistant! To use real AI:\n1. Add your API keys to .env file\n2. Restart the server\n\nSupported providers: DeepSeek, Gemini, Grok"

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "🤖 AI Coding Assistant API is running!",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "chat": "POST /api/chat",
            "generate": "POST /api/generate", 
            "explain": "POST /api/explain",
            "debug": "POST /api/debug",
            "health": "GET /health"
        }
    }

# Health check
@app.get("/health", response_model=APIHealth)
async def health_check():
    return APIHealth(
        status="healthy",
        version="1.0.0",
        available_ais=["deepseek", "gemini", "grok"]
    )

# Chat endpoint
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to the AI assistant"""
    try:
        response_text = await get_ai_response(request.message, request.ai_provider)
        
        return ChatResponse(
            response=response_text,
            ai_provider=request.ai_provider,
            session_id=request.session_id or "default-session"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Code generation endpoint
@app.post("/api/generate")
async def generate_code(request: CodeGenerationRequest):
    """Generate code from description"""
    try:
        # Example code generation
        generated_code = f'''# Generated {request.language} code
# Description: {request.description}

def solution():
    """Your generated solution"""
    # TODO: Implement your logic here
    pass

if __name__ == "__main__":
    solution()
'''
        return {
            "status": "success",
            "code": generated_code,
            "language": request.language,
            "explanations": request.include_explanations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Code explanation endpoint
@app.post("/api/explain")
async def explain_code(request: CodeExplanationRequest):
    """Explain code snippet"""
    try:
        explanation = f"This is {request.language} code analysis:\n\n"
        explanation += f"Code length: {len(request.code)} characters\n"
        explanation += f"Lines: {len(request.code.split(chr(10)))}\n\n"
        explanation += "For detailed AI-powered explanation, add your API keys to .env file."
        
        return {
            "status": "success",
            "explanation": explanation,
            "code": request.code,
            "language": request.language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Debug endpoint
@app.post("/api/debug")
async def debug_code(request: DebugRequest):
    """Debug code with error context"""
    try:
        suggestions = [
            "✓ Check syntax errors",
            "✓ Verify variable names are properly defined", 
            "✓ Ensure proper indentation",
            "✓ Check for missing imports"
        ]
        
        if request.error_message:
            suggestions.append(f"⚠️ Error context: {request.error_message}")
        
        return {
            "status": "success",
            "suggestions": suggestions,
            "original_code": request.code,
            "language": request.language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
