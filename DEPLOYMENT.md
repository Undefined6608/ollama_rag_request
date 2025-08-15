# 企业级RAG智能问答系统部署指南

## 概述

本文档详细介绍了企业级RAG智能问答系统的部署流程，包括环境准备、安装配置、启动运行和维护管理等步骤。

## 系统架构

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   前端应用      │  │   后端API       │  │   Ollama服务    │
│   Vue.js 3      │  │   FastAPI       │  │   大语言模型    │
│   Port: 3000    │  │   Port: 8000    │  │   Port: 11434   │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                     │                     │
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│   PostgreSQL    │     Redis       │    Qdrant       │     Nginx       │
│   数据库        │     缓存        │   向量数据库     │   反向代理      │
│   Port: 5432    │   Port: 6379    │   Port: 6333    │   Port: 80      │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

## 环境要求

### 硬件要求
- **CPU**: 8核以上（推荐16核）
- **内存**: 16GB以上（推荐32GB）
- **存储**: 100GB以上SSD空间
- **网络**: 千兆网络

### 软件要求
- **操作系统**: Ubuntu 20.04+ / CentOS 8+ / macOS 11+
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Ollama**: 最新版本

## 快速开始

### 1. 环境准备

#### 安装Docker
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# CentOS/RHEL
sudo yum install -y docker docker-compose
sudo systemctl start docker
sudo systemctl enable docker
```

#### 安装Ollama
```bash
# 安装Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 启动Ollama服务
ollama serve

# 下载推荐模型
ollama pull qwen:7b-chat
ollama pull bge-large-zh-v1.5
```

### 2. 项目部署

#### 克隆项目
```bash
git clone <repository-url>
cd ollama_rag_request
```

#### 配置环境
```bash
# 复制环境配置文件
cp env.example .env

# 编辑配置文件
vim .env
```

#### 一键启动
```bash
# 使用启动脚本
./scripts/start.sh

# 或手动启动
docker-compose up -d
```

### 3. 访问系统

- **前端应用**: http://localhost:3000
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **Qdrant管理**: http://localhost:6333/dashboard

## 详细配置

### 环境变量配置

编辑 `.env` 文件设置以下关键配置：

```bash
# 数据库配置
DATABASE_URL=postgresql://rag_user:rag_password@localhost:5432/rag_db
POSTGRES_USER=rag_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=rag_db

# Redis配置
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=your_redis_password

# Ollama配置
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen:7b-chat

# 向量数据库配置
VECTOR_DB_TYPE=qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_API_KEY=your_qdrant_key

# 嵌入模型配置
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5
EMBEDDING_DEVICE=cpu
EMBEDDING_BATCH_SIZE=32

# 安全配置
SECRET_KEY=your-very-secure-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 文件上传配置
UPLOAD_DIR=./data/uploads
MAX_FILE_SIZE=100MB
ALLOWED_EXTENSIONS=pdf,docx,txt,md,html,csv,json

# 生成配置
GENERATION_MAX_TOKENS=2048
GENERATION_TEMPERATURE=0.7
GENERATION_TOP_P=0.9

# 系统配置
DEBUG=false
LOG_LEVEL=INFO
WORKERS=4
```

### 生产环境配置

#### 1. 使用Nginx反向代理
```bash
# 启动包含Nginx的完整服务
docker-compose --profile production up -d
```

#### 2. SSL证书配置
```bash
# 申请Let's Encrypt证书
sudo certbot --nginx -d your-domain.com

# 或使用自签名证书（仅测试）
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout ssl/private.key -out ssl/certificate.crt
```

#### 3. 数据库优化
```postgresql
-- PostgreSQL性能优化
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
ALTER SYSTEM SET max_connections = 200;
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
ALTER SYSTEM SET work_mem = '64MB';
```

## 服务管理

### 启动服务
```bash
# 标准启动
docker-compose up -d

# 重新构建启动
docker-compose up -d --build

# 指定配置文件
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 停止服务
```bash
# 停止服务
./scripts/stop.sh

# 停止并清理
./scripts/stop.sh clean

# 完全清理（删除数据）
./scripts/stop.sh full-clean
```

### 服务状态检查
```bash
# 查看服务状态
docker-compose ps

# 查看服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend

# 健康检查
curl http://localhost:8000/health
```

### 数据库管理
```bash
# 连接数据库
docker-compose exec postgres psql -U rag_user -d rag_db

# 备份数据库
docker-compose exec postgres pg_dump -U rag_user rag_db > backup.sql

# 恢复数据库
docker-compose exec -T postgres psql -U rag_user -d rag_db < backup.sql

# 数据库迁移
docker-compose exec backend python -m alembic upgrade head
```

### 向量数据库管理
```bash
# 查看Qdrant状态
curl http://localhost:6333/cluster

# 查看集合列表
curl http://localhost:6333/collections

# 备份向量数据
curl -X POST http://localhost:6333/collections/{collection_name}/snapshots
```

