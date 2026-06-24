import json
import httpx
from typing import AsyncGenerator, List

from .base import ProviderAdapter
from ..models import ChatRequest, ChatResponse, Usage

class ZhipuAdapter(ProviderAdapter):
    """智谱GLM适配器 (OpenAI兼容格式)"""
    
    BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
    
    def _convert_messages(self, messages: List[dict]) -> List[dict]:
        """转换消息格式"""
        return [{"role": m["role"], "content": m["content"]} for m in messages]
    
    async def chat(self, request: ChatRequest, api_key: str) -> ChatResponse:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": request.model,
                    "messages": [m.dict() for m in request.messages],
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens
                }
            )
            data = response.json()
            
            if "error" in data:
                raise Exception(data["error"].get("message", "Zhipu API error"))
            
            return ChatResponse(
                id=data.get("id", "zhipu-response"),
                model=data.get("model", request.model),
                content=data["choices"][0]["message"]["content"],
                usage=Usage(
                    prompt_tokens=data.get("usage", {}).get("prompt_tokens", 0),
                    completion_tokens=data.get("usage", {}).get("completion_tokens", 0),
                    total_tokens=data.get("usage", {}).get("total_tokens", 0)
                ),
                finish_reason=data["choices"][0].get("finish_reason", "stop")
            )
    
    async def stream_chat(self, request: ChatRequest, api_key: str) -> AsyncGenerator[str, None]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": request.model,
                    "messages": [m.dict() for m in request.messages],
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens,
                    "stream": True
                }
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            yield "data: [DONE]\n\n"
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield f"data: {json.dumps({'content': delta['content']})}\n\n"
                        except json.JSONDecodeError:
                            continue
