from .openai import OpenAIAdapter
from .anthropic import AnthropicAdapter
from .deepseek import DeepSeekAdapter
from .google import GoogleAdapter
from .qwen import QwenAdapter
from .zhipu import ZhipuAdapter
from .base import ProviderAdapter

# 适配器注册表
ADAPTERS = {
    "openai": OpenAIAdapter,
    "anthropic": AnthropicAdapter,
    "deepseek": DeepSeekAdapter,
    "google": GoogleAdapter,
    "qwen": QwenAdapter,
    "zhipu": ZhipuAdapter,
}

# 模型到厂商的映射
MODEL_PROVIDER_MAP = {
    # OpenAI
    "gpt-5.4": "openai",
    "gpt-5.4-mini": "openai",
    "gpt-5.4-nano": "openai",
    "gpt-5.5": "openai",
    
    # Anthropic
    "claude-opus-4-8": "anthropic",
    "claude-sonnet-4-6": "anthropic",
    "claude-haiku-4-5": "anthropic",
    
    # Google
    "gemini-3.1-pro": "google",
    "gemini-3-flash": "google",
    "gemini-2.5-pro": "google",
    
    # DeepSeek
    "deepseek-v4-pro": "deepseek",
    "deepseek-v4-flash": "deepseek",
    
    # Qwen
    "qwen3-max": "qwen",
    "qwen-plus": "qwen",
    "qwen-turbo": "qwen",
    
    # Zhipu (GLM)
    "glm-5.1": "zhipu",
    "glm-5.0": "zhipu",
    "glm-4": "zhipu",
    "glm-4-flash": "zhipu",
    "glm-4-plus": "zhipu",
    "glm-4-air": "zhipu",
}

def get_adapter(model: str) -> ProviderAdapter:
    """根据模型名获取适配器实例"""
    provider = MODEL_PROVIDER_MAP.get(model)
    if not provider:
        raise ValueError(f"Unknown model: {model}")
    
    adapter_class = ADAPTERS.get(provider)
    if not adapter_class:
        raise ValueError(f"Unknown provider: {provider}")
    
    return adapter_class()

def get_provider_name(model: str) -> str:
    """获取模型对应的厂商名"""
    return MODEL_PROVIDER_MAP.get(model, "unknown")
