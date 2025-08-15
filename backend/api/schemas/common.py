"""
通用数据模式
"""
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar('T')


class StatusResponse(BaseModel):
    """状态响应模式"""
    success: bool = Field(..., description="操作是否成功")
    message: str = Field(..., description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模式"""
    items: List[T] = Field(..., description="数据项列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")
    total_pages: int = Field(..., description="总页数")
    has_next: bool = Field(..., description="是否有下一页")
    has_prev: bool = Field(..., description="是否有上一页")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(..., description="服务状态")
    timestamp: str = Field(..., description="检查时间")
    version: str = Field(..., description="服务版本")
    database: bool = Field(..., description="数据库连接状态")
    redis: bool = Field(..., description="Redis连接状态")
    vector_db: bool = Field(..., description="向量数据库连接状态")
    ollama: bool = Field(..., description="Ollama服务状态")


class MetricsResponse(BaseModel):
    """系统指标响应"""
    cpu_usage: float = Field(..., description="CPU使用率")
    memory_usage: float = Field(..., description="内存使用率")
    disk_usage: float = Field(..., description="磁盘使用率")
    active_connections: int = Field(..., description="活跃连接数")
    total_requests: int = Field(..., description="总请求数")
    error_rate: float = Field(..., description="错误率")
    response_time: float = Field(..., description="平均响应时间")


class ErrorResponse(BaseModel):
    """错误响应模式"""
    error: bool = True
    error_code: str = Field(..., description="错误代码")
    error_message: str = Field(..., description="错误消息")
    details: Optional[dict] = Field(None, description="错误详情")
    timestamp: str = Field(..., description="错误时间")


class BulkOperationRequest(BaseModel):
    """批量操作请求"""
    ids: List[int] = Field(..., description="操作对象ID列表")
    action: str = Field(..., description="操作类型")
    parameters: Optional[dict] = Field(None, description="操作参数")


class BulkOperationResponse(BaseModel):
    """批量操作响应"""
    total: int = Field(..., description="总操作数")
    success: int = Field(..., description="成功数")
    failed: int = Field(..., description="失败数")
    errors: List[dict] = Field(default_factory=list, description="错误列表")
    results: List[dict] = Field(default_factory=list, description="操作结果")
