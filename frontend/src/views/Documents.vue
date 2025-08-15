<template>
  <div class="documents-page">
    <div class="page-header">
      <div>
        <h2>文档管理</h2>
        <p>上传和管理您的文档</p>
      </div>
      <el-button type="primary" @click="showUploadDialog = true">
        <el-icon><Upload /></el-icon>
        上传文档
      </el-button>
    </div>
    
    <!-- 过滤器 -->
    <el-card class="filter-card">
      <el-form :model="filters" inline>
        <el-form-item label="知识库">
          <el-select v-model="filters.knowledgeBase" placeholder="选择知识库">
            <el-option label="全部" :value="null" />
            <el-option label="技术文档库" :value="1" />
            <el-option label="产品手册库" :value="2" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="选择状态">
            <el-option label="全部" :value="null" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="文件类型">
          <el-select v-model="filters.fileType" placeholder="选择文件类型">
            <el-option label="全部" :value="null" />
            <el-option label="PDF" value="pdf" />
            <el-option label="Word" value="docx" />
            <el-option label="文本" value="txt" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="searchDocuments">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 文档列表 -->
    <el-card>
      <el-table :data="documents" v-loading="loading">
        <el-table-column label="文档名称" prop="filename" min-width="200">
          <template #default="{ row }">
            <div class="document-info">
              <el-icon class="file-icon">
                <Document v-if="row.fileType === 'pdf'" />
                <EditPen v-else-if="row.fileType === 'docx'" />
                <Memo v-else />
              </el-icon>
              <div>
                <div class="filename">{{ row.originalFilename }}</div>
                <div class="file-size">{{ formatFileSize(row.fileSize) }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column label="知识库" prop="knowledgeBaseName" width="150" />
        
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag
              :type="getStatusType(row.status)"
              size="small"
            >
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="块数量" prop="chunkCount" width="100" />
        
        <el-table-column label="上传时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="text" @click="viewDocument(row)">
              查看
            </el-button>
            <el-button size="small" type="text" @click="downloadDocument(row)">
              下载
            </el-button>
            <el-button 
              size="small" 
              type="text" 
              v-if="row.status === 'failed'"
              @click="reprocessDocument(row)"
            >
              重试
            </el-button>
            <el-button 
              size="small" 
              type="text" 
              class="delete-btn"
              @click="deleteDocument(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 上传对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      title="上传文档"
      width="600px"
    >
      <el-form :model="uploadForm" label-width="120px">
        <el-form-item label="目标知识库" required>
          <el-select v-model="uploadForm.knowledgeBaseId" placeholder="选择知识库">
            <el-option label="技术文档库" :value="1" />
            <el-option label="产品手册库" :value="2" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="文档标题">
          <el-input v-model="uploadForm.title" placeholder="可选，默认使用文件名" />
        </el-form-item>
        
        <el-form-item label="作者">
          <el-input v-model="uploadForm.author" placeholder="文档作者" />
        </el-form-item>
        
        <el-form-item label="摘要">
          <el-input
            v-model="uploadForm.summary"
            type="textarea"
            :rows="3"
            placeholder="文档内容摘要"
          />
        </el-form-item>
        
        <el-form-item label="文件选择" required>
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :show-file-list="true"
            :limit="5"
            accept=".pdf,.docx,.txt,.md,.html,.csv,.json"
            multiple
          >
            <el-button type="primary">选择文件</el-button>
            <template #tip>
              <div class="upload-tip">
                支持格式：PDF、Word、TXT、Markdown、HTML、CSV、JSON<br>
                单个文件最大100MB，最多同时上传5个文件
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="uploadDocuments" :loading="uploading">
          上传
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const loading = ref(false)
const uploading = ref(false)
const showUploadDialog = ref(false)

const filters = reactive({
  knowledgeBase: null,
  status: null,
  fileType: null
})

const uploadForm = reactive({
  knowledgeBaseId: null,
  title: '',
  author: '',
  summary: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const documents = ref([
  {
    id: 1,
    filename: 'api-guide.pdf',
    originalFilename: 'API开发指南.pdf',
    fileSize: 2048576,
    fileType: 'pdf',
    knowledgeBaseName: '技术文档库',
    status: 'completed',
    chunkCount: 24,
    createdAt: '2024-01-15T10:30:00Z'
  },
  {
    id: 2,
    filename: 'user-manual.docx',
    originalFilename: '用户使用手册.docx',
    fileSize: 1536000,
    fileType: 'docx',
    knowledgeBaseName: '产品手册库',
    status: 'processing',
    chunkCount: 0,
    createdAt: '2024-01-15T09:15:00Z'
  }
])

const searchDocuments = () => {
  // TODO: 实现搜索逻辑
  ElMessage.info('搜索功能开发中')
}

const resetFilters = () => {
  Object.assign(filters, {
    knowledgeBase: null,
    status: null,
    fileType: null
  })
}

const uploadDocuments = async () => {
  try {
    uploading.value = true
    
    // TODO: 实现上传逻辑
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    ElMessage.success('文档上传成功')
    showUploadDialog.value = false
    
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const viewDocument = (doc: any) => {
  ElMessage.info('查看文档功能开发中')
}

const downloadDocument = (doc: any) => {
  ElMessage.info('下载文档功能开发中')
}

const reprocessDocument = async (doc: any) => {
  try {
    await ElMessageBox.confirm('确定要重新处理此文档吗？', '确认')
    ElMessage.success('已提交重新处理请求')
  } catch {
    // 用户取消
  }
}

const deleteDocument = async (doc: any) => {
  try {
    await ElMessageBox.confirm('确定要删除此文档吗？此操作不可恢复。', '确认删除', {
      type: 'warning'
    })
    
    ElMessage.success('文档删除成功')
  } catch {
    // 用户取消
  }
}

const handleSizeChange = (size: number) => {
  pagination.pageSize = size
  // TODO: 重新加载数据
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  // TODO: 重新加载数据
}

const getStatusType = (status: string) => {
  switch (status) {
    case 'completed': return 'success'
    case 'processing': return 'warning'
    case 'failed': return 'danger'
    default: return 'info'
  }
}

const getStatusText = (status: string) => {
  switch (status) {
    case 'completed': return '已完成'
    case 'processing': return '处理中'
    case 'failed': return '失败'
    default: return '未知'
  }
}

const formatFileSize = (bytes: number) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

onMounted(() => {
  // 加载文档列表
})
</script>

<style lang="scss" scoped>
.documents-page {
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
  
  .filter-card {
    margin-bottom: 16px;
  }
  
  .document-info {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .file-icon {
      font-size: 20px;
      color: var(--el-color-primary);
    }
    
    .filename {
      font-weight: 500;
      color: var(--el-text-color-primary);
    }
    
    .file-size {
      font-size: 12px;
      color: var(--el-text-color-placeholder);
    }
  }
  
  .pagination {
    display: flex;
    justify-content: center;
    margin-top: 20px;
  }
  
  .delete-btn {
    color: var(--el-color-danger);
  }
}

.upload-tip {
  color: var(--el-text-color-placeholder);
  font-size: 12px;
  line-height: 1.5;
}
</style>
