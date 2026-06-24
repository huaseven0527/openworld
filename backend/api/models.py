import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import APIRouter
from typing import List

from lib.models import ModelInfo
from lib.config import PRICING

router = APIRouter()

# 模型信息配置
MODELS = [
    # 智谱 GLM (免费)
    ModelInfo(
        id="glm-4-flash",
        name="GLM-4 Flash",
        provider="Zhipu",
        context_window=128000,
        max_output=4096,
        pricing={"input": 0, "output": 0},
        capabilities=["text", "tools"]
    ),
    ModelInfo(
        id="glm-4",
        name="GLM-4",
        provider="Zhipu",
        context_window=128000,
        max_output=4096,
        pricing=PRICING.get("glm-4", {"input": 0.14, "output": 0.14}),
        capabilities=["text", "vision", "tools"]
    ),
    ModelInfo(
        id="glm-4-plus",
        name="GLM-4 Plus",
        provider="Zhipu",
        context_window=128000,
        max_output=4096,
        pricing=PRICING.get("glm-4-plus", {"input": 0.07, "output": 0.07}),
        capabilities=["text", "tools"]
    ),
    ModelInfo(
        id="glm-4-air",
        name="GLM-4 Air",
        provider="Zhipu",
        context_window=128000,
        max_output=4096,
        pricing=PRICING.get("glm-4-air", {"input": 0.014, "output": 0.014}),
        capabilities=["text", "tools"]
    ),
    # OpenAI
    ModelInfo(
        id="gpt-5.4",
        name="GPT-5.4",
        provider="OpenAI",
        context_window=1000000,
        max_output=128000,
        pricing=PRICING.get("gpt-5.4", {}),
        capabilities=["text", "vision", "tools", "reasoning"]
    ),
    ModelInfo(
        id="gpt-5.4-mini",
        name="GPT-5.4 Mini",
        provider="OpenAI",
        context_window=400000,
        max_output=128000,
        pricing=PRICING.get("gpt-5.4-mini", {}),
        capabilities=["text", "vision", "tools"]
    ),
    # Anthropic
    ModelInfo(
        id="claude-opus-4-8",
        name="Claude Opus 4.8",
        provider="Anthropic",
        context_window=1000000,
        max_output=32000,
        pricing=PRICING.get("claude-opus-4-8", {}),
        capabilities=["text", "vision", "tools", "reasoning"]
    ),
    ModelInfo(
        id="claude-sonnet-4-6",
        name="Claude Sonnet 4.6",
        provider="Anthropic",
        context_window=1000000,
        max_output=64000,
        pricing=PRICING.get("claude-sonnet-4-6", {}),
        capabilities=["text", "vision", "tools"]
    ),
    # Google
    ModelInfo(
        id="gemini-3.1-pro",
        name="Gemini 3.1 Pro",
        provider="Google",
        context_window=1000000,
        max_output=65536,
        pricing=PRICING.get("gemini-3.1-pro", {}),
        capabilities=["text", "vision", "audio", "video", "tools"]
    ),
    ModelInfo(
        id="gemini-3-flash",
        name="Gemini 3 Flash",
        provider="Google",
        context_window=1000000,
        max_output=65536,
        pricing=PRICING.get("gemini-3-flash", {}),
        capabilities=["text", "vision", "tools"]
    ),
    # DeepSeek
    ModelInfo(
        id="deepseek-v4-pro",
        name="DeepSeek V4 Pro",
        provider="DeepSeek",
        context_window=1000000,
        max_output=384000,
        pricing=PRICING.get("deepseek-v4-pro", {}),
        capabilities=["text", "tools", "reasoning"]
    ),
    ModelInfo(
        id="deepseek-v4-flash",
        name="DeepSeek V4 Flash",
        provider="DeepSeek",
        context_window=1000000,
        max_output=131072,
        pricing=PRICING.get("deepseek-v4-flash", {}),
        capabilities=["text", "tools"]
    ),
    # Qwen
    ModelInfo(
        id="qwen3-max",
        name="Qwen3 Max",
        provider="Alibaba",
        context_window=256000,
        max_output=32000,
        pricing=PRICING.get("qwen3-max", {}),
        capabilities=["text", "vision", "tools"]
    ),
]

@router.get("/models", response_model=List[ModelInfo])
async def list_models():
    """获取所有可用模型"""
    return MODELS

@router.get("/models/{model_id}", response_model=ModelInfo)
async def get_model(model_id: str):
    """获取指定模型信息"""
    for model in MODELS:
        if model.id == model_id:
            return model
    return {"error": f"Model {model_id} not found"}
