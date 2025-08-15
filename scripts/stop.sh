#!/bin/bash

# 企业级RAG智能问答系统停止脚本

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

# 停止服务
stop_services() {
    log_info "停止服务..."
    
    if docker-compose ps | grep -q "Up"; then
        docker-compose down
        log_success "服务已停止"
    else
        log_info "服务未在运行"
    fi
}

# 清理资源
cleanup_resources() {
    log_info "清理Docker资源..."
    
    # 清理悬空的镜像
    if docker images -f "dangling=true" -q | grep -q .; then
        docker rmi $(docker images -f "dangling=true" -q)
        log_info "已清理悬空镜像"
    fi
    
    # 清理未使用的网络
    if docker network ls -q -f "dangling=true" | grep -q .; then
        docker network prune -f
        log_info "已清理未使用的网络"
    fi
    
    # 清理未使用的卷（可选）
    read -p "是否清理未使用的Docker卷？这将删除所有数据 (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker volume prune -f
        log_warning "已清理未使用的卷，数据已删除"
    fi
}

# 显示状态
show_status() {
    log_info "当前Docker状态："
    
    echo ""
    echo "容器状态："
    docker-compose ps
    
    echo ""
    echo "镜像列表："
    docker images | grep -E "(rag|ollama|postgres|redis|qdrant)"
    
    echo ""
    echo "卷列表："
    docker volume ls | grep -E "(rag|postgres|redis|qdrant)"
}

# 完全清理（包括数据）
full_cleanup() {
    log_warning "执行完全清理，这将删除所有数据..."
    
    read -p "确定要删除所有数据吗？此操作不可逆 (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # 停止并删除容器
        docker-compose down -v --remove-orphans
        
        # 删除项目相关的镜像
        docker images | grep "rag" | awk '{print $3}' | xargs -r docker rmi -f
        
        # 删除项目相关的卷
        docker volume ls | grep "rag" | awk '{print $2}' | xargs -r docker volume rm
        
        # 清理构建缓存
        docker builder prune -f
        
        log_success "完全清理完成"
    else
        log_info "取消清理操作"
    fi
}

# 主函数
main() {
    echo "=========================================="
    echo "企业级RAG智能问答系统"
    echo "停止脚本 v1.0.0"
    echo "=========================================="
    echo ""
    
    case "${1:-stop}" in
        "stop")
            stop_services
            ;;
        "clean")
            stop_services
            cleanup_resources
            ;;
        "full-clean")
            full_cleanup
            ;;
        "status")
            show_status
            ;;
        *)
            echo "用法: $0 [stop|clean|full-clean|status]"
            echo ""
            echo "命令说明："
            echo "  stop       - 停止服务（默认）"
            echo "  clean      - 停止服务并清理Docker资源"
            echo "  full-clean - 完全清理，包括删除所有数据"
            echo "  status     - 显示当前状态"
            exit 1
            ;;
    esac
    
    echo ""
    log_success "操作完成！"
}

# 执行主函数
main "$@"
