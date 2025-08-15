"""
FastAPI主应用程序
"""
import os
import logging.config
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from backend.api.v1.router import api_router
from backend.core.config import settings, LogConfig
from backend.core.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用程序生命周期管理"""
    # 启动时执行
    logger.info("正在启动应用程序...")
    
    # 创建日志目录
    os.makedirs("logs", exist_ok=True)
    
    # 配置日志
    logging.config.dictConfig(LogConfig.get_log_config())
    
    # 初始化数据库
    try:
        await init_db()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise
    
    logger.info("应用程序启动完成")
    
    yield
    
    # 关闭时执行
    logger.info("正在关闭应用程序...")
    
    try:
        await close_db()
        logger.info("数据库连接已关闭")
    except Exception as e:
        logger.error(f"关闭数据库连接失败: {e}")
    
    logger.info("应用程序已关闭")


# 创建FastAPI应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
    企业级本地RAG智能问答系统API
    
    ## 功能特性
    
    * **知识库管理**: 创建、管理和删除知识库
    * **文档处理**: 上传、解析和向量化各种格式的文档
    * **智能检索**: 基于语义相似度的文档检索
    * **对话问答**: 基于检索的增强生成对话
    * **用户管理**: 用户认证和权限管理
    * **系统监控**: 实时监控系统状态和性能指标
    
    ## 技术栈
    
    * FastAPI + PostgreSQL + Redis
    * Qdrant/Milvus 向量数据库
    * Ollama 本地大语言模型
    * Sentence Transformers 嵌入模型
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# 添加中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# 包含API路由
app.include_router(api_router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用企业级RAG智能问答系统",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": f"{settings.API_PREFIX}/health"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    try:
        from backend.services.chat_service import ChatService
        
        chat_service = ChatService()
        health_status = await chat_service.health_check()
        
        return {
            "status": "healthy",
            "version": settings.VERSION,
            "timestamp": "2024-01-01T00:00:00Z",
            "services": health_status
        }
        
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=503, detail=f"服务不可用: {e}")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    logger.error(f"未处理的异常: {exc}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "error_code": "INTERNAL_ERROR",
            "error_message": "服务器内部错误",
            "details": str(exc) if settings.DEBUG else "请联系系统管理员"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        workers=1 if settings.DEBUG else settings.WORKERS,
        log_level=settings.LOG_LEVEL.lower()
    )