## 监控和维护

### 系统监控
```bash
# 启动监控服务
docker-compose --profile monitoring up -d

# 访问Flower监控
# http://localhost:5555

# 查看系统指标
curl http://localhost:8000/api/v1/system/metrics
```

### 日志管理
```bash
# 实时查看日志
docker-compose logs -f --tail=100

# 日志轮转配置
echo '{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}' | sudo tee /etc/docker/daemon.json
```

### 性能优化
```bash
# 清理Docker资源
docker system prune -f

# 优化向量检索
# 调整chunk_size和top_k参数

# 优化模型推理
# 使用GPU加速或模型量化
```

## 故障排除

### 常见问题

#### 1. Ollama连接失败
```bash
# 检查Ollama服务状态
curl http://localhost:11434/api/tags

# 重启Ollama服务
sudo systemctl restart ollama

# 检查模型是否下载
ollama list
```

#### 2. 数据库连接问题
```bash
# 检查数据库状态
docker-compose exec postgres pg_isready

# 重置数据库密码
docker-compose exec postgres psql -U postgres -c "ALTER USER rag_user PASSWORD 'new_password';"
```

#### 3. 向量检索失败
```bash
# 检查Qdrant状态
curl http://localhost:6333/health

# 重建向量索引
curl -X DELETE http://localhost:6333/collections/{collection_name}
```

#### 4. 内存不足
```bash
# 调整Docker内存限制
docker-compose.yml:
  deploy:
    resources:
      limits:
        memory: 8G

# 监控内存使用
docker stats
```

### 日志分析
```bash
# 查看错误日志
docker-compose logs backend | grep ERROR

# 分析访问日志
docker-compose logs nginx | grep "POST /api"

# 监控响应时间
docker-compose logs backend | grep "completed"
```

## 备份和恢复

### 数据备份
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups/$DATE"

mkdir -p $BACKUP_DIR

# 备份数据库
docker-compose exec postgres pg_dump -U rag_user rag_db > $BACKUP_DIR/database.sql

# 备份向量数据
curl -X POST http://localhost:6333/collections/kb_1/snapshots
# 下载快照文件

# 备份上传文件
cp -r ./data/uploads $BACKUP_DIR/

# 备份配置文件
cp .env $BACKUP_DIR/
cp docker-compose.yml $BACKUP_DIR/

echo "备份完成: $BACKUP_DIR"
```

### 数据恢复
```bash
#!/bin/bash
# restore.sh
BACKUP_DIR=$1

# 停止服务
docker-compose down

# 恢复数据库
docker-compose up -d postgres
sleep 10
docker-compose exec -T postgres psql -U rag_user -d rag_db < $BACKUP_DIR/database.sql

# 恢复文件
cp -r $BACKUP_DIR/uploads ./data/

# 恢复配置
cp $BACKUP_DIR/.env ./
cp $BACKUP_DIR/docker-compose.yml ./

# 重启服务
docker-compose up -d

echo "恢复完成"
```

## 安全加固

### 网络安全
```bash
# 配置防火墙
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny 8000/tcp   # 禁止直接访问后端
sudo ufw deny 5432/tcp   # 禁止直接访问数据库
sudo ufw enable
```

### 应用安全
```bash
# 更新密钥
SECRET_KEY=$(openssl rand -hex 32)

# 启用HTTPS
# 配置SSL证书和强制HTTPS

# 限制API访问
# 配置Nginx限流和IP白名单

# 数据加密
# 启用数据库加密和传输加密
```

### 访问控制
```yaml
# docker-compose.override.yml
services:
  postgres:
    networks:
      - internal
  redis:
    networks:
      - internal
  qdrant:
    networks:
      - internal

networks:
  internal:
    driver: bridge
    internal: true
```

## 扩展和集群

### 水平扩展
```yaml
# docker-compose.scale.yml
services:
  backend:
    deploy:
      replicas: 3
    
  nginx:
    depends_on:
      - backend
    environment:
      - BACKEND_SERVERS=backend:8000
```

### 负载均衡
```nginx
# nginx配置
upstream backend {
    server backend_1:8000;
    server backend_2:8000;
    server backend_3:8000;
}
```

### 数据库集群
```bash
# PostgreSQL主从复制
# Redis Cluster配置
# Qdrant分布式部署
```

## 技术支持

### 联系方式
- 技术文档: [项目Wiki]
- 问题反馈: [GitHub Issues]
- 社区讨论: [GitHub Discussions]

### 版本升级
```bash
# 备份当前版本
./scripts/backup.sh

# 拉取最新代码
git pull origin main

# 重新构建镜像
docker-compose build --no-cache

# 执行数据库迁移
docker-compose exec backend python -m alembic upgrade head

# 重启服务
docker-compose up -d
```

---

**注意**: 生产环境部署前请仔细阅读所有配置项，确保安全性和稳定性。
