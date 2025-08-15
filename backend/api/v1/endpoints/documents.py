"""
文档管理API端点
"""
from fastapi import APIRouter

router = APIRouter()

# TODO: 实现文档管理相关端点
@router.get("/")
async def list_documents():
    return {"message": "文档列表接口待实现"}
