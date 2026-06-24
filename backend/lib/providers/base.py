from abc import ABC, abstractmethod
from typing import AsyncGenerator, List
import httpx

from ..models import ChatRequest, ChatResponse, Usage

class ProviderAdapter(ABC):
    """厂商适配器基类"""
    
    @abstractmethod
    async def chat(self, request: ChatRequest, api_key: str) -> ChatResponse:
        """非流式聊天"""
        pass
    
    @abstractmethod
    async def stream_chat(self, request: ChatRequest, api_key: str) -> AsyncGenerator[str, None]:
        """流式聊天"""
        pass
    
    def _convert_messages(self, messages: List[dict]) -> List[dict]:
        """转换消息格式（子类可覆盖）"""
        return [{"role": m["role"], "content": m["content"]} for m in messages]
