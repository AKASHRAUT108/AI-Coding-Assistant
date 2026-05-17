from typing import Optional, Dict, Any
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

class APIOrchestrator:
    """Orchestrates requests to different AI providers"""
    
    def __init__(self):
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.grok_api_key = os.getenv("GROK_API_KEY")
        
    async def chat_with_deepseek(self, message: str) -> str:
        """Send chat to DeepSeek API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.deepseek.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.deepseek_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "deepseek-chat",
                        "messages": [{"role": "user", "content": message}]
                    },
                    timeout=30.0
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                else:
                    return f"DeepSeek API error: {response.status_code}"
        except Exception as e:
            return f"DeepSeek error: {str(e)}"
    
    async def chat_with_gemini(self, message: str) -> str:
        """Send chat to Google Gemini API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.gemini_api_key}",
                    json={
                        "contents": [{"parts": [{"text": message}]}]
                    },
                    timeout=30.0
                )
                if response.status_code == 200:
                    return response.json()["candidates"][0]["content"]["parts"][0]["text"]
                else:
                    return f"Gemini API error: {response.status_code}"
        except Exception as e:
            return f"Gemini error: {str(e)}"
    
    async def chat_with_grok(self, message: str) -> str:
        """Send chat to Grok API (xAI)"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.x.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.grok_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "grok-beta",
                        "messages": [{"role": "user", "content": message}]
                    },
                    timeout=30.0
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                else:
                    return f"Grok API error: {response.status_code}"
        except Exception as e:
            return f"Grok error: {str(e)}"
    
    async def route_request(self, message: str, ai_provider: str = "deepseek") -> str:
        """Route request to the specified AI provider"""
        ai_provider = ai_provider.lower()
        
        if ai_provider == "deepseek":
            return await self.chat_with_deepseek(message)
        elif ai_provider == "gemini":
            return await self.chat_with_gemini(message)
        elif ai_provider == "grok":
            return await self.chat_with_grok(message)
        else:
            return f"Unknown AI provider: {ai_provider}. Use deepseek, gemini, or grok."
