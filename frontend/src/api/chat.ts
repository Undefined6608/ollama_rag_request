import { request, streamRequest } from './index'
import type { 
  ChatRequest, 
  ChatResponse, 
  Conversation, 
  Message,
  ModelList,
  PaginatedResponse
} from '@/types/chat'

export const chatApi = {
  // 发送聊天消息
  sendMessage: (chatRequest: ChatRequest): Promise<ChatResponse> => {
    return request.post('/chat/completions', chatRequest)
  },

  // 发送流式聊天消息
  sendStreamMessage: (
    chatRequest: ChatRequest,
    onChunk: (chunk: any) => void
  ): Promise<void> => {
    return streamRequest('/chat/stream', chatRequest, onChunk)
  },

  // 获取对话列表
  getConversations: (params?: {
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<Conversation>> => {
    return request.get('/chat/conversations', { params })
  },

  // 创建新对话
  createConversation: (data: {
    title?: string
    knowledge_base_id?: number
    model_name?: string
    system_prompt?: string
    temperature?: number
    max_tokens?: number
    top_p?: number
  }): Promise<Conversation> => {
    return request.post('/chat/conversations', data)
  },

  // 获取对话详情
  getConversation: (conversationId: number): Promise<Conversation> => {
    return request.get(`/chat/conversations/${conversationId}`)
  },

  // 更新对话
  updateConversation: (
    conversationId: number,
    data: {
      title?: string
      system_prompt?: string
      temperature?: number
      max_tokens?: number
      top_p?: number
    }
  ): Promise<Conversation> => {
    return request.put(`/chat/conversations/${conversationId}`, data)
  },

  // 删除对话
  deleteConversation: (conversationId: number): Promise<void> => {
    return request.delete(`/chat/conversations/${conversationId}`)
  },

  // 获取对话消息
  getConversationMessages: (
    conversationId: number,
    params?: {
      page?: number
      page_size?: number
    }
  ): Promise<PaginatedResponse<Message>> => {
    return request.get(`/chat/conversations/${conversationId}/messages`, { params })
  },

  // 评价消息
  rateMessage: (
    messageId: number,
    feedback: {
      rating?: number
      feedback?: string
    }
  ): Promise<void> => {
    return request.post(`/chat/messages/${messageId}/feedback`, feedback)
  },

  // 获取可用模型
  getModels: (): Promise<ModelList> => {
    return request.get('/chat/models')
  }
}
