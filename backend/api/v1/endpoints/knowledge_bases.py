"""
知识库管理API端点
"""
from fastapi import APIRouter

router = APIRouter()

# TODO: 实现知识库管理相关端点
@router.get("/")
async def list_knowledge_bases():
    return {"message": "知识库列表接口待实现"}
