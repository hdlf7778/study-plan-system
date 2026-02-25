#!/bin/bash

echo "=========================================="
echo "  学习计划生成系统 - 部署脚本"
echo "=========================================="

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "错误: 未检测到 Docker，请先安装 Docker"
    echo "  Mac: https://docs.docker.com/desktop/install/mac-install/"
    echo "  Windows: https://docs.docker.com/desktop/install/windows-install/"
    exit 1
fi

# 复制环境变量文件
if [ ! -f .env ]; then
    cp .env.example .env
    echo "已创建 .env 配置文件"
fi

# 启动服务
echo "正在启动服务..."
docker-compose up -d

echo ""
echo "=========================================="
echo "  部署完成！"
echo "=========================================="
echo ""
echo "访问地址: http://localhost"
echo "默认账号: admin"
echo "默认密码: admin123"
echo ""
echo "其他命令:"
echo "  停止服务: docker-compose down"
echo "  查看日志: docker-compose logs"
echo "  重启服务: docker-compose restart"
echo ""
