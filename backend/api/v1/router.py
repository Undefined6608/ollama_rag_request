"""
API v1 路由汇总
"""
from fastapi import APIRouter

from .endpoints import (
    auth,
    chat,
    documents,
    knowledge_bases,
    system,
    users
)

# 创建主路由
api_router = APIRouter()

# 包含各个模块的路由
api_router.include_router(
    auth.router,
    prefix="/auth", 
    tags=["认证"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["用户管理"]
)

api_router.include_router(
    knowledge_bases.router,
    prefix="/knowledge-bases",
    tags=["知识库管理"]
)

api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["文档管理"]
)

api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["对话问答"]
)

api_router.include_router(
    system.router,
    prefix="/system",
    tags=["系统管理"]
)
