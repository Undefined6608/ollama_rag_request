<template>
  <div id="app" :class="{ 'dark': isDark }">
    <router-view />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'

const isDark = ref(false)
const router = useRouter()
const userStore = useUserStore()

onMounted(() => {
  // 检查本地存储的主题设置
  const savedTheme = localStorage.getItem('theme')
  if (savedTheme === 'dark') {
    isDark.value = true
    document.documentElement.classList.add('dark')
  }
  
  // 尝试自动登录
  const token = localStorage.getItem('access_token')
  if (token) {
    userStore.setToken(token)
    // 验证token有效性
    userStore.getCurrentUser().catch(() => {
      // token无效，清除并跳转到登录页
      userStore.logout()
      router.push('/login')
    })
  } else {
    // 没有token，跳转到登录页
    router.push('/login')
  }
})

// 主题切换
const toggleTheme = () => {
  isDark.value = !isDark.value
  if (isDark.value) {
    document.documentElement.classList.add('dark')
    localStorage.setItem('theme', 'dark')
  } else {
    document.documentElement.classList.remove('dark')
    localStorage.setItem('theme', 'light')
  }
}

// 暴露给全局使用
defineExpose({
  toggleTheme
})
</script>

<style lang="scss">
#app {
  width: 100%;
  height: 100vh;
  background-color: var(--el-bg-color);
  color: var(--el-text-color-primary);
  transition: all 0.3s ease;
}

// 自定义滚动条
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: var(--el-bg-color-page);
}

::-webkit-scrollbar-thumb {
  background: var(--el-border-color);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--el-border-color-dark);
}

// 代码块样式
.hljs {
  background: var(--el-fill-color-light) !important;
  color: var(--el-text-color-primary) !important;
  border-radius: 4px;
  padding: 12px;
  margin: 8px 0;
  font-family: 'Fira Code', 'Cascadia Code', 'JetBrains Mono', monospace;
  font-size: 14px;
  line-height: 1.5;
}

// 暗色主题下的代码块
.dark .hljs {
  background: var(--el-fill-color-darker) !important;
}

// 表格样式优化
.el-table {
  --el-table-border-color: var(--el-border-color-lighter);
  --el-table-bg-color: var(--el-bg-color);
  --el-table-tr-bg-color: var(--el-bg-color);
  --el-table-row-hover-bg-color: var(--el-fill-color-light);
}

// 卡片样式优化
.el-card {
  --el-card-bg-color: var(--el-bg-color);
  --el-card-border-color: var(--el-border-color-light);
}

// 输入框样式优化
.el-input {
  --el-input-bg-color: var(--el-bg-color);
  --el-input-border-color: var(--el-border-color);
}

// 消息样式优化
.el-message {
  --el-message-bg-color: var(--el-bg-color);
  --el-message-border-color: var(--el-border-color);
}
</style>
