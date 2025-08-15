<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h1>系统概览</h1>
      <p>欢迎使用企业级RAG智能问答系统</p>
    </div>
    
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon knowledge">
              <el-icon><Collection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ stats.knowledgeBases }}</div>
              <div class="stat-label">知识库</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon documents">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ stats.documents }}</div>
              <div class="stat-label">文档数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon conversations">
              <el-icon><ChatDotRound /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ stats.conversations }}</div>
              <div class="stat-label">对话数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon users">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ stats.users }}</div>
              <div class="stat-label">用户数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="16" class="content-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>快速开始</span>
            </div>
          </template>
          
          <div class="quick-actions">
            <el-button 
              type="primary" 
              size="large" 
              class="action-btn"
              @click="$router.push('/knowledge')"
            >
              <el-icon><Plus /></el-icon>
              创建知识库
            </el-button>
            
            <el-button 
              type="success" 
              size="large" 
              class="action-btn"
              @click="$router.push('/documents')"
            >
              <el-icon><Upload /></el-icon>
              上传文档
            </el-button>
            
            <el-button 
              type="info" 
              size="large" 
              class="action-btn"
              @click="$router.push('/chat')"
            >
              <el-icon><ChatDotRound /></el-icon>
              开始问答
            </el-button>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统状态</span>
              <el-button type="text" @click="refreshStatus">
                <el-icon><Refresh /></el-icon>
              </el-button>
            </div>
          </template>
          
          <div class="system-status">
            <div class="status-item">
              <span class="status-label">数据库</span>
              <el-tag :type="systemStatus.database ? 'success' : 'danger'">
                {{ systemStatus.database ? '正常' : '异常' }}
              </el-tag>
            </div>
            
            <div class="status-item">
              <span class="status-label">向量数据库</span>
              <el-tag :type="systemStatus.vectorDb ? 'success' : 'danger'">
                {{ systemStatus.vectorDb ? '正常' : '异常' }}
              </el-tag>
            </div>
            
            <div class="status-item">
              <span class="status-label">Ollama服务</span>
              <el-tag :type="systemStatus.ollama ? 'success' : 'danger'">
                {{ systemStatus.ollama ? '正常' : '异常' }}
              </el-tag>
            </div>
            
            <div class="status-item">
              <span class="status-label">Redis缓存</span>
              <el-tag :type="systemStatus.redis ? 'success' : 'danger'">
                {{ systemStatus.redis ? '正常' : '异常' }}
              </el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="16" class="content-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>使用说明</span>
            </div>
          </template>
          
          <div class="usage-guide">
            <el-steps :active="0" finish-status="success">
              <el-step title="创建知识库" description="设置知识库名称和参数"></el-step>
              <el-step title="上传文档" description="上传PDF、Word等格式文档"></el-step>
              <el-step title="文档处理" description="系统自动解析和向量化"></el-step>
              <el-step title="开始问答" description="基于知识库进行智能问答"></el-step>
            </el-steps>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

const stats = ref({
  knowledgeBases: 0,
  documents: 0,
  conversations: 0,
  users: 0
})

const systemStatus = ref({
  database: true,
  vectorDb: true,
  ollama: true,
  redis: true
})

const loadStats = async () => {
  try {
    // TODO: 调用API获取统计数据
    stats.value = {
      knowledgeBases: 3,
      documents: 28,
      conversations: 156,
      users: 12
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

const loadSystemStatus = async () => {
  try {
    // TODO: 调用API获取系统状态
    systemStatus.value = {
      database: true,
      vectorDb: true,
      ollama: true,
      redis: true
    }
  } catch (error) {
    console.error('加载系统状态失败:', error)
  }
}

const refreshStatus = async () => {
  await loadSystemStatus()
  ElMessage.success('状态已刷新')
}

onMounted(() => {
  loadStats()
  loadSystemStatus()
})
</script>

<style lang="scss" scoped>
.dashboard {
  .dashboard-header {
    margin-bottom: 24px;
    
    h1 {
      font-size: 32px;
      font-weight: 600;
      color: var(--el-text-color-primary);
      margin: 0 0 8px;
    }
    
    p {
      font-size: 16px;
      color: var(--el-text-color-regular);
      margin: 0;
    }
  }
  
  .stats-row {
    margin-bottom: 24px;
  }
  
  .content-row {
    margin-bottom: 24px;
  }
  
  .stat-card {
    .stat-content {
      display: flex;
      align-items: center;
      
      .stat-icon {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 16px;
        
        .el-icon {
          font-size: 24px;
          color: white;
        }
        
        &.knowledge {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        &.documents {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        
        &.conversations {
          background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }
        
        &.users {
          background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        }
      }
      
      .stat-info {
        flex: 1;
        
        .stat-number {
          font-size: 24px;
          font-weight: 600;
          color: var(--el-text-color-primary);
          line-height: 1;
        }
        
        .stat-label {
          font-size: 14px;
          color: var(--el-text-color-regular);
          margin-top: 4px;
        }
      }
    }
  }
  
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    
    span {
      font-size: 16px;
      font-weight: 600;
    }
  }
  
  .quick-actions {
    display: flex;
    flex-direction: column;
    gap: 16px;
    
    .action-btn {
      justify-content: flex-start;
      height: 48px;
      
      .el-icon {
        margin-right: 8px;
      }
    }
  }
  
  .system-status {
    .status-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 0;
      border-bottom: 1px solid var(--el-border-color-lighter);
      
      &:last-child {
        border-bottom: none;
      }
      
      .status-label {
        font-size: 14px;
        color: var(--el-text-color-primary);
      }
    }
  }
  
  .usage-guide {
    padding: 16px 0;
  }
}
</style>
