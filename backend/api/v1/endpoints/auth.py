"""
用户认证API端点
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger

from backend.api.schemas.user import UserLogin, TokenResponse, UserCreate, UserResponse
from backend.api.schemas.common import StatusResponse
from backend.core.security import (
    create_access_token, create_refresh_token, verify_token,
    verify_password, get_password_hash
)
from backend.core.config import settings

router = APIRouter()
security = HTTPBearer()


# 模拟用户数据库
USERS_DB = {
    "admin": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "hashed_password": get_password_hash("admin123"),
        "full_name": "系统管理员",
        "is_active": True,
        "is_superuser": True,
        "role": "admin"
    },
    "demo": {
        "id": 2,
        "username": "demo",
        "email": "demo@example.com", 
        "hashed_password": get_password_hash("demo123"),
        "full_name": "演示用户",
        "is_active": True,
        "is_superuser": False,
        "role": "user"
    }
}


def get_user_by_username(username: str) -> dict:
    """根据用户名获取用户"""
    return USERS_DB.get(username)


def get_user_by_email(email: str) -> dict:
    """根据邮箱获取用户"""
    for user in USERS_DB.values():
        if user["email"] == email:
            return user
    return None


def authenticate_user(username: str, password: str) -> dict:
    """验证用户凭据"""
    user = get_user_by_username(username)
    if not user:
        user = get_user_by_email(username)
    
    if not user:
        return None
    
    if not verify_password(password, user["hashed_password"]):
        return None
    
    return user


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """获取当前用户"""
    token = credentials.credentials
    username = verify_token(token)
    
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = get_user_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


@router.post("/login", response_model=TokenResponse)
async def login(user_credentials: UserLogin):
    """
    用户登录
    
    使用用户名/邮箱和密码进行登录，返回访问令牌。
    """
    try:
        user = authenticate_user(user_credentials.username, user_credentials.password)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误"
            )
        
        if not user["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户账户已被禁用"
            )
        
        # 创建访问令牌
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user["username"]},
            expires_delta=access_token_expires
        )
        
        # 创建刷新令牌
        refresh_token = create_refresh_token(
            data={"sub": user["username"]}
        )
        
        # 构建用户响应
        user_response = UserResponse(
            id=user["id"],
            username=user["username"],
            email=user["email"],
            full_name=user["full_name"],
            is_active=user["is_active"],
            is_superuser=user["is_superuser"],
            is_verified=True,
            role=user["role"],
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z"
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=user_response
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"登录失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="登录服务错误"
        )


@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    """
    用户注册
    
    创建新用户账户。
    """
    try:
        # 检查用户名是否已存在
        if get_user_by_username(user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
        
        # 检查邮箱是否已存在
        if get_user_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )
        
        # 创建新用户
        new_user_id = max([user["id"] for user in USERS_DB.values()], default=0) + 1
        hashed_password = get_password_hash(user_data.password)
        
        new_user = {
            "id": new_user_id,
            "username": user_data.username,
            "email": user_data.email,
            "hashed_password": hashed_password,
            "full_name": user_data.full_name,
            "is_active": True,
            "is_superuser": False,
            "is_verified": False,
            "role": "user"
        }
        
        USERS_DB[user_data.username] = new_user
        
        return UserResponse(
            id=new_user["id"],
            username=new_user["username"],
            email=new_user["email"],
            full_name=new_user["full_name"],
            is_active=new_user["is_active"],
            is_superuser=new_user["is_superuser"],
            is_verified=new_user["is_verified"],
            role=new_user["role"],
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"注册失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册服务错误"
        )


@router.post("/logout", response_model=StatusResponse)
async def logout(current_user: dict = Depends(get_current_user)):
    """
    用户登出
    
    注销当前用户会话。
    """
    try:
        # TODO: 将令牌加入黑名单
        logger.info(f"用户 {current_user['username']} 已登出")
        
        return StatusResponse(
            success=True,
            message="登出成功"
        )
        
    except Exception as e:
        logger.error(f"登出失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="登出服务错误"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str):
    """
    刷新访问令牌
    
    使用刷新令牌获取新的访问令牌。
    """
    try:
        username = verify_token(refresh_token)
        
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的刷新令牌"
            )
        
        user = get_user_by_username(username)
        if not user or not user["is_active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在或已被禁用"
            )
        
        # 创建新的访问令牌
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(
            data={"sub": user["username"]},
            expires_delta=access_token_expires
        )
        
        # 创建新的刷新令牌
        new_refresh_token = create_refresh_token(
            data={"sub": user["username"]}
        )
        
        # 构建用户响应
        user_response = UserResponse(
            id=user["id"],
            username=user["username"],
            email=user["email"],
            full_name=user["full_name"],
            is_active=user["is_active"],
            is_superuser=user["is_superuser"],
            is_verified=True,
            role=user["role"],
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z"
        )
        
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=user_response
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"刷新令牌失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="刷新令牌服务错误"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    获取当前用户信息
    
    返回当前登录用户的详细信息。
    """
    try:
        return UserResponse(
            id=current_user["id"],
            username=current_user["username"],
            email=current_user["email"],
            full_name=current_user["full_name"],
            is_active=current_user["is_active"],
            is_superuser=current_user["is_superuser"],
            is_verified=True,
            role=current_user["role"],
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z"
        )
        
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取用户信息失败"
        )
