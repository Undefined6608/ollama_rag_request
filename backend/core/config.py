"""
核心配置模块
"""
import os
from typing import List, Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    PROJECT_NAME: str = "企业级RAG问答系统"
    VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    # API配置
    API_PREFIX: str = Field(default="/api/v1", env="API_PREFIX")
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:8981", "http://localhost:8982"],
        env="CORS_ORIGINS"
    )
    
    # 数据库配置
    DATABASE_URL: str = Field(
        default="postgresql://rag_user:30ede530-f26c-4d1f-afc8-816e75fd39f9@postgres:5432@localhost:5432/rag_db",
        env="DATABASE_URL"
    )
    
    # Redis配置
    REDIS_URL: str = Field(default="redis://:11397fd0-88e8-48d0-86fe-74d4f378a6bd@localhost:6379/0", env="REDIS_URL")
    
    # JWT配置
    SECRET_KEY: str = Field(
        default="ffa23ee3-1dfb-4679-9d35-3a60f802f5eb",
        env="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Ollama配置
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    OLLAMA_MODEL: str = Field(default="qwen3:32b", env="OLLAMA_MODEL")
    OLLAMA_TIMEOUT: int = Field(default=300, env="OLLAMA_TIMEOUT")
    
    # 向量数据库配置
    VECTOR_DB_TYPE: str = Field(default="qdrant", env="VECTOR_DB_TYPE")  # qdrant or milvus
    QDRANT_HOST: str = Field(default="localhost", env="QDRANT_HOST")
    QDRANT_PORT: int = Field(default=6333, env="QDRANT_PORT")
    QDRANT_API_KEY: Optional[str] = Field(default=None, env="QDRANT_API_KEY")
    MILVUS_HOST: str = Field(default="localhost", env="MILVUS_HOST")
    MILVUS_PORT: int = Field(default=19530, env="MILVUS_PORT")
    
    # 嵌入模型配置
    EMBEDDING_MODEL: str = Field(default="BAAI/bge-large-zh-v1.5", env="EMBEDDING_MODEL")
    EMBEDDING_DEVICE: str = Field(default="cpu", env="EMBEDDING_DEVICE")
    EMBEDDING_BATCH_SIZE: int = Field(default=32, env="EMBEDDING_BATCH_SIZE")
    MAX_SEQ_LENGTH: int = Field(default=512, env="MAX_SEQ_LENGTH")
    
    # 文件上传配置
    UPLOAD_DIR: str = Field(default="./data/uploads", env="UPLOAD_DIR")
    MAX_FILE_SIZE: str = Field(default="100MB", env="MAX_FILE_SIZE")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=["pdf", "docx", "txt", "md", "html", "csv", "json"],
        env="ALLOWED_EXTENSIONS"
    )
    
    # 检索配置
    RETRIEVAL_TOP_K: int = Field(default=5, env="RETRIEVAL_TOP_K")
    RETRIEVAL_SCORE_THRESHOLD: float = Field(default=0.7, env="RETRIEVAL_SCORE_THRESHOLD")
    CHUNK_SIZE: int = Field(default=512, env="CHUNK_SIZE")
    CHUNK_OVERLAP: int = Field(default=50, env="CHUNK_OVERLAP")
    
    # 生成配置
    GENERATION_MAX_TOKENS: int = Field(default=2048, env="GENERATION_MAX_TOKENS")
    GENERATION_TEMPERATURE: float = Field(default=0.7, env="GENERATION_TEMPERATURE")
    GENERATION_TOP_P: float = Field(default=0.9, env="GENERATION_TOP_P")
    
    # Celery配置
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/1", env="CELERY_RESULT_BACKEND")
    
    # 监控配置
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    METRICS_PORT: int = Field(default=9090, env="METRICS_PORT")
    
    # 开发配置
    RELOAD: bool = Field(default=False, env="RELOAD")
    WORKERS: int = Field(default=4, env="WORKERS")
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        
    def get_max_file_size_bytes(self) -> int:
        """获取文件大小限制（字节）"""
        size_str = self.MAX_FILE_SIZE.upper()
        if size_str.endswith("MB"):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith("GB"):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        elif size_str.endswith("KB"):
            return int(size_str[:-2]) * 1024
        else:
            return int(size_str)


# 全局配置实例
settings = Settings()


# 数据库配置
class DatabaseConfig:
    """数据库配置"""
    
    @staticmethod
    def get_database_url() -> str:
        return settings.DATABASE_URL
    
    @staticmethod
    def get_async_database_url() -> str:
        """获取异步数据库URL"""
        url = settings.DATABASE_URL
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://")
        return url


# Redis配置
class RedisConfig:
    """Redis配置"""
    
    @staticmethod
    def get_redis_url() -> str:
        return settings.REDIS_URL


# 向量数据库配置
class VectorDBConfig:
    """向量数据库配置"""
    
    @staticmethod
    def get_qdrant_config() -> dict:
        """获取Qdrant配置"""
        config = {
            "host": settings.QDRANT_HOST,
            "port": settings.QDRANT_PORT,
        }
        if settings.QDRANT_API_KEY:
            config["api_key"] = settings.QDRANT_API_KEY
        return config
    
    @staticmethod
    def get_milvus_config() -> dict:
        """获取Milvus配置"""
        return {
            "host": settings.MILVUS_HOST,
            "port": settings.MILVUS_PORT,
        }


# 日志配置
class LogConfig:
    """日志配置"""
    
    @staticmethod
    def get_log_config() -> dict:
        """获取日志配置"""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
                },
                "detailed": {
                    "format": "[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": settings.LOG_LEVEL,
                    "formatter": "default",
                    "stream": "ext://sys.stdout",
                },
                "file": {
                    "class": "logging.FileHandler",
                    "level": settings.LOG_LEVEL,
                    "formatter": "detailed",
                    "filename": "logs/app.log",
                    "mode": "a",
                },
            },
            "loggers": {
                "": {
                    "level": settings.LOG_LEVEL,
                    "handlers": ["console", "file"],
                },
            },
        }

