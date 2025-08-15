// 通用类型定义

export interface ApiResponse<T = any> {
  success: boolean
  message: string
  data?: T
}

export interface ErrorResponse {
  error: boolean
  error_code: string
  error_message: string
  details?: Record<string, any>
  timestamp: string
}

export interface PaginationParams {
  page?: number
  page_size?: number
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

export interface SelectOption {
  label: string
  value: string | number
  disabled?: boolean
}

export interface TableColumn {
  prop: string
  label: string
  width?: string | number
  minWidth?: string | number
  fixed?: boolean | 'left' | 'right'
  sortable?: boolean
  filterable?: boolean
  formatter?: (row: any, column: any, cellValue: any) => string
}

export interface MenuItem {
  name: string
  path: string
  title: string
  icon?: string
  children?: MenuItem[]
  meta?: {
    requiresAuth?: boolean
    roles?: string[]
    hidden?: boolean
  }
}

export interface UploadFile {
  name: string
  size: number
  type: string
  url?: string
  status?: 'ready' | 'uploading' | 'success' | 'error'
  percent?: number
  response?: any
  error?: string
}

export interface SearchParams {
  keyword?: string
  filters?: Record<string, any>
  date_range?: [string, string]
  sort?: {
    field: string
    order: 'asc' | 'desc'
  }
}

export interface SystemHealth {
  status: string
  timestamp: string
  version: string
  database: boolean
  redis: boolean
  vector_db: boolean
  ollama: boolean
}

export interface SystemMetrics {
  cpu_usage: number
  memory_usage: number
  disk_usage: number
  active_connections: number
  total_requests: number
  error_rate: number
  response_time: number
}

export interface BreadcrumbItem {
  title: string
  path?: string
  disabled?: boolean
}
