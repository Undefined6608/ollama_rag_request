"""
用户相关数据模式
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator


class UserBase(BaseModel):
    """用户基础模式"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    avatar_url: Optional[str] = Field(None, description="头像URL")


class UserCreate(UserBase):
    """用户创建模式"""
    password: str = Field(..., min_length=8, max_length=128, description="密码")
    confirm_password: str = Field(..., description="确认密码")
    
    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        if 'password' in values and v != values['password']:
            raise ValueError('密码不匹配')
        return v


class UserUpdate(BaseModel):
    """用户更新模式"""
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    preferences: Optional[dict] = Field(None, description="用户偏好设置")


class UserResponse(UserBase):
    """用户响应模式"""
    id: int = Field(..., description="用户ID")
    is_active: bool = Field(..., description="是否激活")
    is_superuser: bool = Field(..., description="是否超级用户")
    is_verified: bool = Field(..., description="是否已验证")
    role: str = Field(..., description="用户角色")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")
    last_login_at: Optional[str] = Field(None, description="最后登录时间")
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """用户登录模式"""
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")


class UserPasswordChange(BaseModel):
    """用户密码修改模式"""
    current_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=8, max_length=128, description="新密码")
    confirm_password: str = Field(..., description="确认新密码")
    
    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('新密码不匹配')
        return v


class UserPasswordReset(BaseModel):
    """用户密码重置模式"""
    email: EmailStr = Field(..., description="邮箱地址")


class UserPreferences(BaseModel):
    """用户偏好设置模式"""
    theme: Optional[str] = Field("light", description="主题")
    language: Optional[str] = Field("zh-CN", description="语言")
    default_model: Optional[str] = Field(None, description="默认模型")
    max_tokens: Optional[int] = Field(2048, description="默认最大token数")
    temperature: Optional[float] = Field(0.7, description="默认温度")
    notifications: Optional[dict] = Field(default_factory=dict, description="通知设置")


class TokenResponse(BaseModel):
    """Token响应模式"""
    access_token: str = Field(..., description="访问令牌")
    refresh_token: str = Field(..., description="刷新令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(..., description="过期时间（秒）")
    user: UserResponse = Field(..., description="用户信息")
