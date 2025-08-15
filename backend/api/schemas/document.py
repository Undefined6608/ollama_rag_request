"""
文档相关数据模式
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class DocumentUpload(BaseModel):
    """文档上传模式"""
    knowledge_base_id: int = Field(..., description="知识库ID")
    title: Optional[str] = Field(None, description="文档标题")
    author: Optional[str] = Field(None, description="作者")
    summary: Optional[str] = Field(None, description="摘要")


class DocumentResponse(BaseModel):
    """文档响应模式"""
    id: int = Field(..., description="文档ID")
    filename: str = Field(..., description="文件名")
    original_filename: str = Field(..., description="原始文件名")
    file_size: int = Field(..., description="文件大小")
    file_type: str = Field(..., description="文件类型")
    mime_type: Optional[str] = Field(None, description="MIME类型")
    title: Optional[str] = Field(None, description="文档标题")
    author: Optional[str] = Field(None, description="作者")
    summary: Optional[str] = Field(None, description="摘要")
    status: str = Field(..., description="处理状态")
    processing_error: Optional[str] = Field(None, description="处理错误")
    page_count: Optional[int] = Field(None, description="页数")
    word_count: Optional[int] = Field(None, description="字数")
    chunk_count: int = Field(..., description="分块数量")
    is_vectorized: bool = Field(..., description="是否已向量化")
    embedding_model: Optional[str] = Field(None, description="嵌入模型")
    knowledge_base_id: int = Field(..., description="知识库ID")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")
    processed_at: Optional[str] = Field(None, description="处理完成时间")
    
    class Config:
        from_attributes = True


class DocumentUpdate(BaseModel):
    """文档更新模式"""
    title: Optional[str] = Field(None, description="文档标题")
    author: Optional[str] = Field(None, description="作者")
    summary: Optional[str] = Field(None, description="摘要")


class DocumentProcessingStatus(BaseModel):
    """文档处理状态"""
    document_id: int = Field(..., description="文档ID")
    status: str = Field(..., description="处理状态")
    progress: float = Field(..., description="处理进度 0-100")
    current_step: str = Field(..., description="当前步骤")
    total_steps: int = Field(..., description="总步骤数")
    error_message: Optional[str] = Field(None, description="错误信息")
    estimated_time: Optional[int] = Field(None, description="预估剩余时间（秒）")


class DocumentChunk(BaseModel):
    """文档块模式"""
    id: str = Field(..., description="块ID")
    content: str = Field(..., description="块内容")
    page_number: Optional[int] = Field(None, description="页码")
    chunk_index: int = Field(..., description="块索引")
    word_count: int = Field(..., description="字数")
    embedding: Optional[List[float]] = Field(None, description="向量嵌入")
    metadata: dict = Field(default_factory=dict, description="元数据")


class DocumentChunks(BaseModel):
    """文档分块响应"""
    document_id: int = Field(..., description="文档ID")
    chunks: List[DocumentChunk] = Field(..., description="文档块列表")
    total_chunks: int = Field(..., description="总块数")


class DocumentBulkUpload(BaseModel):
    """批量文档上传模式"""
    knowledge_base_id: int = Field(..., description="知识库ID")
    auto_process: bool = Field(True, description="是否自动处理")
    overwrite_existing: bool = Field(False, description="是否覆盖已存在文档")


class DocumentBulkOperation(BaseModel):
    """批量文档操作模式"""
    document_ids: List[int] = Field(..., description="文档ID列表")
    operation: str = Field(..., description="操作类型：delete, reprocess, move")
    target_knowledge_base_id: Optional[int] = Field(None, description="目标知识库ID（移动操作）")


class DocumentSearch(BaseModel):
    """文档搜索模式"""
    query: str = Field(..., min_length=1, description="搜索查询")
    knowledge_base_id: Optional[int] = Field(None, description="知识库ID")
    file_types: Optional[List[str]] = Field(None, description="文件类型过滤")
    status: Optional[str] = Field(None, description="状态过滤")
    date_from: Optional[str] = Field(None, description="起始日期")
    date_to: Optional[str] = Field(None, description="结束日期")


class DocumentDownload(BaseModel):
    """文档下载模式"""
    document_id: int = Field(..., description="文档ID")
    format: str = Field("original", description="下载格式：original, text, chunks")


class DocumentStats(BaseModel):
    """文档统计信息"""
    total_documents: int = Field(..., description="总文档数")
    total_size: int = Field(..., description="总大小（字节）")
    by_status: dict = Field(..., description="按状态统计")
    by_type: dict = Field(..., description="按类型统计")
    by_knowledge_base: dict = Field(..., description="按知识库统计")
    processing_queue: int = Field(..., description="处理队列长度")


class DocumentReprocess(BaseModel):
    """文档重新处理模式"""
    document_id: int = Field(..., description="文档ID")
    force: bool = Field(False, description="是否强制重新处理")
    new_chunk_size: Optional[int] = Field(None, description="新的分块大小")
    new_chunk_overlap: Optional[int] = Field(None, description="新的分块重叠")
    new_embedding_model: Optional[str] = Field(None, description="新的嵌入模型")
