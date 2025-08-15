"""
聊天对话相关数据模式
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """聊天消息模式"""
    role: str = Field(..., description="消息角色：user, assistant, system")
    content: str = Field(..., description="消息内容")
    
    
class ChatRequest(BaseModel):
    """聊天请求模式"""
    message: str = Field(..., min_length=1, description="用户消息")
    conversation_id: Optional[int] = Field(None, description="对话ID")
    knowledge_base_id: Optional[int] = Field(None, description="知识库ID")
    
    # 检索参数
    use_retrieval: bool = Field(True, description="是否使用检索")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="检索文档数量")
    score_threshold: Optional[float] = Field(0.7, ge=0.0, le=1.0, description="相似度阈值")
    
    # 生成参数
    model_name: Optional[str] = Field(None, description="模型名称")
    max_tokens: Optional[int] = Field(2048, ge=1, le=8192, description="最大token数")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="温度")
    top_p: Optional[float] = Field(0.9, ge=0.0, le=1.0, description="Top-p采样")
    system_prompt: Optional[str] = Field(None, description="系统提示词")
    
    # 控制参数
    stream: bool = Field(False, description="是否流式响应")
    include_sources: bool = Field(True, description="是否包含来源信息")
    show_thinking: bool = Field(False, description="是否显示思考过程")


class RetrievedDocument(BaseModel):
    """检索到的文档"""
    chunk_id: str = Field(..., description="文档块ID")
    content: str = Field(..., description="文档内容")
    score: float = Field(..., description="相似度分数")
    document_id: int = Field(..., description="文档ID")
    document_name: str = Field(..., description="文档名称")
    page_number: Optional[int] = Field(None, description="页码")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")


class ThinkingStep(BaseModel):
    """思考步骤"""
    step: int = Field(..., description="步骤序号")
    description: str = Field(..., description="步骤描述")
    details: Optional[str] = Field(None, description="步骤详情")
    duration: Optional[float] = Field(None, description="耗时（秒）")


class ChatResponse(BaseModel):
    """聊天响应模式"""
    answer: str = Field(..., description="回答内容")
    conversation_id: int = Field(..., description="对话ID")
    message_id: int = Field(..., description="消息ID")
    
    # 检索信息
    retrieved_documents: List[RetrievedDocument] = Field(default_factory=list, description="检索到的文档")
    retrieval_time: Optional[float] = Field(None, description="检索耗时（秒）")
    
    # 生成信息
    model_name: str = Field(..., description="使用的模型")
    generation_time: float = Field(..., description="生成耗时（秒）")
    token_count: Optional[int] = Field(None, description="生成token数")
    
    # 思考过程
    thinking_steps: List[ThinkingStep] = Field(default_factory=list, description="思考步骤")
    
    # 元信息
    timestamp: str = Field(..., description="响应时间戳")
    total_time: float = Field(..., description="总耗时（秒）")


class ChatStreamChunk(BaseModel):
    """流式聊天响应块"""
    type: str = Field(..., description="数据类型：thinking, retrieval, generation, done")
    content: Optional[str] = Field(None, description="内容")
    data: Optional[Dict[str, Any]] = Field(None, description="附加数据")
    finished: bool = Field(False, description="是否完成")


class ConversationCreate(BaseModel):
    """对话创建模式"""
    title: Optional[str] = Field(None, description="对话标题")
    knowledge_base_id: Optional[int] = Field(None, description="知识库ID")
    model_name: Optional[str] = Field(None, description="模型名称")
    system_prompt: Optional[str] = Field(None, description="系统提示词")
    temperature: Optional[float] = Field(0.7, description="温度")
    max_tokens: Optional[int] = Field(2048, description="最大token数")
    top_p: Optional[float] = Field(0.9, description="Top-p")


class ConversationResponse(BaseModel):
    """对话响应模式"""
    id: int = Field(..., description="对话ID")
    title: Optional[str] = Field(None, description="对话标题")
    knowledge_base_id: Optional[int] = Field(None, description="知识库ID")
    model_name: Optional[str] = Field(None, description="模型名称")
    system_prompt: Optional[str] = Field(None, description="系统提示词")
    temperature: Optional[float] = Field(None, description="温度")
    max_tokens: Optional[int] = Field(None, description="最大token数")
    top_p: Optional[float] = Field(None, description="Top-p")
    is_active: bool = Field(..., description="是否激活")
    message_count: int = Field(..., description="消息数量")
    user_id: int = Field(..., description="用户ID")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class ConversationUpdate(BaseModel):
    """对话更新模式"""
    title: Optional[str] = Field(None, description="对话标题")
    system_prompt: Optional[str] = Field(None, description="系统提示词")
    temperature: Optional[float] = Field(None, description="温度")
    max_tokens: Optional[int] = Field(None, description="最大token数")
    top_p: Optional[float] = Field(None, description="Top-p")


class MessageResponse(BaseModel):
    """消息响应模式"""
    id: int = Field(..., description="消息ID")
    content: str = Field(..., description="消息内容")
    role: str = Field(..., description="消息角色")
    retrieved_chunks: Optional[str] = Field(None, description="检索块信息")
    retrieval_score: Optional[float] = Field(None, description="检索分数")
    model_name: Optional[str] = Field(None, description="生成模型")
    generation_time: Optional[float] = Field(None, description="生成耗时")
    token_count: Optional[int] = Field(None, description="token数量")
    rating: Optional[int] = Field(None, description="用户评分")
    feedback: Optional[str] = Field(None, description="用户反馈")
    conversation_id: int = Field(..., description="对话ID")
    created_at: str = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class MessageFeedback(BaseModel):
    """消息反馈模式"""
    message_id: int = Field(..., description="消息ID")
    rating: Optional[int] = Field(None, ge=1, le=5, description="评分 1-5")
    feedback: Optional[str] = Field(None, description="反馈内容")


class ChatHistory(BaseModel):
    """聊天历史模式"""
    conversation_id: int = Field(..., description="对话ID")
    messages: List[MessageResponse] = Field(..., description="消息列表")
    total_messages: int = Field(..., description="总消息数")


class ModelInfo(BaseModel):
    """模型信息"""
    name: str = Field(..., description="模型名称")
    size: str = Field(..., description="模型大小")
    description: str = Field(..., description="模型描述")
    parameters: int = Field(..., description="参数量")
    context_length: int = Field(..., description="上下文长度")
    languages: List[str] = Field(..., description="支持语言")
    capabilities: List[str] = Field(..., description="能力列表")
    is_available: bool = Field(..., description="是否可用")


class ModelList(BaseModel):
    """模型列表"""
    models: List[ModelInfo] = Field(..., description="模型列表")
    default_model: str = Field(..., description="默认模型")
    total_models: int = Field(..., description="模型总数")
