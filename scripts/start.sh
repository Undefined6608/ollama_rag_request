#!/bin/bash

# 企业级RAG智能问答系统启动脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Docker和Docker Compose
check_docker() {
    log_info "检查Docker环境..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker未安装，请先安装Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose未安装，请先安装Docker Compose"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        log_error "Docker服务未启动，请启动Docker服务"
        exit 1
    fi
    
    log_success "Docker环境检查通过"
}

# 检查Ollama服务
check_ollama() {
    log_info "检查Ollama服务..."
    
    OLLAMA_URL=${OLLAMA_BASE_URL:-http://localhost:11434}
    
    if curl -s "$OLLAMA_URL/api/tags" &> /dev/null; then
        log_success "Ollama服务运行正常"
    else
        log_warning "Ollama服务不可用，请确保Ollama正在运行"
        log_info "安装Ollama: curl -fsSL https://ollama.ai/install.sh | sh"
        log_info "启动Ollama: ollama serve"
        log_info "下载模型: ollama pull qwen:7b-chat"
    fi
}

# 创建必要的目录
create_directories() {
    log_info "创建必要的目录..."
    
    mkdir -p data/{uploads,logs}
    mkdir -p logs
    
    log_success "目录创建完成"
}

# 设置环境变量
setup_environment() {
    log_info "设置环境变量..."
    
    if [ ! -f .env ]; then
        log_info "创建.env文件..."
        cp env.example .env
        log_warning "请编辑.env文件设置您的配置"
    fi
    
    # 导出环境变量
    if [ -f .env ]; then
        export $(cat .env | grep -v '#' | xargs)
    fi
    
    log_success "环境变量设置完成"
}

# 构建和启动服务
start_services() {
    log_info "构建和启动服务..."
    
    # 停止现有服务
    docker-compose down
    
    # 构建镜像
    log_info "构建Docker镜像..."
    docker-compose build
    
    # 启动服务
    log_info "启动服务..."
    docker-compose up -d
    
    log_success "服务启动完成"
}

# 等待服务就绪
wait_for_services() {
    log_info "等待服务就绪..."
    
    # 等待数据库
    log_info "等待数据库就绪..."
    timeout 60 bash -c 'until docker-compose exec postgres pg_isready -U ${POSTGRES_USER:-rag_user} -d ${POSTGRES_DB:-rag_db}; do sleep 2; done'
    
    # 等待后端API
    log_info "等待后端API就绪..."
    timeout 120 bash -c 'until curl -s http://localhost:8000/health; do sleep 5; done'
    
    # 等待前端
    log_info "等待前端就绪..."
    timeout 60 bash -c 'until curl -s http://localhost:3000; do sleep 3; done'
    
    log_success "所有服务已就绪"
}

# 显示服务状态
show_status() {
    log_info "服务状态："
    docker-compose ps
    
    echo ""
    log_info "服务访问地址："
    echo "前端应用: http://localhost:3000"
    echo "后端API: http://localhost:8000"
    echo "API文档: http://localhost:8000/docs"
    echo "Qdrant管理: http://localhost:6333/dashboard"
    
    echo ""
    log_info "默认登录账户："
    echo "管理员: admin / admin123"
    echo "普通用户: demo / demo123"
}

# 主函数
main() {
    echo "=========================================="
    echo "企业级RAG智能问答系统"
    echo "启动脚本 v1.0.0"
    echo "=========================================="
    echo ""
    
    check_docker
    check_ollama
    create_directories
    setup_environment
    start_services
    wait_for_services
    show_status
    
    echo ""
    log_success "系统启动完成！"
    echo ""
    echo "使用 'docker-compose logs -f' 查看日志"
    echo "使用 'docker-compose down' 停止服务"
    echo "使用 'scripts/stop.sh' 停止并清理服务"
}

# 执行主函数
main "$@"
