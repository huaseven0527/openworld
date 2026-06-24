import json
import httpx
from typing import AsyncGenerator, List

from .base import ProviderAdapter
from ..models import ChatRequest, ChatResponse, Usage

class AnthropicAdapter(ProviderAdapter):
    """Anthropic Claude适配器"""
    
    BASE_URL = "https://api.anthropic.com/v1"
    
    def _convert_messages(self, messages: List[dict]) -> tuple:
        """转换消息格式，分离system和messages"""
        system_msg = ""
        converted_messages = []
        
        for m in messages:
            if m["role"] == "system":
                system_msg = m["content"]
            else:
                converted_messages.append({"role": m["role"], "content": m["content"]})
        
        return system_msg, converted_messages
    
    async def chat(self, request: ChatRequest, api_key: str) -> ChatResponse:
        system_msg, messages = self._convert_messages([m.dict() for m in request.messages])
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json={
                    "model": request.model,
                    "max_tokens": request.max_tokens,
                    "system": system_msg,
                    "messages": messages
                }
            )
            data = response.json()
            
            if "error" in data:
                raise Exception(data["error"].get("message", "Anthropic API error"))
            
            return ChatResponse(
                id=data["id"],
                model=data["model"],
                content=data["content"][0]["text"],
                usage=Usage(
                    prompt_tokens=data["usage"]["input_tokens"],
                    completion_tokens=data["usage"]["output_tokens"],
                    total_tokens=data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
                ),
                finish_reason=data.get("stop_reason", "end_turn")
            )
    
    async def stream_chat(self, request: ChatRequest, api_key: str) -> AsyncGenerator[str, None]:
        system_msg, messages = self._convert_messages([m.dict() for m in request.messages])
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.BASE_URL}/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json={
                    "model": request.model,
                    "max_tokens": request.max_tokens,
                    "system": system_msg,
                    "messages": messages,
                    "stream": True
                }
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        try:
                            data = json.loads(data_str)
                            if data.get("type") == "content_block_delta":
                                if "text" in data.get("delta", {}):
                                    yield f"data: {json.dumps({'content': data['delta']['text']})}\n\n"
                            elif data.get("type") == "message_stop":
                                yield "data: [DONE]\n\n"
                                break
                        except json.JSONDecodeError:
                            continue
