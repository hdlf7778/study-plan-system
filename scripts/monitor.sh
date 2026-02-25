#!/bin/bash
# 学习计划生成系统 - 健康监控脚本

BACKEND_URL="${BACKEND_URL:-https://yourdomain.com/api/health}"
FRONTEND_URL="${FRONTEND_URL:-https://yourdomain.com}"
ALERT_ENABLED="${ALERT_ENABLED:-false}"
ALERT_EMAIL="${ALERT_EMAIL:-admin@yourdomain.com}"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

check_backend() {
    echo -n "检查后端 ($BACKEND_URL)... "
    response=$(curl -s -w "%{http_code}" -o /dev/null --max-time 10 "$BACKEND_URL")
    if [ "$response" = "200" ]; then
        echo -e "${GREEN}OK${NC}"
        return 0
    elif [ "$response" = "000" ]; then
        echo -e "${YELLOW}TIMEOUT${NC}"
        return 1
    else
        echo -e "${RED}DOWN (HTTP $response)${NC}"
        return 1
    fi
}

check_frontend() {
    echo -n "检查前端 ($FRONTEND_URL)... "
    response=$(curl -s -w "%{http_code}" -o /dev/null --max-time 10 "$FRONTEND_URL")
    if [ "$response" = "200" ] || [ "$response" = "301" ]; then
        echo -e "${GREEN}OK${NC}"
        return 0
    elif [ "$response" = "000" ]; then
        echo -e "${YELLOW}TIMEOUT${NC}"
        return 1
    else
        echo -e "${RED}DOWN (HTTP $response)${NC}"
        return 1
    fi
}

check_docker() {
    echo -n "检查 Docker 容器..."
    containers=$(docker ps --format "{{.Names}}" | grep studyplan | wc -l)
    if [ "$containers" -ge 3 ]; then
        echo -e "${GREEN}$containers 个容器运行中${NC}"
        return 0
    else
        echo -e "${YELLOW}$containers 个容器运行中（预期 4 个）${NC}"
        return 1
    fi
}

send_alert() {
    local message="$1"
    local service="$2"

    if [ "$ALERT_ENABLED" = "true" ]; then
        echo "发送告警邮件..."
        echo "服务: $service" | mail -s "StudyPlan Monitor Alert" \
            -a "From: StudyPlan Monitor <noreply@yourdomain.com>" \
            -a "To: $ALERT_EMAIL" \
            -a "Subject: [ALERT] StudyPlan System - $service Down" \
            -a "Content-Type: text/plain; charset=UTF-8" \
            -e "$message"
        echo "告警邮件已发送"
    fi
}

# 主检查函数
main_check() {
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local backend_status=0
    local frontend_status=0
    local docker_status=0

    echo ""
    echo "=========================================="
    echo "  健康检查: $timestamp"
    echo "=========================================="
    echo ""

    backend_status=$(check_backend)
    frontend_status=$(check_frontend)
    docker_status=$(check_docker)

    echo ""
    echo "检查结果:"
    echo "--------------------------------"

    if [ $backend_status -eq 0 ] && [ $frontend_status -eq 0 ] && [ $docker_status -eq 0 ]; then
        echo -e "${GREEN}所有服务正常运行${NC}"
    else
        echo -e "${RED}发现以下问题:${NC}"
        if [ $backend_status -ne 0 ]; then
            echo "  - 后端服务异常"
            send_alert "$timestamp 后端 (Backend) 服务异常" "Backend"
        fi
        if [ $frontend_status -ne 0 ]; then
            echo "  - 前端服务异常"
            send_alert "$timestamp 前端 (Frontend) 服务异常" "Frontend"
        fi
        if [ $docker_status -ne 0 ]; then
            echo "  - Docker 容器异常"
            send_alert "$timestamp Docker 容器异常" "Docker"
        fi
    fi

    echo "=========================================="
    echo ""

    # 如果所有检查通过，返回 0；否则返回 1
    if [ $backend_status -eq 0 ] && [ $frontend_status -eq 0 ] && [ $docker_status -eq 0 ]; then
        return 0
    else
        return 1
    fi
}

# 单次检查模式
if [ "$1" = "--once" ]; then
    main_check
    exit $?
fi

# 守护模式（每 60 秒检查一次）
echo "开始守护模式（每 60 秒检查一次服务健康状态）..."
echo "按 Ctrl+C 停止"
echo ""

while true; do
    main_check
    sleep 60
done
