<template>
  <div class="settings-page">
    <h2>系统设置</h2>
    <p>配置系统参数和偏好设置</p>
    
    <el-tabs v-model="activeTab">
      <el-tab-pane label="系统监控" name="monitor">
        <div class="monitor-section">
          <el-row :gutter="16">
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
                
                <div class="status-list">
                  <div class="status-item">
                    <span>数据库</span>
                    <el-tag :type="systemStatus.database ? 'success' : 'danger'">
                      {{ systemStatus.database ? '正常' : '异常' }}
                    </el-tag>
                  </div>
                  <div class="status-item">
                    <span>Redis缓存</span>
                    <el-tag :type="systemStatus.redis ? 'success' : 'danger'">
                      {{ systemStatus.redis ? '正常' : '异常' }}
                    </el-tag>
                  </div>
                  <div class="status-item">
                    <span>向量数据库</span>
                    <el-tag :type="systemStatus.vectorDb ? 'success' : 'danger'">
                      {{ systemStatus.vectorDb ? '正常' : '异常' }}
                    </el-tag>
                  </div>
                  <div class="status-item">
                    <span>Ollama服务</span>
                    <el-tag :type="systemStatus.ollama ? 'success' : 'danger'">
                      {{ systemStatus.ollama ? '正常' : '异常' }}
                    </el-tag>
                  </div>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>资源使用</span>
                </template>
                
                <div class="metrics-list">
                  <div class="metric-item">
                    <div class="metric-info">
                      <span class="label">CPU使用率</span>
                      <span class="value">{{ metrics.cpuUsage }}%</span>
                    </div>
                    <el-progress :percentage="metrics.cpuUsage" :show-text="false" />
                  </div>
                  
                  <div class="metric-item">
                    <div class="metric-info">
                      <span class="label">内存使用率</span>
                      <span class="value">{{ metrics.memoryUsage }}%</span>
                    </div>
                    <el-progress :percentage="metrics.memoryUsage" :show-text="false" />
                  </div>
                  
                  <div class="metric-item">
                    <div class="metric-info">
                      <span class="label">磁盘使用率</span>
                      <span class="value">{{ metrics.diskUsage }}%</span>
                    </div>
                    <el-progress :percentage="metrics.diskUsage" :show-text="false" />
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="模型管理" name="models">
        <div class="models-section">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>可用模型</span>
                <el-button type="primary" size="small" @click="refreshModels">
                  <el-icon><Refresh /></el-icon>
                  刷新
                </el-button>
              </div>
            </template>
            
            <el-table :data="models" v-loading="modelsLoading">
              <el-table-column label="模型名称" prop="name" min-width="200" />
              <el-table-column label="大小" prop="size" width="120" />
              <el-table-column label="修改时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.modifiedAt) }}
                </template>
              </el-table-column>
              <el-table-column label="状态" width="100">
                <template #default="{ row }">
                  <el-tag type="success" size="small">可用</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button size="small" type="text" @click="setDefaultModel(row)">
                    设为默认
                  </el-button>
                  <el-button size="small" type="text" class="delete-btn">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="系统配置" name="config">
        <div class="config-section">
          <el-card>
            <template #header>
              <span>基础配置</span>
            </template>
            
            <el-form :model="configForm" label-width="150px">
              <el-form-item label="默认模型">
                <el-select v-model="configForm.defaultModel" placeholder="选择默认模型">
                  <el-option label="qwen:7b-chat" value="qwen:7b-chat" />
                  <el-option label="chatglm3:6b" value="chatglm3:6b" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="默认嵌入模型">
                <el-select v-model="configForm.defaultEmbedding" placeholder="选择嵌入模型">
                  <el-option label="BAAI/bge-large-zh-v1.5" value="BAAI/bge-large-zh-v1.5" />
                  <el-option label="text2vec-large-chinese" value="text2vec-large-chinese" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="最大Token数">
                <el-input-number
                  v-model="configForm.maxTokens"
                  :min="512"
                  :max="8192"
                  :step="128"
                />
              </el-form-item>
              
              <el-form-item label="默认温度">
                <el-slider
                  v-model="configForm.temperature"
                  :min="0"
                  :max="2"
                  :step="0.1"
                  show-input
                />
              </el-form-item>
              
              <el-form-item label="检索数量">
                <el-input-number
                  v-model="configForm.topK"
                  :min="1"
                  :max="20"
                />
              </el-form-item>
              
              <el-form-item label="相似度阈值">
                <el-slider
                  v-model="configForm.scoreThreshold"
                  :min="0"
                  :max="1"
                  :step="0.1"
                  show-input
                />
              </el-form-item>
              
              <el-form-item>
                <el-button type="primary" @click="saveConfig" :loading="saving">
                  保存配置
                </el-button>
                <el-button @click="resetConfig">重置</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="用户管理" name="users">
        <div class="users-section">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>用户列表</span>
                <el-button type="primary" size="small">
                  <el-icon><Plus /></el-icon>
                  添加用户
                </el-button>
              </div>
            </template>
            
            <el-table :data="users">
              <el-table-column label="用户名" prop="username" />
              <el-table-column label="邮箱" prop="email" />
              <el-table-column label="角色" prop="role" width="100">
                <template #default="{ row }">
                  <el-tag :type="getRoleType(row.role)" size="small">
                    {{ getRoleText(row.role) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.isActive ? 'success' : 'danger'" size="small">
                    {{ row.isActive ? '活跃' : '禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="创建时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.createdAt) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button size="small" type="text">编辑</el-button>
                  <el-button size="small" type="text" class="delete-btn">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const activeTab = ref('monitor')
const modelsLoading = ref(false)
const saving = ref(false)

const systemStatus = ref({
  database: true,
  redis: true,
  vectorDb: true,
  ollama: true
})

const metrics = ref({
  cpuUsage: 45,
  memoryUsage: 68,
  diskUsage: 32
})

const models = ref([
  {
    name: 'qwen:7b-chat',
    size: '4.2GB',
    modifiedAt: '2024-01-15T10:30:00Z'
  },
  {
    name: 'chatglm3:6b',
    size: '3.8GB',
    modifiedAt: '2024-01-14T16:20:00Z'
  }
])

const configForm = reactive({
  defaultModel: 'qwen:7b-chat',
  defaultEmbedding: 'BAAI/bge-large-zh-v1.5',
  maxTokens: 2048,
  temperature: 0.7,
  topK: 5,
  scoreThreshold: 0.7
})

const users = ref([
  {
    id: 1,
    username: 'admin',
    email: 'admin@example.com',
    role: 'admin',
    isActive: true,
    createdAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 2,
    username: 'demo',
    email: 'demo@example.com',
    role: 'user',
    isActive: true,
    createdAt: '2024-01-10T00:00:00Z'
  }
])

const refreshStatus = async () => {
  try {
    // TODO: 调用API刷新状态
    ElMessage.success('状态已刷新')
  } catch (error) {
    ElMessage.error('刷新状态失败')
  }
}

const refreshModels = async () => {
  try {
    modelsLoading.value = true
    // TODO: 调用API刷新模型列表
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('模型列表已刷新')
  } catch (error) {
    ElMessage.error('刷新模型列表失败')
  } finally {
    modelsLoading.value = false
  }
}

const setDefaultModel = (model: any) => {
  configForm.defaultModel = model.name
  ElMessage.success(`已设置 ${model.name} 为默认模型`)
}

const saveConfig = async () => {
  try {
    saving.value = true
    // TODO: 调用API保存配置
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('配置保存成功')
  } catch (error) {
    ElMessage.error('保存配置失败')
  } finally {
    saving.value = false
  }
}

const resetConfig = () => {
  Object.assign(configForm, {
    defaultModel: 'qwen:7b-chat',
    defaultEmbedding: 'BAAI/bge-large-zh-v1.5',
    maxTokens: 2048,
    temperature: 0.7,
    topK: 5,
    scoreThreshold: 0.7
  })
}

const getRoleType = (role: string) => {
  return role === 'admin' ? 'danger' : 'primary'
}

const getRoleText = (role: string) => {
  return role === 'admin' ? '管理员' : '用户'
}

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

onMounted(() => {
  // 加载初始数据
})
</script>

<style lang="scss" scoped>
.settings-page {
  h2 {
    margin: 0 0 8px;
    color: var(--el-text-color-primary);
  }
  
  p {
    margin: 0 0 24px;
    color: var(--el-text-color-regular);
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  span {
    font-weight: 600;
  }
}

.status-list {
  .status-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid var(--el-border-color-lighter);
    
    &:last-child {
      border-bottom: none;
    }
  }
}

.metrics-list {
  .metric-item {
    margin-bottom: 20px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    .metric-info {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      
      .label {
        color: var(--el-text-color-regular);
      }
      
      .value {
        font-weight: 600;
        color: var(--el-text-color-primary);
      }
    }
  }
}

.delete-btn {
  color: var(--el-color-danger);
}
</style>
