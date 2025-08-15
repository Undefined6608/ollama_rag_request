import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatApi } from '@/api/chat'
import type { 
  Conversation, 
  Message, 
  ChatRequest, 
  ChatResponse,
  Model 
} from '@/types/chat'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const conversations = ref<Conversation[]>([])
  const currentConversation = ref<Conversation | null>(null)
  const messages = ref<Message[]>([])
  const models = ref<Model[]>([])
  const currentModel = ref<string>('')
  const loading = ref(false)
  const streaming = ref(false)

  // 计算属性
  const hasConversations = computed(() => conversations.value.length > 0)
  const hasMessages = computed(() => messages.value.length > 0)
  const canSendMessage = computed(() => !loading.value && !streaming.value)

  // Actions
  const loadConversations = async (): Promise<void> => {
    try {
      loading.value = true
      const response = await chatApi.getConversations()
      conversations.value = response.items
    } catch (error) {
      console.error('加载对话列表失败:', error)
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  const createConversation = async (data: {
    title?: string
    knowledge_base_id?: number
    model_name?: string
    system_prompt?: string
  }): Promise<Conversation> => {
    try {
      loading.value = true
      const conversation = await chatApi.createConversation(data)
      conversations.value.unshift(conversation)
      return conversation
    } catch (error) {
      console.error('创建对话失败:', error)
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  const selectConversation = async (conversation: Conversation): Promise<void> => {
    try {
      currentConversation.value = conversation
      loading.value = true
      const response = await chatApi.getConversationMessages(conversation.id)
      messages.value = response.items
    } catch (error) {
      console.error('加载对话消息失败:', error)
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  const sendMessage = async (request: ChatRequest): Promise<ChatResponse> => {
    try {
      loading.value = true
      
      // 添加用户消息到本地
      const userMessage: Message = {
        id: Date.now(), // 临时ID
        content: request.message,
        role: 'user',
        conversation_id: request.conversation_id || 0,
        created_at: new Date().toISOString()
      }
      messages.value.push(userMessage)

      // 发送请求
      const response = await chatApi.sendMessage(request)
      
      // 添加助手回复到本地
      const assistantMessage: Message = {
        id: response.message_id,
        content: response.answer,
        role: 'assistant',
        conversation_id: response.conversation_id,
        model_name: response.model_name,
        generation_time: response.generation_time,
        token_count: response.token_count,
        retrieved_chunks: JSON.stringify(response.retrieved_documents),
        created_at: response.timestamp
      }
      messages.value.push(assistantMessage)

      return response
    } catch (error) {
      console.error('发送消息失败:', error)
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  const sendStreamMessage = async (
    request: ChatRequest,
    onChunk: (chunk: any) => void
  ): Promise<void> => {
    try {
      streaming.value = true
      
      // 添加用户消息到本地
      const userMessage: Message = {
        id: Date.now(),
        content: request.message,
        role: 'user',
        conversation_id: request.conversation_id || 0,
        created_at: new Date().toISOString()
      }
      messages.value.push(userMessage)

      // 创建助手消息占位符
      const assistantMessage: Message = {
        id: Date.now() + 1,
        content: '',
        role: 'assistant',
        conversation_id: request.conversation_id || 0,
        created_at: new Date().toISOString()
      }
      messages.value.push(assistantMessage)

      // 发送流式请求
      await chatApi.sendStreamMessage(request, (chunk) => {
        if (chunk.type === 'generation' && chunk.content) {
          // 更新助手消息内容
          const lastMessage = messages.value[messages.value.length - 1]
          if (lastMessage.role === 'assistant') {
            lastMessage.content += chunk.content
          }
        }
        onChunk(chunk)
      })

    } catch (error) {
      console.error('流式发送消息失败:', error)
      return Promise.reject(error)
    } finally {
      streaming.value = false
    }
  }

  const deleteConversation = async (conversationId: number): Promise<void> => {
    try {
      await chatApi.deleteConversation(conversationId)
      conversations.value = conversations.value.filter(c => c.id !== conversationId)
      
      if (currentConversation.value?.id === conversationId) {
        currentConversation.value = null
        messages.value = []
      }
    } catch (error) {
      console.error('删除对话失败:', error)
      return Promise.reject(error)
    }
  }

  const loadModels = async (): Promise<void> => {
    try {
      const response = await chatApi.getModels()
      models.value = response.models
      if (!currentModel.value && response.default_model) {
        currentModel.value = response.default_model
      }
    } catch (error) {
      console.error('加载模型列表失败:', error)
      return Promise.reject(error)
    }
  }

  const rateMessage = async (
    messageId: number, 
    rating: number, 
    feedback?: string
  ): Promise<void> => {
    try {
      await chatApi.rateMessage(messageId, { rating, feedback })
      
      // 更新本地消息
      const message = messages.value.find(m => m.id === messageId)
      if (message) {
        message.rating = rating
        message.feedback = feedback
      }
    } catch (error) {
      console.error('评价消息失败:', error)
      return Promise.reject(error)
    }
  }

  const clearCurrentConversation = () => {
    currentConversation.value = null
    messages.value = []
  }

  const clearMessages = () => {
    messages.value = []
  }

  const setCurrentModel = (modelName: string) => {
    currentModel.value = modelName
    localStorage.setItem('selected_model', modelName)
  }

  // 初始化
  const initChatStore = () => {
    const savedModel = localStorage.getItem('selected_model')
    if (savedModel) {
      currentModel.value = savedModel
    }
  }

  // 立即执行初始化
  initChatStore()

  return {
    // 状态
    conversations,
    currentConversation,
    messages,
    models,
    currentModel,
    loading,
    streaming,
    
    // 计算属性
    hasConversations,
    hasMessages,
    canSendMessage,
    
    // Actions
    loadConversations,
    createConversation,
    selectConversation,
    sendMessage,
    sendStreamMessage,
    deleteConversation,
    loadModels,
    rateMessage,
    clearCurrentConversation,
    clearMessages,
    setCurrentModel,
    initChatStore
  }
})
