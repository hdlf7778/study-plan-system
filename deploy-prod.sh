#!/bin/bash
# 学习计划生成系统 - 生产环境部署脚本

set -e

echo "=========================================="
echo "  生产环境部署脚本"
echo "=========================================="
echo ""

# 配置
PROD_COMPOSE="docker-compose.prod.yml"
BACKUP_DIR="./scripts"
ENV_FILE=".env.production"
REQUIRED_VARS=("DATABASE_URL" "REDIS_URL" "SECRET_KEY" "ENVIRONMENT")

# 检查环境配置
check_config() {
    echo "检查环境配置..."

    if [ ! -f "$ENV_FILE" ]; then
        echo "错误: 环境配置文件 $ENV_FILE 不存在"
        echo "请复制 .env.example 到 $ENV_FILE 并配置生产环境变量"
        return 1
    fi

    # 检查必需的配置
    source "$ENV_FILE"
    missing_vars=()

    for var in "${REQUIRED_VARS[@]}"; do
        if [ -z "${!var}" ]; then
            missing_vars+=("$var")
        fi
    done

    if [ ${#missing_vars[@]} -gt 0 ]; then
        echo "错误: 以下必需的环境变量未设置："
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        echo ""
        echo "请在 $ENV_FILE 中设置以下变量："
        echo "  DATABASE_URL=postgresql://user:password@host:port/database"
        echo "  REDIS_URL=redis://host:port"
        echo "  SECRET_KEY=<至少32位的随机密钥>"
        echo "  ENVIRONMENT=production"
        echo ""
        return 1
    fi

    echo "环境配置检查通过 ✓"
    return 0
}

# 验证 Docker
check_docker() {
    echo "检查 Docker..."
    if ! command -v docker &> /dev/null; then
        echo "错误: Docker 未安装"
        echo "请先安装 Docker: https://docs.docker.com/engine/install/"
        return 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        echo "错误: Docker Compose 未安装"
        echo "请先安装 Docker Compose: https://docs.docker.com/compose/install/"
        return 1
    fi

    echo "Docker 检查通过 ✓"
    return 0
}

# 停止旧容器
stop_old() {
    echo "停止旧容器..."
    docker-compose down 2>/dev/null
    echo "旧容器已停止 ✓"
}

# 启动生产服务
start_prod() {
    echo "启动生产服务..."
    docker-compose -f "$PROD_COMPOSE" up -d

    # 等待服务启动
    echo "等待服务启动（30秒）..."
    sleep 30

    # 检查容器状态
    echo ""
    echo "=========================================="
    echo "  容器状态"
    echo "=========================================="
    docker-compose -f "$PROD_COMPOSE" ps

    # 测试后端健康
    echo ""
    echo "测试后端健康检查..."
    backend_health=$(curl -s -w "%{http_code}" --max-time 10 http://localhost:8000/health)
    if [ "$backend_health" = "200" ]; then
        echo "后端健康检查: 通过 ✓"
    else
        echo "后端健康检查: 失败 (HTTP $backend_health)"
        echo "请查看日志: docker-compose -f $PROD_COMPOSE logs backend"
    fi

    # 测试前端
    echo ""
    echo "测试前端访问..."
    frontend_status=$(curl -s -w "%{http_code}" --max-time 10 http://localhost)
    if [ "$frontend_status" = "200" ] || [ "$frontend_status" = "301" ]; then
        echo "前端访问: 通过 ✓"
    else
        echo "前端访问: 失败 (HTTP $frontend_status)"
        echo "请查看日志: docker-compose -f $PROD_COMPOSE logs frontend"
    fi
}

# 运行数据库迁移
run_migrations() {
    echo ""
    echo "运行数据库迁移..."
    docker-compose -f "$PROD_COMPOSE" exec -T db alembic upgrade head

    if [ $? -eq 0 ]; then
        echo "数据库迁移: 成功 ✓"
    else
        echo "数据库迁移: 失败"
        return 1
    fi
}

# 显示部署信息
show_info() {
    echo ""
    echo "=========================================="
    echo "  部署完成"
    echo "=========================================="
    echo ""
    echo "访问地址:"
    echo "  前端: http://localhost (或配置的域名)"
    echo "  后端 API: http://localhost:8000/api"
    echo "  API 文档: http://localhost:8000/docs"
    echo ""
    echo "管理命令:"
    echo "  查看日志: docker-compose -f $PROD_COMPOSE logs -f"
    echo "  查看状态: docker-compose -f $PROD_COMPOSE ps"
    echo "  停止服务: docker-compose -f $PROD_COMPOSE down"
    echo "  重启服务: docker-compose -f $PROD_COMPOSE restart"
    echo ""
    echo "备份脚本位于: $BACKUP_DIR/"
    echo "  数据库备份: ./scripts/backup.sh"
    echo "  数据库恢复: ./scripts/restore.sh"
    echo "  监控脚本: ./scripts/monitor.sh"
    echo ""
    echo "⚠️  请在部署后立即执行以下操作："
    echo "  1. 修改管理员默认密码（使用 scripts/change-password.sh 或通过 API）"
    echo "  2. 确保已配置正确的域名和 SSL 证书"
    echo "  3. 配置邮件告警（修改 scripts/monitor.sh 中的 ALERT_ENABLED）"
}

# 主流程
main() {
    if check_config && check_docker; then
        stop_old

        if run_migrations; then
            start_prod
            show_info
        fi
    fi
}

# 菜单
case "${1:-help}" in
    start)
        main
        ;;
    stop)
        echo "停止服务..."
        docker-compose -f "$PROD_COMPOSE" down
        echo "服务已停止"
        ;;
    restart)
        echo "重启服务..."
        docker-compose -f "$PROD_COMPOSE" restart
        ;;
    status)
        docker-compose -f "$PROD_COMPOSE" ps
        ;;
    logs)
        docker-compose -f "$PROD_COMPOSE" logs -f ${2:-backend}
        ;;
    migrate)
        run_migrations
        ;;
    *)
        echo "用法: $0 {start|stop|restart|status|logs|migrate}"
        echo ""
        echo "命令:"
        echo "  start   - 部署/启动生产服务"
        echo "  stop    - 停止所有服务"
        echo "  restart  - 重启所有服务"
        echo "  status  - 查看容器状态"
        echo "  logs    - 查看服务日志（默认后端，可指定前端）"
        echo "  migrate  - 运行数据库迁移"
        ;;
esac
