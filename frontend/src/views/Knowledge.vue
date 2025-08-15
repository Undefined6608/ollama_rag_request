<template>
  <div class="knowledge-page">
    <div class="page-header">
      <div>
        <h2>知识库管理</h2>
        <p>创建和管理您的知识库</p>
      </div>
      <el-button type="primary" @click="showCreateDialog = true">
        <el-icon><Plus /></el-icon>
        新建知识库
      </el-button>
    </div>
    
    <div class="knowledge-list">
      <el-row :gutter="16">
        <el-col :span="8" v-for="kb in knowledgeBases" :key="kb.id">
          <el-card class="knowledge-card" :body-style="{ padding: '20px' }">
            <div class="card-header">
              <h3>{{ kb.name }}</h3>
              <el-dropdown>
                <el-icon class="more-btn"><MoreFilled /></el-icon>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item>编辑</el-dropdown-item>
                    <el-dropdown-item>设置</el-dropdown-item>
                    <el-dropdown-item divided>删除</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
            
            <p class="description">{{ kb.description }}</p>
            
            <div class="stats">
              <div class="stat-item">
                <span class="label">文档数量</span>
                <span class="value">{{ kb.documentCount }}</span>
              </div>
              <div class="stat-item">
                <span class="label">更新时间</span>
                <span class="value">{{ formatDate(kb.updatedAt) }}</span>
              </div>
            </div>
            
            <div class="actions">
              <el-button size="small" @click="viewDocuments(kb.id)">
                查看文档
              </el-button>
              <el-button size="small" type="primary" @click="startChat(kb.id)">
                开始问答
              </el-button>
            </div>
          </el-card>
        </el-col>
        
        <!-- 空状态 -->
        <el-col :span="24" v-if="knowledgeBases.length === 0">
          <el-empty description="暂无知识库">
            <el-button type="primary" @click="showCreateDialog = true">
              创建第一个知识库
            </el-button>
          </el-empty>
        </el-col>
      </el-row>
    </div>
    
    <!-- 创建知识库对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建知识库"
      width="600px"
    >
      <el-form :model="createForm" :rules="createRules" ref="createFormRef" label-width="120px">
        <el-form-item label="知识库名称" prop="name">
          <el-input v-model="createForm.name" placeholder="请输入知识库名称" />
        </el-form-item>
        
        <el-form-item label="描述信息" prop="description">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入知识库描述"
          />
        </el-form-item>
        
        <el-form-item label="嵌入模型" prop="embeddingModel">
          <el-select v-model="createForm.embeddingModel" placeholder="选择嵌入模型">
            <el-option
              label="BAAI/bge-large-zh-v1.5 (推荐)"
              value="BAAI/bge-large-zh-v1.5"
            />
            <el-option
              label="text2vec-large-chinese"
              value="text2vec-large-chinese"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="分块大小" prop="chunkSize">
          <el-input-number
            v-model="createForm.chunkSize"
            :min="100"
            :max="2048"
            :step="50"
          />
          <span class="form-tip">文档分割的块大小，推荐512字符</span>
        </el-form-item>
        
        <el-form-item label="重叠大小" prop="chunkOverlap">
          <el-input-number
            v-model="createForm.chunkOverlap"
            :min="0"
            :max="200"
            :step="10"
          />
          <span class="form-tip">相邻块的重叠字符数，推荐50字符</span>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createKnowledgeBase" :loading="creating">
          创建
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()

const showCreateDialog = ref(false)
const creating = ref(false)
const createFormRef = ref<FormInstance>()

const createForm = reactive({
  name: '',
  description: '',
  embeddingModel: 'BAAI/bge-large-zh-v1.5',
  chunkSize: 512,
  chunkOverlap: 50
})

const createRules = {
  name: [
    { required: true, message: '请输入知识库名称', trigger: 'blur' }
  ],
  embeddingModel: [
    { required: true, message: '请选择嵌入模型', trigger: 'change' }
  ]
}

const knowledgeBases = ref([
  {
    id: 1,
    name: '技术文档库',
    description: '包含技术规范、API文档、开发指南等技术相关文档',
    documentCount: 24,
    updatedAt: '2024-01-15T10:30:00Z'
  },
  {
    id: 2,
    name: '产品手册库',
    description: '产品使用手册、功能说明、常见问题解答',
    documentCount: 12,
    updatedAt: '2024-01-14T16:20:00Z'
  },
  {
    id: 3,
    name: '政策制度库',
    description: '公司政策、制度文件、流程规范等',
    documentCount: 8,
    updatedAt: '2024-01-13T09:15:00Z'
  }
])

const createKnowledgeBase = async () => {
  if (!createFormRef.value) return
  
  try {
    const valid = await createFormRef.value.validate()
    if (!valid) return
    
    creating.value = true
    
    // TODO: 调用创建知识库API
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    ElMessage.success('知识库创建成功')
    showCreateDialog.value = false
    
    // 重置表单
    Object.assign(createForm, {
      name: '',
      description: '',
      embeddingModel: 'BAAI/bge-large-zh-v1.5',
      chunkSize: 512,
      chunkOverlap: 50
    })
    
  } catch (error) {
    console.error('创建知识库失败:', error)
    ElMessage.error('创建知识库失败')
  } finally {
    creating.value = false
  }
}

const viewDocuments = (kbId: number) => {
  router.push(`/documents?kb=${kbId}`)
}

const startChat = (kbId: number) => {
  router.push(`/chat?kb=${kbId}`)
}

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

onMounted(() => {
  // 加载知识库列表
})
</script>

<style lang="scss" scoped>
.knowledge-page {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    
    h2 {
      margin: 0 0 8px;
      color: var(--el-text-color-primary);
    }
    
    p {
      margin: 0;
      color: var(--el-text-color-regular);
    }
  }
  
  .knowledge-list {
    .knowledge-card {
      margin-bottom: 16px;
      transition: all 0.3s ease;
      
      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
      }
      
      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        
        h3 {
          margin: 0;
          font-size: 18px;
          color: var(--el-text-color-primary);
        }
        
        .more-btn {
          cursor: pointer;
          color: var(--el-text-color-regular);
          
          &:hover {
            color: var(--el-color-primary);
          }
        }
      }
      
      .description {
        color: var(--el-text-color-regular);
        font-size: 14px;
        margin: 0 0 16px;
        line-height: 1.5;
      }
      
      .stats {
        margin-bottom: 16px;
        
        .stat-item {
          display: flex;
          justify-content: space-between;
          margin-bottom: 8px;
          
          .label {
            color: var(--el-text-color-regular);
            font-size: 14px;
          }
          
          .value {
            color: var(--el-text-color-primary);
            font-size: 14px;
            font-weight: 500;
          }
        }
      }
      
      .actions {
        display: flex;
        gap: 8px;
      }
    }
  }
}

.form-tip {
  color: var(--el-text-color-placeholder);
  font-size: 12px;
  margin-left: 8px;
}
</style>
