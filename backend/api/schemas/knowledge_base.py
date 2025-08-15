"""
知识库相关数据模式
"""
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class KnowledgeBaseBase(BaseModel):
    """知识库基础模式"""
    name: str = Field(..., min_length=1, max_length=100, description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    embedding_model: Optional[str] = Field(None, description="嵌入模型")
    chunk_size: Optional[int] = Field(512, ge=100, le=2048, description="文档分块大小")
    chunk_overlap: Optional[int] = Field(50, ge=0, le=200, description="分块重叠大小")


class KnowledgeBaseCreate(KnowledgeBaseBase):
    """知识库创建模式"""
    pass


class KnowledgeBaseUpdate(BaseModel):
    """知识库更新模式"""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    embedding_model: Optional[str] = Field(None, description="嵌入模型")
    chunk_size: Optional[int] = Field(None, ge=100, le=2048, description="文档分块大小")
    chunk_overlap: Optional[int] = Field(None, ge=0, le=200, description="分块重叠大小")
    is_active: Optional[bool] = Field(None, description="是否激活")


class KnowledgeBaseResponse(KnowledgeBaseBase):
    """知识库响应模式"""
    id: int = Field(..., description="知识库ID")
    vector_collection_name: Optional[str] = Field(None, description="向量集合名称")
    is_active: bool = Field(..., description="是否激活")
    document_count: int = Field(..., description="文档数量")
    total_chunks: int = Field(..., description="总块数")
    owner_id: int = Field(..., description="所有者ID")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class KnowledgeBaseStats(BaseModel):
    """知识库统计信息"""
    id: int = Field(..., description="知识库ID")
    name: str = Field(..., description="知识库名称")
    document_count: int = Field(..., description="文档数量")
    total_chunks: int = Field(..., description="总块数")
    total_size: int = Field(..., description="总大小（字节）")
    last_updated: str = Field(..., description="最后更新时间")
    processing_status: dict = Field(..., description="处理状态统计")


class KnowledgeBaseBulkDelete(BaseModel):
    """知识库批量删除模式"""
    knowledge_base_ids: List[int] = Field(..., description="知识库ID列表")
    force: bool = Field(False, description="是否强制删除（包含文档）")


class KnowledgeBaseSearch(BaseModel):
    """知识库搜索模式"""
    query: str = Field(..., min_length=1, description="搜索查询")
    knowledge_base_ids: Optional[List[int]] = Field(None, description="指定知识库ID列表")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="返回结果数量")
    score_threshold: Optional[float] = Field(0.7, ge=0.0, le=1.0, description="相似度阈值")


class KnowledgeBaseSearchResult(BaseModel):
    """知识库搜索结果"""
    chunk_id: str = Field(..., description="文档块ID")
    content: str = Field(..., description="文档内容")
    score: float = Field(..., description="相似度分数")
    document_id: int = Field(..., description="文档ID")
    document_name: str = Field(..., description="文档名称")
    knowledge_base_id: int = Field(..., description="知识库ID")
    metadata: dict = Field(default_factory=dict, description="元数据")


class KnowledgeBaseConfig(BaseModel):
    """知识库配置模式"""
    embedding_model: str = Field(..., description="嵌入模型")
    chunk_size: int = Field(..., ge=100, le=2048, description="文档分块大小")
    chunk_overlap: int = Field(..., ge=0, le=200, description="分块重叠大小")
    vector_dimension: int = Field(..., description="向量维度")
    distance_metric: str = Field("cosine", description="距离度量方式")
    index_type: str = Field("HNSW", description="索引类型")


class KnowledgeBaseRebuild(BaseModel):
    """知识库重建模式"""
    knowledge_base_id: int = Field(..., description="知识库ID")
    embedding_model: Optional[str] = Field(None, description="新的嵌入模型")
    chunk_size: Optional[int] = Field(None, ge=100, le=2048, description="新的分块大小")
    chunk_overlap: Optional[int] = Field(None, ge=0, le=200, description="新的分块重叠")
    force: bool = Field(False, description="是否强制重建")
