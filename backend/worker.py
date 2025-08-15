"""
Celery worker 配置
"""
import os
from celery import Celery
from backend.core.config import settings

# 创建 Celery 应用
celery_app = Celery(
    "backend.worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "backend.services.tasks",  # 任务模块
    ]
)

# Celery 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    result_expires=3600,  # 结果过期时间（秒）
    task_track_started=True,
    task_time_limit=30 * 60,  # 任务超时时间（秒）
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# 任务路由
celery_app.conf.task_routes = {
    "backend.services.tasks.*": {"queue": "default"},
}

if __name__ == "__main__":
    celery_app.start()
