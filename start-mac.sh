#!/bin/bash

# 学习计划生成系统 - 启动脚本 (Mac/Linux)

echo "=========================================="
echo "  学习计划生成系统 - 启动中..."
echo "=========================================="

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python3，请先安装 Python 3.9+"
    exit 1
fi

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "错误: 未找到 Node.js，请先安装 Node.js 18+"
    exit 1
fi

# 进入项目目录
cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 安装后端依赖
echo "检查后端依赖..."
source venv/bin/activate
pip install -q -r backend/requirements.txt

# 安装前端依赖
echo "检查前端依赖..."
cd frontend
if [ ! -d "node_modules" ]; then
    npm install
fi

# 启动后端（后台）
cd ../backend
echo "启动后端服务..."
source ../venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# 启动前端（后台）
cd ../frontend
echo "启动前端服务..."
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "前端 PID: $FRONTEND_PID"

# 等待服务启动
sleep 5

echo ""
echo "=========================================="
echo "  启动完成！"
echo "=========================================="
echo ""
echo "访问地址: http://localhost:3000"
echo "默认账号: admin"
echo "默认密码: admin123"
echo ""
echo "按 Ctrl+C 停止所有服务"
echo "或单独使用以下命令停止:"
echo "  kill $BACKEND_PID  (停止后端)"
echo "  kill $FRONTEND_PID (停止前端)"
echo ""

# 保存 PID 到文件
echo $BACKEND_PID > ../.backend.pid
echo $FRONTEND_PID > ../.frontend.pid

# 等待用户中断
trap "echo ''; echo '停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; rm -f ../.backend.pid ../.frontend.pid; echo '服务已停止'; exit 0" INT TERM

# 保持脚本运行
wait
