from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class CodeQuery(BaseModel):
    """Request model for code-related queries"""
    query: str
    language: Optional[str] = "python"
    context: Optional[str] = None
    ai_provider: Optional[str] = "deepseek"  # deepseek, gemini, or grok

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    session_id: Optional[str] = None
    ai_provider: Optional[str] = "deepseek"

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str
    ai_provider: str
    session_id: str

class CodeGenerationRequest(BaseModel):
    """Request for code generation"""
    description: str
    language: str = "python"
    include_explanations: bool = True

class CodeExplanationRequest(BaseModel):
    """Request for code explanation"""
    code: str
    language: str = "python"
    detailed: bool = False

class DebugRequest(BaseModel):
    """Request for debugging"""
    code: str
    error_message: Optional[str] = None
    language: str = "python"

class APIHealth(BaseModel):
    """Health check response"""
    status: str
    version: str
    available_ais: List[str]
