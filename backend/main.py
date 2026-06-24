import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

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

# 注册API路由
app.include_router(chat_router, prefix="/api")
app.include_router(stream_router, prefix="/api")
app.include_router(models_router, prefix="/api")
app.include_router(compare_router, prefix="/api")

# 静态文件目录
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

@app.get("/api")
def api_root():
    return {
        "name": "OpenWorld API",
        "version": "1.0.0",
        "description": "统一AI模型调用平台",
        "docs": "/docs"
    }

# 前端路由处理
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """ serving前端静态文件 """
    # 如果是API路径，返回404
    if full_path.startswith("api/"):
        return {"error": "Not found"}
    
    # 检查静态文件是否存在
    file_path = os.path.join(STATIC_DIR, full_path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    
    # 返回index.html（支持Vue Router）
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    
    # 如果没有前端文件，返回API信息
    return {
        "name": "OpenWorld API",
        "version": "1.0.0",
        "docs": "/docs"
    }
