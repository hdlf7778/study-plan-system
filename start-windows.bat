@echo off
REM 学习计划生成系统 - 启动脚本 (Windows)

echo ==========================================
echo   学习计划生成系统 - 启动中...
echo ==========================================

REM 检查 Python
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Python，请先安装 Python 3.9+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查 Node.js
node --version >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到 Node.js，请先安装 Node.js 18+
    echo 下载地址: https://nodejs.org/
    pause
    exit /b 1
)

REM 进入项目目录
cd /d "%~dp0"

REM 检查虚拟环境
if not exist "venv" (
    echo 创建 Python 虚拟环境...
    python -m venv venv
)

REM 安装后端依赖
echo 检查后端依赖...
call venv\Scripts\activate.bat
pip install -q -r backend\requirements.txt

REM 安装前端依赖
echo 检查前端依赖...
cd frontend
if not exist "node_modules" (
    npm install
)

REM 启动后端（新窗口）
echo 启动后端服务...
cd ..\backend
start "Study Plan Backend" cmd /k "call ..\venv\Scripts\activate.bat && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"

REM 启动前端（新窗口）
echo 启动前端服务...
cd ..\frontend
start "Study Plan Frontend" cmd /k "npm run dev"

REM 等待服务启动
timeout /t 5 /nobreak >nul

echo.
echo ==========================================
echo   启动完成！
echo ==========================================
echo.
echo 访问地址: http://localhost:3000
echo 默认账号: admin
echo 默认密码: admin123
echo.
echo 后端和前端将在新窗口中运行
echo 关闭对应窗口即可停止服务
echo.
pause
