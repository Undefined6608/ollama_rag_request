// 聊天对话相关类型定义

export interface Message {
  id: number
  content: string
  role: 'user' | 'assistant' | 'system'
  retrieved_chunks?: string
  retrieval_score?: number
  model_name?: string
  generation_time?: number
  token_count?: number
  rating?: number
  feedback?: string
  conversation_id: number
  created_at: string
}

export interface Conversation {
  id: number
  title?: string
  knowledge_base_id?: number
  model_name?: string
  system_prompt?: string
  temperature?: number
  max_tokens?: number
  top_p?: number
  is_active: boolean
  message_count: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface ChatRequest {
  message: string
  conversation_id?: number
  knowledge_base_id?: number
  use_retrieval?: boolean
  top_k?: number
  score_threshold?: number
  model_name?: string
  max_tokens?: number
  temperature?: number
  top_p?: number
  system_prompt?: string
  stream?: boolean
  include_sources?: boolean
  show_thinking?: boolean
}

export interface RetrievedDocument {
  chunk_id: string
  content: string
  score: number
  document_id: number
  document_name: string
  page_number?: number
  metadata: Record<string, any>
}

export interface ThinkingStep {
  step: number
  description: string
  details?: string
  duration?: number
}

export interface ChatResponse {
  answer: string
  conversation_id: number
  message_id: number
  retrieved_documents: RetrievedDocument[]
  retrieval_time?: number
  model_name: string
  generation_time: number
  token_count?: number
  thinking_steps: ThinkingStep[]
  timestamp: string
  total_time: number
}

export interface Model {
  name: string
  size: string
  description: string
  parameters: number
  context_length: number
  languages: string[]
  capabilities: string[]
  is_available: boolean
}

export interface ModelList {
  models: Model[]
  default_model: string
  total_models: number
}

export interface StreamChunk {
  type: 'thinking' | 'retrieval' | 'generation' | 'done' | 'error'
  content?: string
  data?: Record<string, any>
  finished: boolean
}

export interface ConversationCreate {
  title?: string
  knowledge_base_id?: number
  model_name?: string
  system_prompt?: string
  temperature?: number
  max_tokens?: number
  top_p?: number
}

export interface ConversationUpdate {
  title?: string
  system_prompt?: string
  temperature?: number
  max_tokens?: number
  top_p?: number
}

export interface MessageFeedback {
  message_id: number
  rating?: number
  feedback?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}
