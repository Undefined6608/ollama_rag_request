"""
用户管理API端点
"""
from fastapi import APIRouter

router = APIRouter()

# TODO: 实现用户管理相关端点
@router.get("/")
async def list_users():
    return {"message": "用户列表接口待实现"}
