from pydantic import BaseModel
from typing import List, Optional, Literal
from enum import Enum

class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: List[Message]
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False

class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

class ChatResponse(BaseModel):
    id: str
    model: str
    content: str
    usage: Usage
    finish_reason: str = "stop"

class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str
    context_window: int
    max_output: int
    pricing: dict
    capabilities: List[str] = []

class CompareRequest(BaseModel):
    models: List[str]
    messages: List[Message]
    temperature: float = 0.7
    max_tokens: int = 2048

class CompareResponse(BaseModel):
    responses: List[ChatResponse]
