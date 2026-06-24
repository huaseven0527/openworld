import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import APIRouter, HTTPException

from lib.models import ChatRequest, ChatResponse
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
    key = key_map.get(provider, "")
    if not key:
        raise HTTPException(
            status_code=400,
            detail=f"未配置 {provider} 的API Key，请在环境变量中设置"
        )
    return key

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """非流式聊天接口"""
    try:
        provider = get_provider_name(request.model)
        api_key = get_api_key(provider)
        adapter = get_adapter(request.model)
        
        response = await adapter.chat(request, api_key)
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
