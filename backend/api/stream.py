import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import json

from lib.models import ChatRequest
from lib.providers import get_adapter, get_provider_name
from lib.config import OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY, DEEPSEEK_API_KEY, QWEN_API_KEY, ZHIPU_API_KEY

router = APIRouter()

def get_api_key(provider: str) -> str:
    """获取厂商API Key"""
    key_map = {
        "openai": OPENAI_API_KEY,
        "anthropic": ANTHROPIC_API_KEY,
        "google": GOOGLE_API_KEY,
        "deepseek": DEEPSEEK_API_KEY,
        "qwen": QWEN_API_KEY,
        "zhipu": ZHIPU_API_KEY,
    }
    return key_map.get(provider, "")

@router.post("/stream")
async def stream_chat(request: ChatRequest):
    """流式聊天接口"""
    try:
        provider = get_provider_name(request.model)
        api_key = get_api_key(provider)
        
        if not api_key:
            raise HTTPException(
                status_code=400,
                detail=f"未配置 {provider} 的API Key"
            )
        
        adapter = get_adapter(request.model)
        
        async def event_generator():
            async for chunk in adapter.stream_chat(request, api_key):
                yield chunk
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
