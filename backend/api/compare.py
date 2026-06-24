import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import APIRouter, HTTPException
from typing import List

from lib.models import CompareRequest, CompareResponse, ChatResponse, ChatRequest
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

@router.post("/compare", response_model=CompareResponse)
async def compare_models(request: CompareRequest):
    """多模型对比接口"""
    responses = []
    
    for model_id in request.models:
        try:
            provider = get_provider_name(model_id)
            api_key = get_api_key(provider)
            
            if not api_key:
                responses.append(ChatResponse(
                    id=f"error-{model_id}",
                    model=model_id,
                    content=f"未配置 {provider} 的API Key",
                    usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                    finish_reason="error"
                ))
                continue
            
            adapter = get_adapter(model_id)
            
            chat_request = ChatRequest(
                model=model_id,
                messages=request.messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            response = await adapter.chat(chat_request, api_key)
            responses.append(response)
            
        except Exception as e:
            responses.append(ChatResponse(
                id=f"error-{model_id}",
                model=model_id,
                content=f"调用失败: {str(e)}",
                usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                finish_reason="error"
            ))
    
    return CompareResponse(responses=responses)
