import json
import httpx
from typing import AsyncGenerator

from .base import ProviderAdapter
from ..models import ChatRequest, ChatResponse, Usage

class GoogleAdapter(ProviderAdapter):
    """Google Gemini适配器"""
    
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    
    async def chat(self, request: ChatRequest, api_key: str) -> ChatResponse:
        # 转换消息格式
        contents = []
        system_instruction = None
        
        for m in request.messages:
            if m.role == "system":
                system_instruction = {"parts": [{"text": m.content}]}
            else:
                role = "user" if m.role == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": m.content}]
                })
        
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens
            }
        }
        
        if system_instruction:
            payload["systemInstruction"] = system_instruction
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/models/{request.model}:generateContent?key={api_key}",
                headers={"Content-Type": "application/json"},
                json=payload
            )
            data = response.json()
            
            if "error" in data:
                raise Exception(data["error"].get("message", "Google API error"))
            
            content = data["candidates"][0]["content"]["parts"][0]["text"]
            usage = data.get("usageMetadata", {})
            
            return ChatResponse(
                id=f"google-{request.model}",
                model=request.model,
                content=content,
                usage=Usage(
                    prompt_tokens=usage.get("promptTokenCount", 0),
                    completion_tokens=usage.get("candidatesTokenCount", 0),
                    total_tokens=usage.get("totalTokenCount", 0)
                ),
                finish_reason="stop"
            )
    
    async def stream_chat(self, request: ChatRequest, api_key: str) -> AsyncGenerator[str, None]:
        # 转换消息格式
        contents = []
        system_instruction = None
        
        for m in request.messages:
            if m.role == "system":
                system_instruction = {"parts": [{"text": m.content}]}
            else:
                role = "user" if m.role == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": m.content}]
                })
        
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens
            }
        }
        
        if system_instruction:
            payload["systemInstruction"] = system_instruction
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.BASE_URL}/models/{request.model}:streamGenerateContent?key={api_key}",
                headers={"Content-Type": "application/json"},
                json=payload
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        try:
                            data = json.loads(data_str)
                            if "candidates" in data and len(data["candidates"]) > 0:
                                parts = data["candidates"][0].get("content", {}).get("parts", [])
                                for part in parts:
                                    if "text" in part:
                                        yield f"data: {json.dumps({'content': part['text']})}\n\n"
                        except json.JSONDecodeError:
                            continue
        
        yield "data: [DONE]\n\n"
