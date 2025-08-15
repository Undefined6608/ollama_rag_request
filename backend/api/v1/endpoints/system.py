"""
系统管理API端点
"""
from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from backend.api.schemas.common import HealthResponse, MetricsResponse
from backend.services.chat_service import ChatService

router = APIRouter()


def get_chat_service() -> ChatService:
    return ChatService()


@router.get("/health", response_model=HealthResponse)
async def health_check(
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    系统健康检查
    
    检查各个服务组件的运行状态。
    """
    try:
        # 检查各服务状态
        health_status = await chat_service.health_check()
        
        # 判断整体状态
        all_healthy = all(health_status.values())
        status_text = "healthy" if all_healthy else "degraded"
        
        return HealthResponse(
            status=status_text,
            timestamp="2024-01-01T00:00:00Z",
            version="1.0.0",
            database=True,  # TODO: 实际检查数据库
            redis=True,     # TODO: 实际检查Redis
            vector_db=health_status.get("vector_service", False),
            ollama=health_status.get("ollama_service", False)
        )
        
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"服务不可用: {e}"
        )


@router.get("/metrics", response_model=MetricsResponse)
async def get_system_metrics():
    """
    获取系统指标
    
    返回系统的性能指标和统计信息。
    """
    try:
        import psutil
        
        # 获取系统指标
        cpu_usage = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return MetricsResponse(
            cpu_usage=cpu_usage,
            memory_usage=memory.percent,
            disk_usage=disk.percent,
            active_connections=0,  # TODO: 实现连接数统计
            total_requests=0,      # TODO: 实现请求数统计
            error_rate=0.0,        # TODO: 实现错误率统计
            response_time=0.0      # TODO: 实现响应时间统计
        )
        
    except Exception as e:
        logger.error(f"获取系统指标失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统指标失败: {e}"
        )


@router.get("/status")
async def get_system_status():
    """
    获取系统状态概览
    """
    try:
        return {
            "status": "running",
            "uptime": "1d 2h 3m",
            "version": "1.0.0",
            "environment": "development"
        }
        
    except Exception as e:
        logger.error(f"获取系统状态失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统状态失败: {e}"
        )
