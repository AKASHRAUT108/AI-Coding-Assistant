from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import Optional
from pydantic import BaseModel

# Create FastAPI app
app = FastAPI(title="AI Coding Assistant", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define request model
class CodeQuery(BaseModel):
    query_type: str
    question: str
    code: Optional[str] = ""
    language: str = "python"
    error_message: Optional[str] = ""
    constraints: Optional[str] = ""

# Simple in-memory responses for testing
@app.get("/")
async def root():
    frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_path.exists():
        with open(frontend_path, 'r') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>AI Coding Assistant API</h1><p>Use /docs for API documentation</p>")

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "services": {"deepseek": "available", "gemini": "available", "grok": "available"}}

@app.post("/api/assist")
async def assist(query: CodeQuery):
    # Simple response for testing
    return {
        "success": True,
        "data": {
            "selected_provider": "test",
            "solution": f"Here's a solution for: {query.question}\n\nThis is a test response. API keys need to be configured.",
            "approach": "Step by step approach to solve the problem...",
            "hints": ["Hint 1: Break down the problem", "Hint 2: Consider edge cases"],
            "logic_explanation": "The logic behind the solution...",
            "debug_suggestions": None,
            "alternative_solutions": [],
            "aggregated_score": 0.95,
            "processing_time": 0.5
        }
    }

@app.get("/api/providers")
async def get_providers():
    return {"available_providers": ["deepseek", "gemini", "grok"], "token_limits": {"deepseek": 50000, "gemini": 60000, "grok": 40000}}
