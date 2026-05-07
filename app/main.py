from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import os
from typing import Optional, List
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

# Request/Response Models
class CodeQuery(BaseModel):
    query_type: str
    question: str
    code: Optional[str] = ""
    language: str = "python"
    error_message: Optional[str] = ""
    constraints: Optional[str] = ""

# Serve static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

@app.get("/")
async def root():
    """Serve the main HTML page"""
    index_path = frontend_path / "index.html"
    if index_path.exists():
        with open(index_path, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    
    # Fallback HTML if frontend doesn't exist
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Coding Assistant</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 { color: #667eea; text-align: center; }
            button {
                background: #667eea;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover { background: #5a67d8; transform: translateY(-2px); }
            textarea, select {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                font-family: monospace;
            }
            .type-buttons {
                display: flex;
                gap: 10px;
                margin: 10px 0;
                flex-wrap: wrap;
            }
            .type-btn {
                padding: 8px 16px;
                background: #f0f0f0;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }
            .type-btn.active {
                background: #667eea;
                color: white;
            }
            #response {
                margin-top: 20px;
                padding: 15px;
                background: #f8f9fa;
                border-radius: 5px;
                display: none;
            }
            .loading {
                text-align: center;
                padding: 20px;
            }
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 0 auto;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 AI Coding Assistant</h1>
            <p style="text-align: center;">Get help from DeepSeek, Gemini, and Grok AI models</p>
            
            <div>
                <label><strong>What do you need?</strong></label>
                <div class="type-buttons">
                    <button class="type-btn" data-type="hint">💡 Hint</button>
                    <button class="type-btn active" data-type="solution">✅ Solution</button>
                    <button class="type-btn" data-type="debug">🐛 Debug</button>
                    <button class="type-btn" data-type="logic">🧠 Logic</button>
                </div>
            </div>
            
            <div>
                <label><strong>Your Question:</strong></label>
                <textarea id="question" rows="3" placeholder="Describe your coding problem..."></textarea>
            </div>
            
            <div>
                <label><strong>Your Code (optional):</strong></label>
                <textarea id="code" rows="5" placeholder="Paste your code here..."></textarea>
            </div>
            
            <div>
                <label><strong>Language:</strong></label>
                <select id="language">
                    <option value="python">Python</option>
                    <option value="javascript">JavaScript</option>
                    <option value="java">Java</option>
                    <option value="cpp">C++</option>
                </select>
            </div>
            
            <button onclick="getHelp()" style="width: 100%; margin-top: 20px;">🚀 Get AI Assistance</button>
            
            <div id="response"></div>
        </div>
        
        <script>
            let currentType = 'solution';
            
            document.querySelectorAll('.type-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    document.querySelectorAll('.type-btn').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    currentType = btn.dataset.type;
                });
            });
            
            async function getHelp() {
                const question = document.getElementById('question').value;
                if (!question) {
                    alert('Please enter your question!');
                    return;
                }
                
                const responseDiv = document.getElementById('response');
                responseDiv.style.display = 'block';
                responseDiv.innerHTML = '<div class="loading"><div class="spinner"></div><p>Querying AI models...</p></div>';
                
                try {
                    const res = await fetch('/api/assist', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            query_type: currentType,
                            question: question,
                            code: document.getElementById('code').value,
                            language: document.getElementById('language').value
                        })
                    });
                    
                    const data = await res.json();
                    if (data.success) {
                        responseDiv.innerHTML = `
                            <div style="background: #e3f2fd; padding: 10px; border-radius: 5px; margin-bottom: 15px;">
                                <strong>✨ Best from: ${data.data.selected_provider}</strong><br>
                                <small>Quality Score: ${(data.data.aggregated_score * 100).toFixed(0)}% | Time: ${data.data.processing_time.toFixed(2)}s</small>
                            </div>
                            <h3>📝 Solution</h3>
                            <pre style="background: #2d2d2d; color: #f8f8f2; padding: 15px; overflow-x: auto;">${escapeHtml(data.data.solution)}</pre>
                            <h3>🎯 Approach</h3>
                            <div style="background: #f0f0f0; padding: 15px; border-radius: 5px;">${escapeHtml(data.data.approach)}</div>
                            <h3>💡 Hints</h3>
                            <ul>${data.data.hints.map(h => `<li>${escapeHtml(h)}</li>`).join('')}</ul>
                            <h3>🧠 Logic</h3>
                            <div style="background: #f0f0f0; padding: 15px; border-radius: 5px;">${escapeHtml(data.data.logic_explanation)}</div>
                        `;
                    } else {
                        responseDiv.innerHTML = `<div style="color: red;">Error: Could not get response</div>`;
                    }
                } catch (error) {
                    responseDiv.innerHTML = `<div style="color: red;">Error: ${error.message}</div>`;
                }
            }
            
            function escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }
        </script>
    </body>
    </html>
    """)

@app.post("/api/assist")
async def assist(query: CodeQuery):
    """Main endpoint for coding assistance"""
    try:
        # Try to use orchestrator if available
        try:
            from app.api.orchestrator import APIOrchestrator
            orchestrator = APIOrchestrator()
            result = await orchestrator.get_best_solution(query.dict())
            return {"success": True, "data": result}
        except ImportError:
            # Fallback mock response if orchestrator not available
            return {
                "success": True,
                "data": {
                    "selected_provider": "Mock AI (Configure API keys in .env)",
                    "solution": f"Solution for: {query.question}\n\nThis is a mock response. To use real AI, add your API keys to .env file:\n\n1. Get DeepSeek API key from platform.deepseek.com\n2. Get Gemini API key from makersuite.google.com\n3. Get Grok API key from x.ai\n\nThen restart the server.",
                    "approach": "1. Analyze the problem\n2. Design algorithm\n3. Implement solution\n4. Test edge cases",
                    "hints": ["Break down the problem", "Consider input/output format", "Test with examples"],
                    "logic_explanation": "The solution logic depends on the specific problem constraints and requirements.",
                    "debug_suggestions": None,
                    "alternative_solutions": [],
                    "aggregated_score": 0.85,
                    "processing_time": 0.1
                }
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "AI Coding Assistant is running!"}

@app.get("/api/providers")
async def get_providers():
    """Get available API providers"""
    return {
        "available_providers": ["deepseek", "gemini", "grok"],
        "token_limits": {"deepseek": 50000, "gemini": 60000, "grok": 40000},
        "status": "API keys need to be configured in .env file"
    }
