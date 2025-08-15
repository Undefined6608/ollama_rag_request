import { request } from './index'
import type { LoginRequest, TokenResponse, User } from '@/types/auth'

export const authApi = {
  // 用户登录
  login: (credentials: LoginRequest): Promise<TokenResponse> => {
    return request.post('/auth/login', credentials)
  },

  // 用户注册
  register: (userData: any): Promise<User> => {
    return request.post('/auth/register', userData)
  },

  // 用户登出
  logout: (): Promise<void> => {
    return request.post('/auth/logout')
  },

  // 刷新token
  refreshToken: (refreshToken: string): Promise<TokenResponse> => {
    return request.post('/auth/refresh', { refresh_token: refreshToken })
  },

  // 获取当前用户信息
  getCurrentUser: (): Promise<User> => {
    return request.get('/auth/me')
  },

  // 修改密码
  changePassword: (passwordData: {
    current_password: string
    new_password: string
    confirm_password: string
  }): Promise<void> => {
    return request.post('/auth/change-password', passwordData)
  },

  // 重置密码
  resetPassword: (email: string): Promise<void> => {
    return request.post('/auth/reset-password', { email })
  }
}
