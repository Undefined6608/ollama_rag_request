"""
聊天对话API端点
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from loguru import logger

from backend.api.schemas.chat import (
    ChatRequest, ChatResponse, ConversationCreate, ConversationResponse,
    ConversationUpdate, MessageResponse, MessageFeedback, ModelList
)
from backend.api.schemas.common import StatusResponse, PaginatedResponse
from backend.services.chat_service import ChatService

router = APIRouter()

# 依赖注入
def get_chat_service() -> ChatService:
    return ChatService()

def get_current_user_id() -> int:
    # TODO: 实现用户认证，从JWT token获取用户ID
    return 1


@router.post("/completions", response_model=ChatResponse)
async def chat_completion(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
    current_user_id: int = Depends(get_current_user_id)
):
    """
    聊天补全
    
    发送消息并获取AI回复。支持基于知识库的检索增强生成。
    """
    try:
        response = await chat_service.process_chat_request(
            request=request,
            user_id=current_user_id
        )
        return response
        
    except Exception as e:
        logger.error(f"聊天补全失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"聊天服务错误: {e}"
        )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
    current_user_id: int = Depends(get_current_user_id)
):
    """
    流式聊天补全
    
    发送消息并以流式方式获取AI回复，适用于长回答的实时显示。
    """
    try:
        async def generate():
            async for chunk in await chat_service.process_stream_chat_request(
                request=request,
                user_id=current_user_id
            ):
                import json
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream"
            }
        )
        
    except Exception as e:
        logger.error(f"流式聊天失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"流式聊天服务错误: {e}"
        )


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    request: ConversationCreate,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    创建新对话
    
    创建一个新的对话会话，可以指定知识库、模型和系统提示词。
    """
    try:
        # TODO: 实现对话创建逻辑
        conversation = ConversationResponse(
            id=1,
            title=request.title or "新对话",
            knowledge_base_id=request.knowledge_base_id,
            model_name=request.model_name,
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            top_p=request.top_p,
            is_active=True,
            message_count=0,
            user_id=current_user_id,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z"
        )
        
        return conversation
        
    except Exception as e:
        logger.error(f"创建对话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建对话失败: {e}"
        )


@router.get("/conversations", response_model=PaginatedResponse[ConversationResponse])
async def list_conversations(
    page: int = 1,
    page_size: int = 20,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    获取对话列表
    
    分页获取当前用户的所有对话会话。
    """
    try:
        # TODO: 实现对话列表获取逻辑
        conversations = []
        total = 0
        
        return PaginatedResponse(
            items=conversations,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
            has_next=page * page_size < total,
            has_prev=page > 1
        )
        
    except Exception as e:
        logger.error(f"获取对话列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取对话列表失败: {e}"
        )


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    获取对话详情
    
    获取指定对话的详细信息。
    """
    try:
        # TODO: 实现对话详情获取逻辑
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取对话详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取对话详情失败: {e}"
        )


@router.put("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: int,
    request: ConversationUpdate,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    更新对话
    
    更新对话的标题、系统提示词等设置。
    """
    try:
        # TODO: 实现对话更新逻辑
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新对话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新对话失败: {e}"
        )


@router.delete("/conversations/{conversation_id}", response_model=StatusResponse)
async def delete_conversation(
    conversation_id: int,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    删除对话
    
    删除指定的对话及其所有消息。
    """
    try:
        # TODO: 实现对话删除逻辑
        return StatusResponse(
            success=True,
            message="对话删除成功"
        )
        
    except Exception as e:
        logger.error(f"删除对话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除对话失败: {e}"
        )


@router.get("/conversations/{conversation_id}/messages", response_model=PaginatedResponse[MessageResponse])
async def get_conversation_messages(
    conversation_id: int,
    page: int = 1,
    page_size: int = 50,
    current_user_id: int = Depends(get_current_user_id)
):
    """
    获取对话消息
    
    分页获取指定对话的所有消息记录。
    """
    try:
        # TODO: 实现消息列表获取逻辑
        messages = []
        total = 0
        
        return PaginatedResponse(
            items=messages,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size,
            has_next=page * page_size < total,
            has_prev=page > 1
        )
        
    except Exception as e:
        logger.error(f"获取对话消息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取对话消息失败: {e}"
        )


@router.post("/messages/{message_id}/feedback", response_model=StatusResponse)
async def submit_message_feedback(
    message_id: int,
    feedback: MessageFeedback,
    chat_service: ChatService = Depends(get_chat_service),
    current_user_id: int = Depends(get_current_user_id)
):
    """
    提交消息反馈
    
    对AI回复进行评分和反馈，用于模型优化。
    """
    try:
        success = await chat_service.rate_message(
            message_id=message_id,
            rating=feedback.rating,
            feedback=feedback.feedback
        )
        
        if success:
            return StatusResponse(
                success=True,
                message="反馈提交成功"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="反馈提交失败"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"提交消息反馈失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"提交反馈失败: {e}"
        )


@router.get("/models", response_model=ModelList)
async def list_available_models(
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    获取可用模型列表
    
    获取Ollama中所有可用的语言模型。
    """
    try:
        models = await chat_service.get_available_models()
        
        # 转换为ModelInfo格式
        model_infos = []
        for model in models:
            model_infos.append({
                "name": model.get("name", ""),
                "size": model.get("size", ""),
                "description": f"大小: {model.get('size', 'unknown')}",
                "parameters": 0,  # TODO: 解析参数量
                "context_length": 4096,  # 默认上下文长度
                "languages": ["zh", "en"],
                "capabilities": ["chat", "completion"],
                "is_available": model.get("is_available", True)
            })
        
        return ModelList(
            models=model_infos,
            default_model=models[0].get("name", "") if models else "",
            total_models=len(models)
        )
        
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取模型列表失败: {e}"
        )
