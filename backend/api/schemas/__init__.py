"""
API数据模式定义
"""

from .user import UserCreate, UserResponse, UserUpdate
from .knowledge_base import KnowledgeBaseCreate, KnowledgeBaseResponse, KnowledgeBaseUpdate
from .document import DocumentResponse, DocumentUpload
from .chat import ChatRequest, ChatResponse, ChatMessage
from .common import PaginatedResponse, StatusResponse

__all__ = [
    "UserCreate",
    "UserResponse", 
    "UserUpdate",
    "KnowledgeBaseCreate",
    "KnowledgeBaseResponse",
    "KnowledgeBaseUpdate",
    "DocumentResponse",
    "DocumentUpload",
    "ChatRequest",
    "ChatResponse", 
    "ChatMessage",
    "PaginatedResponse",
    "StatusResponse"
]
