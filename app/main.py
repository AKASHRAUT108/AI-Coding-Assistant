from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import os
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.models.schemas import CodeQuery
from app.api.orchestrator import APIOrchestrator
from app.utils.code_executor import executor
from app.utils.database import database

app = FastAPI(title="AI Coding Assistant", version="2.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = APIOrchestrator()

# Serve static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

# New models
class CodeExecutionRequest(BaseModel):
    code: str
    language: str = "python"
    input_data: str = ""

class ComplexityAnalysisRequest(BaseModel):
    code: str
    language: str = "python"

@app.get("/")
async def root():
    """Serve the main HTML page"""
    index_path = frontend_path / "index.html"
    if index_path.exists():
        with open(index_path, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    
    return HTMLResponse(content="<h1>AI Coding Assistant</h1><p>Server is running!</p>")

@app.post("/api/assist")
async def assist(query: CodeQuery, background_tasks: BackgroundTasks):
    """Main endpoint for coding assistance with history tracking"""
    try:
        # Get solution from orchestrator
        result = await orchestrator.get_best_solution(query.dict())
        
        if "error" in result:
            raise HTTPException(status_code=503, detail=result["error"])
        
        # Save to database in background
        background_tasks.add_task(database.save_query, query.dict(), result)
        
        return {
            "success": True,
            "data": result,
            "query_id": len(database.get_history()) + 1
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/execute")
async def execute_code(request: CodeExecutionRequest):
    """Execute code and return output"""
    try:
        if request.language == "python":
            result = await executor.execute_python(request.code, request.input_data)
        elif request.language == "javascript":
            result = await executor.execute_javascript(request.code, request.input_data)
        else:
            return {
                "success": False,
                "error": f"Language {request.language} not supported yet"
            }
        
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/analyze-complexity")
async def analyze_complexity(request: ComplexityAnalysisRequest):
    """Analyze code complexity"""
    try:
        analysis = await executor.analyze_complexity(request.code, request.language)
        return {"success": True, "analysis": analysis}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/history")
async def get_history(limit: int = 50):
    """Get query history"""
    history = database.get_history(limit)
    return {"success": True, "history": history}

@app.get("/api/history/{query_id}")
async def get_query_by_id(query_id: int):
    """Get specific query by ID"""
    query = database.get_query_by_id(query_id)
    if query:
        return {"success": True, "query": query}
    return {"success": False, "error": "Query not found"}

@app.delete("/api/history")
async def clear_history():
    """Clear all history"""
    success = database.clear_history()
    return {"success": success}

@app.get("/api/stats")
async def get_stats():
    """Get usage statistics"""
    stats = database.get_stats()
    return {"success": True, "stats": stats}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "deepseek": "available",
            "gemini": "available",
            "grok": "available"
        },
        "database": "connected",
        "total_queries": len(database.get_history())
    }

@app.get("/api/providers")
async def get_providers():
    """Get available API providers"""
    from app.utils.token_manager import token_manager
    return {
        "available_providers": token_manager.get_available_providers(),
        "token_limits": token_manager.max_tokens,
        "status": "API keys need to be configured in .env file"
    }
