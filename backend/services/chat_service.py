"""
聊天对话服务
"""
import json
import time
from datetime import datetime
from typing import AsyncIterator, Dict, List, Optional, Tuple

from loguru import logger

from backend.api.schemas.chat import (
    ChatRequest, ChatResponse, RetrievedDocument, ThinkingStep
)
from backend.core.config import settings
from backend.models.conversation import Conversation, Message, MessageRole
from backend.services.embedding_service import EmbeddingService
from backend.services.ollama_service import OllamaService
from backend.services.vector_service import VectorService


class ChatService:
    """聊天服务类"""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
        self.ollama_service = OllamaService()
        
    async def process_chat_request(
        self, 
        request: ChatRequest,
        user_id: int,
        conversation: Optional[Conversation] = None
    ) -> ChatResponse:
        """处理聊天请求"""
        start_time = time.time()
        thinking_steps = []
        
        try:
            # 步骤1：准备对话
            step_start = time.time()
            if not conversation:
                conversation = await self._create_or_get_conversation(
                    request, user_id
                )
            
            thinking_steps.append(ThinkingStep(
                step=1,
                description="准备对话上下文",
                duration=time.time() - step_start
            ))
            
            # 步骤2：检索相关文档
            retrieved_docs = []
            retrieval_time = 0
            
            if request.use_retrieval and request.knowledge_base_id:
                step_start = time.time()
                retrieved_docs = await self._retrieve_relevant_documents(
                    request.message,
                    request.knowledge_base_id,
                    request.top_k,
                    request.score_threshold
                )
                retrieval_time = time.time() - step_start
                
                thinking_steps.append(ThinkingStep(
                    step=2,
                    description=f"检索到 {len(retrieved_docs)} 个相关文档",
                    details=f"检索阈值: {request.score_threshold}, Top-K: {request.top_k}",
                    duration=retrieval_time
                ))
            
            # 步骤3：构建提示词
            step_start = time.time()
            messages = await self._build_messages(
                request, conversation, retrieved_docs
            )
            
            thinking_steps.append(ThinkingStep(
                step=3,
                description="构建对话提示词",
                details=f"包含 {len(messages)} 条消息",
                duration=time.time() - step_start
            ))
            
            # 步骤4：生成回答
            step_start = time.time()
            model_name = request.model_name or conversation.model_name or settings.OLLAMA_MODEL
            
            generation_params = {
                "temperature": request.temperature or conversation.temperature or settings.GENERATION_TEMPERATURE,
                "max_tokens": request.max_tokens or conversation.max_tokens or settings.GENERATION_MAX_TOKENS,
                "top_p": request.top_p or conversation.top_p or settings.GENERATION_TOP_P
            }
            
            response = await self.ollama_service.chat_completion(
                messages=messages,
                model=model_name,
                stream=False,
                **generation_params
            )
            
            generation_time = time.time() - step_start
            answer = response.get("message", {}).get("content", "")
            
            thinking_steps.append(ThinkingStep(
                step=4,
                description="生成回答",
                details=f"模型: {model_name}, 温度: {generation_params['temperature']}",
                duration=generation_time
            ))
            
            # 步骤5：保存消息
            step_start = time.time()
            user_message, assistant_message = await self._save_messages(
                conversation, request, retrieved_docs, answer, 
                model_name, generation_time
            )
            
            thinking_steps.append(ThinkingStep(
                step=5,
                description="保存对话记录",
                duration=time.time() - step_start
            ))
            
            # 构建响应
            total_time = time.time() - start_time
            
            return ChatResponse(
                answer=answer,
                conversation_id=conversation.id,
                message_id=assistant_message.id,
                retrieved_documents=retrieved_docs,
                retrieval_time=retrieval_time,
                model_name=model_name,
                generation_time=generation_time,
                token_count=response.get("eval_count"),
                thinking_steps=thinking_steps if request.show_thinking else [],
                timestamp=datetime.utcnow().isoformat(),
                total_time=total_time
            )
            
        except Exception as e:
            logger.error(f"处理聊天请求失败: {e}")
            raise Exception(f"聊天服务错误: {e}")
    
    async def process_stream_chat_request(
        self,
        request: ChatRequest,
        user_id: int,
        conversation: Optional[Conversation] = None
    ) -> AsyncIterator[Dict]:
        """处理流式聊天请求"""
        try:
            # 准备阶段
            yield {
                "type": "thinking",
                "content": "正在准备对话...",
                "finished": False
            }
            
            if not conversation:
                conversation = await self._create_or_get_conversation(
                    request, user_id
                )
            
            # 检索阶段
            if request.use_retrieval and request.knowledge_base_id:
                yield {
                    "type": "thinking",
                    "content": "正在检索相关文档...",
                    "finished": False
                }
                
                retrieved_docs = await self._retrieve_relevant_documents(
                    request.message,
                    request.knowledge_base_id,
                    request.top_k,
                    request.score_threshold
                )
                
                yield {
                    "type": "retrieval",
                    "content": f"检索到 {len(retrieved_docs)} 个相关文档",
                    "data": {"documents": [doc.dict() for doc in retrieved_docs]},
                    "finished": False
                }
            else:
                retrieved_docs = []
            
            # 生成阶段
            yield {
                "type": "thinking",
                "content": "正在生成回答...",
                "finished": False
            }
            
            messages = await self._build_messages(
                request, conversation, retrieved_docs
            )
            
            model_name = request.model_name or conversation.model_name or settings.OLLAMA_MODEL
            generation_params = {
                "temperature": request.temperature or conversation.temperature or settings.GENERATION_TEMPERATURE,
                "max_tokens": request.max_tokens or conversation.max_tokens or settings.GENERATION_MAX_TOKENS,
                "top_p": request.top_p or conversation.top_p or settings.GENERATION_TOP_P
            }
            
            # 流式生成
            full_answer = ""
            start_time = time.time()
            
            async for chunk in await self.ollama_service.chat_completion(
                messages=messages,
                model=model_name,
                stream=True,
                **generation_params
            ):
                if chunk.get("message", {}).get("content"):
                    content = chunk["message"]["content"]
                    full_answer += content
                    
                    yield {
                        "type": "generation",
                        "content": content,
                        "finished": False
                    }
                
                if chunk.get("done", False):
                    generation_time = time.time() - start_time
                    
                    # 保存消息
                    user_message, assistant_message = await self._save_messages(
                        conversation, request, retrieved_docs, full_answer,
                        model_name, generation_time
                    )
                    
                    yield {
                        "type": "done",
                        "content": "",
                        "data": {
                            "conversation_id": conversation.id,
                            "message_id": assistant_message.id,
                            "generation_time": generation_time,
                            "model_name": model_name
                        },
                        "finished": True
                    }
                    break
                    
        except Exception as e:
            logger.error(f"流式聊天处理失败: {e}")
            yield {
                "type": "error",
                "content": f"聊天服务错误: {e}",
                "finished": True
            }
    
    async def _create_or_get_conversation(
        self, 
        request: ChatRequest, 
        user_id: int
    ) -> Conversation:
        """创建或获取对话"""
        if request.conversation_id:
            # TODO: 从数据库获取对话
            # conversation = await get_conversation_by_id(request.conversation_id)
            # if conversation and conversation.user_id == user_id:
            #     return conversation
            pass
        
        # 创建新对话（这里简化处理，实际应该保存到数据库）
        conversation = Conversation(
            id=1,  # 临时ID
            title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
            knowledge_base_id=request.knowledge_base_id,
            model_name=request.model_name,
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            top_p=request.top_p,
            user_id=user_id,
            is_active=True,
            message_count=0
        )
        
        return conversation
    
    async def _retrieve_relevant_documents(
        self,
        query: str,
        knowledge_base_id: int,
        top_k: int = 5,
        score_threshold: float = 0.7
    ) -> List[RetrievedDocument]:
        """检索相关文档"""
        try:
            # 对查询进行向量化
            query_embedding = await self.embedding_service.encode_single_text(query)
            
            if not query_embedding:
                logger.warning("查询向量化失败")
                return []
            
            # 在向量数据库中搜索
            collection_name = f"kb_{knowledge_base_id}"
            search_results = await self.vector_service.search_vectors(
                collection_name=collection_name,
                query_vector=query_embedding,
                top_k=top_k,
                score_threshold=score_threshold
            )
            
            # 转换为RetrievedDocument对象
            retrieved_docs = []
            for result in search_results:
                payload = result.get("payload", {})
                
                doc = RetrievedDocument(
                    chunk_id=result["id"],
                    content=payload.get("content", ""),
                    score=result["score"],
                    document_id=payload.get("document_id", 0),
                    document_name=payload.get("document_name", ""),
                    page_number=payload.get("page_number"),
                    metadata=payload
                )
                retrieved_docs.append(doc)
            
            logger.info(f"检索到 {len(retrieved_docs)} 个相关文档")
            return retrieved_docs
            
        except Exception as e:
            logger.error(f"检索相关文档失败: {e}")
            return []
    
    async def _build_messages(
        self,
        request: ChatRequest,
        conversation: Conversation,
        retrieved_docs: List[RetrievedDocument]
    ) -> List[Dict[str, str]]:
        """构建对话消息"""
        messages = []
        
        # 系统提示词
        system_prompt = request.system_prompt or conversation.system_prompt
        if not system_prompt and retrieved_docs:
            system_prompt = self._build_rag_system_prompt()
        
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # TODO: 添加历史消息
        # 这里应该从数据库获取对话的历史消息
        
        # 构建用户消息
        user_content = request.message
        
        # 如果有检索到的文档，添加上下文
        if retrieved_docs:
            context_parts = []
            for i, doc in enumerate(retrieved_docs, 1):
                context_parts.append(
                    f"文档{i}（来源：{doc.document_name}，相关度：{doc.score:.3f}）：\n{doc.content}"
                )
            
            context = "\n\n".join(context_parts)
            user_content = f"参考以下相关文档回答问题：\n\n{context}\n\n问题：{request.message}"
        
        messages.append({
            "role": "user", 
            "content": user_content
        })
        
        return messages
    
    def _build_rag_system_prompt(self) -> str:
        """构建RAG系统提示词"""
        return """你是一个智能助手，需要基于提供的参考文档来回答用户的问题。

请遵循以下原则：
1. 主要基于参考文档中的信息来回答问题
2. 如果参考文档中没有相关信息，请诚实地说明
3. 回答要准确、简洁、有条理
4. 可以适当补充你的专业知识，但要明确区分哪些是文档内容，哪些是你的补充
5. 如果问题涉及多个文档，请综合分析
6. 引用文档内容时，可以提及文档来源

请用中文回答问题。"""
    
    async def _save_messages(
        self,
        conversation: Conversation,
        request: ChatRequest,
        retrieved_docs: List[RetrievedDocument],
        answer: str,
        model_name: str,
        generation_time: float
    ) -> Tuple[Message, Message]:
        """保存消息到数据库"""
        # TODO: 实际保存到数据库
        # 这里简化处理，返回模拟的Message对象
        
        # 用户消息
        user_message = Message(
            id=1,  # 临时ID
            content=request.message,
            role=MessageRole.USER,
            retrieved_chunks=json.dumps([doc.dict() for doc in retrieved_docs]) if retrieved_docs else None,
            retrieval_score=max([doc.score for doc in retrieved_docs]) if retrieved_docs else None,
            conversation_id=conversation.id
        )
        
        # 助手消息
        assistant_message = Message(
            id=2,  # 临时ID
            content=answer,
            role=MessageRole.ASSISTANT,
            model_name=model_name,
            generation_time=generation_time,
            conversation_id=conversation.id
        )
        
        return user_message, assistant_message
    
    async def get_conversation_history(
        self, 
        conversation_id: int, 
        limit: int = 50
    ) -> List[Message]:
        """获取对话历史"""
        # TODO: 从数据库获取对话历史
        return []
    
    async def rate_message(
        self, 
        message_id: int, 
        rating: int, 
        feedback: Optional[str] = None
    ) -> bool:
        """评价消息"""
        try:
            # TODO: 更新数据库中的消息评分
            logger.info(f"消息 {message_id} 被评分: {rating}")
            return True
        except Exception as e:
            logger.error(f"评价消息失败: {e}")
            return False
    
    async def get_available_models(self) -> List[Dict]:
        """获取可用模型列表"""
        try:
            models = await self.ollama_service.list_models()
            return [
                {
                    "name": model.get("name", ""),
                    "size": model.get("size", 0),
                    "modified_at": model.get("modified_at", ""),
                    "digest": model.get("digest", ""),
                    "is_available": True
                }
                for model in models
            ]
        except Exception as e:
            logger.error(f"获取模型列表失败: {e}")
            return []
    
    async def health_check(self) -> Dict[str, bool]:
        """健康检查"""
        return {
            "embedding_service": await self.embedding_service.health_check(),
            "vector_service": await self.vector_service.health_check(),
            "ollama_service": await self.ollama_service.health_check()
        }
