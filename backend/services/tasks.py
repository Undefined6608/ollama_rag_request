"""
Celery 任务定义
"""
import asyncio
import time
from typing import Dict, List, Any
from celery import current_task
from backend.worker import celery_app
from backend.services.document_service import DocumentService
from backend.services.embedding_service import EmbeddingService
from backend.core.config import settings


@celery_app.task(bind=True, name="process_document")
def process_document_task(self, file_path: str, user_id: int) -> Dict[str, Any]:
    """
    处理文档任务
    
    Args:
        file_path: 文件路径
        user_id: 用户ID
        
    Returns:
        处理结果
    """
    try:
        # 更新任务状态
        self.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": 100, "status": "开始处理文档..."}
        )
        
        # 创建服务实例
        document_service = DocumentService()
        embedding_service = EmbeddingService()
        
        # 解析文档
        self.update_state(
            state="PROGRESS",
            meta={"current": 20, "total": 100, "status": "解析文档内容..."}
        )
        
        # 由于这是同步任务，我们需要使用同步方法或者运行异步代码
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # 这里需要根据实际的服务方法来调用
            # 假设有同步版本的方法或者我们需要运行异步代码
            result = loop.run_until_complete(
                _process_document_async(file_path, user_id, self.update_state)
            )
            
            return {
                "status": "SUCCESS",
                "result": result,
                "message": "文档处理完成"
            }
            
        finally:
            loop.close()
            
    except Exception as exc:
        # 任务失败
        self.update_state(
            state="FAILURE",
            meta={"error": str(exc), "status": "处理失败"}
        )
        raise


async def _process_document_async(file_path: str, user_id: int, update_callback) -> Dict[str, Any]:
    """
    异步处理文档的辅助函数
    """
    try:
        # 更新进度
        update_callback(
            state="PROGRESS",
            meta={"current": 40, "total": 100, "status": "提取文本内容..."}
        )
        
        # 这里应该调用实际的文档处理逻辑
        # 由于我们还没有完整的服务实现，先返回模拟结果
        
        # 模拟进度更新
        update_callback(
            state="PROGRESS",
            meta={"current": 60, "total": 100, "status": "生成向量嵌入..."}
        )
        
        # 模拟处理时间
        import time
        time.sleep(2)
        
        update_callback(
            state="PROGRESS",
            meta={"current": 80, "total": 100, "status": "存储到向量数据库..."}
        )
        
        time.sleep(1)
        
        update_callback(
            state="PROGRESS",
            meta={"current": 100, "total": 100, "status": "处理完成"}
        )
        
        return {
            "file_path": file_path,
            "user_id": user_id,
            "chunks_processed": 10,  # 模拟数据
            "vectors_created": 10,   # 模拟数据
        }
        
    except Exception as e:
        raise Exception(f"文档处理失败: {str(e)}")


@celery_app.task(bind=True, name="generate_embeddings")
def generate_embeddings_task(self, texts: List[str]) -> Dict[str, Any]:
    """
    生成嵌入向量任务
    
    Args:
        texts: 文本列表
        
    Returns:
        生成结果
    """
    try:
        self.update_state(
            state="PROGRESS",
            meta={"current": 0, "total": len(texts), "status": "开始生成嵌入向量..."}
        )
        
        # 模拟批处理
        embeddings = []
        batch_size = 10
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # 模拟生成嵌入向量
            batch_embeddings = []
            for text in batch:
                # 这里应该调用实际的嵌入服务
                # 现在返回模拟数据
                batch_embeddings.append([0.1] * 768)  # 模拟768维向量
            
            embeddings.extend(batch_embeddings)
            
            # 更新进度
            self.update_state(
                state="PROGRESS",
                meta={
                    "current": min(i + batch_size, len(texts)),
                    "total": len(texts),
                    "status": f"已处理 {min(i + batch_size, len(texts))}/{len(texts)} 个文本"
                }
            )
        
        return {
            "status": "SUCCESS",
            "embeddings": embeddings,
            "count": len(embeddings)
        }
        
    except Exception as exc:
        self.update_state(
            state="FAILURE",
            meta={"error": str(exc)}
        )
        raise


@celery_app.task(name="cleanup_temp_files")
def cleanup_temp_files_task() -> Dict[str, Any]:
    """
    清理临时文件任务
    """
    try:
        import os
        import glob
        from pathlib import Path
        
        temp_dir = Path(settings.UPLOAD_DIR) / "temp"
        if not temp_dir.exists():
            return {"status": "SUCCESS", "message": "临时目录不存在"}
        
        # 删除超过1小时的临时文件
        import time
        current_time = time.time()
        deleted_count = 0
        
        for file_path in glob.glob(str(temp_dir / "*")):
            file_stat = os.stat(file_path)
            if current_time - file_stat.st_mtime > 3600:  # 1小时
                os.remove(file_path)
                deleted_count += 1
        
        return {
            "status": "SUCCESS",
            "deleted_files": deleted_count,
            "message": f"清理了 {deleted_count} 个临时文件"
        }
        
    except Exception as exc:
        return {
            "status": "FAILURE",
            "error": str(exc)
        }


# 健康检查任务
@celery_app.task(name="health_check")
def health_check_task() -> Dict[str, Any]:
    """
    Celery worker 健康检查任务
    """
    return {
        "status": "healthy",
        "worker_id": current_task.request.id,
        "timestamp": int(time.time())
    }
