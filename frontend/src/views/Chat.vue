<template>
  <div class="chat-page">
    <h2>智能问答</h2>
    <p>基于知识库的智能问答服务</p>
    
    <el-card class="chat-container" v-loading="loading">
      <div class="chat-settings">
        <el-form :model="chatConfig" inline>
          <el-form-item label="知识库">
            <el-select v-model="chatConfig.knowledgeBaseId" placeholder="选择知识库">
              <el-option label="技术文档库" :value="1" />
              <el-option label="产品手册库" :value="2" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="模型">
            <el-select v-model="chatConfig.model" placeholder="选择模型">
              <el-option label="Qwen-7B-Chat" value="qwen:7b-chat" />
              <el-option label="ChatGLM3-6B" value="chatglm3:6b" />
            </el-select>
          </el-form-item>
        </el-form>
      </div>
      
      <div class="chat-messages" ref="messagesContainer">
        <div
          v-for="message in messages"
          :key="message.id"
          :class="['message', message.role]"
        >
          <div class="message-content">
            <div class="message-text">{{ message.content }}</div>
            <div class="message-time">
              {{ formatTime(message.created_at) }}
            </div>
          </div>
        </div>
        
        <div v-if="generating" class="message assistant">
          <div class="message-content">
            <div class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="chat-input">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="请输入您的问题..."
          @keydown.ctrl.enter="sendMessage"
        />
        <el-button
          type="primary"
          :disabled="!inputMessage.trim() || generating"
          @click="sendMessage"
        >
          <el-icon><Send /></el-icon>
          发送
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

interface Message {
  id: number
  content: string
  role: 'user' | 'assistant'
  created_at: string
}

const loading = ref(false)
const generating = ref(false)
const inputMessage = ref('')
const messagesContainer = ref<HTMLElement>()

const chatConfig = reactive({
  knowledgeBaseId: 1,
  model: 'qwen:7b-chat'
})

const messages = ref<Message[]>([
  {
    id: 1,
    content: '您好！我是您的智能助手，有什么可以帮助您的吗？',
    role: 'assistant',
    created_at: new Date().toISOString()
  }
])

const sendMessage = async () => {
  if (!inputMessage.value.trim()) return
  
  const userMessage: Message = {
    id: Date.now(),
    content: inputMessage.value,
    role: 'user',
    created_at: new Date().toISOString()
  }
  
  messages.value.push(userMessage)
  inputMessage.value = ''
  
  try {
    generating.value = true
    
    // 模拟API调用
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    const assistantMessage: Message = {
      id: Date.now() + 1,
      content: '这是一个模拟的回答。实际使用时会调用后端API获取基于知识库的智能回答。',
      role: 'assistant',
      created_at: new Date().toISOString()
    }
    
    messages.value.push(assistantMessage)
    
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败，请稍后重试')
  } finally {
    generating.value = false
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const formatTime = (time: string) => {
  return dayjs(time).format('HH:mm')
}
</script>

<style lang="scss" scoped>
.chat-page {
  h2 {
    margin: 0 0 8px;
    color: var(--el-text-color-primary);
  }
  
  p {
    margin: 0 0 24px;
    color: var(--el-text-color-regular);
  }
}

.chat-container {
  height: calc(100vh - 200px);
  display: flex;
  flex-direction: column;
  
  .chat-settings {
    padding-bottom: 16px;
    border-bottom: 1px solid var(--el-border-color-lighter);
    margin-bottom: 16px;
  }
  
  .chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 0 8px;
    margin-bottom: 16px;
    
    .message {
      margin-bottom: 16px;
      
      &.user {
        display: flex;
        justify-content: flex-end;
        
        .message-content {
          background: var(--el-color-primary);
          color: white;
          max-width: 70%;
        }
      }
      
      &.assistant {
        display: flex;
        justify-content: flex-start;
        
        .message-content {
          background: var(--el-fill-color-light);
          color: var(--el-text-color-primary);
          max-width: 70%;
        }
      }
      
      .message-content {
        padding: 12px 16px;
        border-radius: 12px;
        
        .message-text {
          line-height: 1.5;
          word-break: break-word;
        }
        
        .message-time {
          font-size: 12px;
          margin-top: 8px;
          opacity: 0.7;
        }
      }
    }
  }
  
  .chat-input {
    display: flex;
    gap: 12px;
    align-items: flex-end;
    
    .el-textarea {
      flex: 1;
    }
  }
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
  
  span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--el-color-primary);
    animation: typing 1.4s infinite ease-in-out;
    
    &:nth-child(1) {
      animation-delay: -0.32s;
    }
    
    &:nth-child(2) {
      animation-delay: -0.16s;
    }
  }
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>
