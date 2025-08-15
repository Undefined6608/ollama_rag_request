# 企业级本地RAG智能问答系统

基于Ollama大语言模型和向量数据库的企业级知识问答系统，提供完全本地化、安全可控的智能问答服务。

## 功能特性

- 📚 **智能知识库管理**: 支持多种文档格式，自动向量化处理
- 🔍 **精准语义检索**: 基于向量相似度的智能检索
- 💬 **本地大模型问答**: 集成Ollama，支持多种开源大模型
- 🔒 **完全本地部署**: 数据不出本地，保障企业信息安全
- 🎛️ **可视化控制台**: 提供完整的管理界面和监控功能
- 📊 **思考过程展示**: 可视化检索和推理过程
- 🚀 **高性能架构**: 微服务架构，支持水平扩展

## 技术架构

- **后端**: FastAPI + PostgreSQL + Redis + Celery
- **向量数据库**: Milvus/Qdrant
- **大语言模型**: Ollama (支持Llama2、ChatGLM、Qwen等)
- **前端**: Vue.js 3 + TypeScript + Element Plus
- **部署**: Docker + Docker Compose

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- Docker & Docker Compose
- PostgreSQL 14+
- Redis 6+
- 8GB+ RAM (推荐16GB+)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd ollama_rag_request
```

2. **安装依赖**
```bash
# 后端依赖
poetry install

# 前端依赖
cd frontend
npm install
```

3. **配置环境**
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库和服务参数
```

4. **启动服务**
```bash
# 使用Docker Compose一键启动
docker-compose up -d

# 或者手动启动各服务
poetry run uvicorn backend.main:app --reload
```

5. **访问应用**
- 前端界面: http://localhost:3000
- API文档: http://localhost:8000/docs
- 管理后台: http://localhost:8000/admin

## 项目结构

```
ollama_rag_request/
├── backend/                 # 后端服务
│   ├── app/                # 应用核心
│   ├── core/               # 核心配置
│   ├── models/             # 数据模型
│   ├── api/                # API路由
│   ├── services/           # 业务服务
│   └── utils/              # 工具函数
├── frontend/               # 前端应用
│   ├── src/                # 源代码
│   ├── components/         # 组件
│   └── views/              # 页面
├── docker/                 # Docker配置
├── docs/                   # 文档
├── scripts/                # 脚本
└── tests/                  # 测试
```

## API文档

详细的API文档可以通过访问 `/docs` 端点查看，包含所有接口的参数说明和示例。

主要接口：
- `/api/v1/documents` - 文档管理
- `/api/v1/chat/completions` - 问答对话
- `/api/v1/search` - 向量检索
- `/api/v1/knowledge-bases` - 知识库管理

## 配置说明

系统支持通过环境变量进行配置，主要配置项：

- `DATABASE_URL`: 数据库连接地址
- `REDIS_URL`: Redis连接地址
- `OLLAMA_BASE_URL`: Ollama服务地址
- `VECTOR_DB_TYPE`: 向量数据库类型 (milvus/qdrant)
- `EMBEDDING_MODEL`: 嵌入模型名称

## 部署指南

### Docker部署

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### Kubernetes部署

```bash
# 应用配置
kubectl apply -f k8s/

# 查看状态
kubectl get pods -n rag-system
```

## 开发指南

### 后端开发

```bash
# 安装开发依赖
poetry install --with dev

# 运行测试
poetry run pytest

# 代码格式化
poetry run black backend/
poetry run isort backend/

# 类型检查
poetry run mypy backend/
```

### 前端开发

```bash
# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 运行测试
npm run test
```

## 监控和日志

- 系统监控: `/api/v1/system/metrics`
- 健康检查: `/api/v1/health`
- 日志查看: `docker-compose logs`

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交代码
4. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

## 支持

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件至: support@example.com
- 加入讨论群: [群号]

## 更新日志

### v1.0.0 (2024-01-xx)
- 初始版本发布
- 基础功能实现
- Docker部署支持

