@echo off
echo ==========================================
echo   学习计划生成系统 - 部署脚本 (Windows)
echo ==========================================

REM 检查 Docker 是否安装
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未检测到 Docker，请先安装 Docker Desktop
    echo   下载地址: https://docs.docker.com/desktop/install/windows-install/
    pause
    exit /b 1
)

REM 复制环境变量文件
if not exist .env (
    copy .env.example .env
    echo 已创建 .env 配置文件
)

REM 启动服务
echo 正在启动服务...
docker-compose up -d

echo.
echo ==========================================
echo   部署完成！
echo ==========================================
echo.
echo 访问地址: http://localhost
echo 默认账号: admin
echo 默认密码: admin123
echo.
echo 其他命令:
echo   停止服务: docker-compose down
echo   查看日志: docker-compose logs
echo   重启服务: docker-compose restart
echo.
pause
