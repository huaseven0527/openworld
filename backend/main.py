import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router as chat_router
from api.stream import router as stream_router
from api.models import router as models_router
from api.compare import router as compare_router

app = FastAPI(
    title="OpenWorld API",
    description="统一AI模型调用平台",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat_router, prefix="/api")
app.include_router(stream_router, prefix="/api")
app.include_router(models_router, prefix="/api")
app.include_router(compare_router, prefix="/api")

@app.get("/")
def root():
    return {
        "name": "OpenWorld API",
        "version": "1.0.0",
        "description": "统一AI模型调用平台",
        "docs": "/docs"
    }
