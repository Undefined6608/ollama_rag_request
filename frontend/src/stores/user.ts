import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import type { User, LoginRequest, TokenResponse } from '@/types/auth'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref<string>('')
  const refreshToken = ref<string>('')
  const user = ref<User | null>(null)
  const loading = ref(false)

  // 计算属性
  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isSuperuser = computed(() => user.value?.is_superuser === true)

  // Actions
  const setToken = (accessToken: string, refresh?: string) => {
    token.value = accessToken
    if (refresh) {
      refreshToken.value = refresh
    }
    localStorage.setItem('access_token', accessToken)
    if (refresh) {
      localStorage.setItem('refresh_token', refresh)
    }
  }

  const setUser = (userData: User) => {
    user.value = userData
  }

  const clearAuth = () => {
    token.value = ''
    refreshToken.value = ''
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  const login = async (credentials: LoginRequest): Promise<void> => {
    try {
      loading.value = true
      const response: TokenResponse = await authApi.login(credentials)
      
      setToken(response.access_token, response.refresh_token)
      setUser(response.user)
      
      return Promise.resolve()
    } catch (error) {
      clearAuth()
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  const logout = async (): Promise<void> => {
    try {
      if (token.value) {
        await authApi.logout()
      }
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      clearAuth()
    }
  }

  const getCurrentUser = async (): Promise<void> => {
    try {
      const userData = await authApi.getCurrentUser()
      setUser(userData)
    } catch (error) {
      clearAuth()
      return Promise.reject(error)
    }
  }

  const refreshAccessToken = async (): Promise<boolean> => {
    try {
      if (!refreshToken.value) {
        return false
      }
      
      const response = await authApi.refreshToken(refreshToken.value)
      setToken(response.access_token, response.refresh_token)
      setUser(response.user)
      
      return true
    } catch (error) {
      clearAuth()
      return false
    }
  }

  const updateProfile = async (profileData: Partial<User>): Promise<void> => {
    try {
      loading.value = true
      // TODO: 实现更新用户资料的API
      // const updatedUser = await userApi.updateProfile(profileData)
      // setUser(updatedUser)
    } catch (error) {
      return Promise.reject(error)
    } finally {
      loading.value = false
    }
  }

  // 初始化时从localStorage恢复token
  const initAuth = () => {
    const savedToken = localStorage.getItem('access_token')
    const savedRefreshToken = localStorage.getItem('refresh_token')
    
    if (savedToken) {
      token.value = savedToken
    }
    if (savedRefreshToken) {
      refreshToken.value = savedRefreshToken
    }
  }

  // 立即执行初始化
  initAuth()

  return {
    // 状态
    token,
    refreshToken,
    user,
    loading,
    
    // 计算属性
    isLoggedIn,
    isAdmin,
    isSuperuser,
    
    // Actions
    setToken,
    setUser,
    clearAuth,
    login,
    logout,
    getCurrentUser,
    refreshAccessToken,
    updateProfile,
    initAuth
  }
})
