@echo off
REM 学习计划生成系统 - Windows 打包脚本

set VERSION=1.0.0
set BUILD_DIR=dist
set PACKAGE_NAME=study-plan-system-v%VERSION%
set OUTPUT_FILE=%BUILD_DIR%\%PACKAGE_NAME%.zip

echo ==========================================
echo   学习计划生成系统 - 打包中...
echo   版本: %VERSION%
echo ==========================================

REM 清理并创建构建目录
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
mkdir "%BUILD_DIR%"

REM 创建临时目录用于打包
set TEMP_DIR=%BUILD_DIR%\%PACKAGE_NAME%
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%"

REM 复制核心文件
echo 复制核心文件...
xcopy /e /i /q backend "%TEMP_DIR%\backend"
xcopy /e /i /q frontend "%TEMP_DIR%\frontend"
copy /y README.md "%TEMP_DIR%\" >nul
copy /y DEPLOY.md "%TEMP_DIR%\" >nul
copy /y docker-compose.yml "%TEMP_DIR%\" >nul
copy /y .env.example "%TEMP_DIR%\" >nul
copy /y .gitignore "%TEMP_DIR%\" >nul
copy /y start-mac.sh "%TEMP_DIR%\" >nul
copy /y start-windows.bat "%TEMP_DIR%\" >nul
copy /y deploy.sh "%TEMP_DIR%\" >nul
copy /y deploy.bat "%TEMP_DIR%\" >nul

REM 清理临时文件
echo 清理临时文件...
del /f /q "%TEMP_DIR%\backend.log" 2>nul
del /f /q "%TEMP_DIR%\frontend.log" 2>nul
del /f /q "%TEMP_DIR%\.backend.pid" 2>nul
del /f /q "%TEMP_DIR%\.frontend.pid" 2>nul
del /f /q "%TEMP_DIR%\backend\*.db" 2>nul
for /d /r %%d in ("%TEMP_DIR%\backend\__pycache__") do @if exist "%%d" rmdir /s /q "%%d" 2>nul
for /d /r %%d in ("%TEMP_DIR%\backend\app\__pycache__") do @if exist "%%d" rmdir /s /q "%%d" 2>nul
for /d /r %%d in ("%TEMP_DIR%\backend\app\*\__pycache__") do @if exist "%%d" rmdir /s /q "%%d" 2>nul
if exist "%TEMP_DIR%\venv" rmdir /s /q "%TEMP_DIR%\venv" 2>nul
if exist "%TEMP_DIR%\frontend\node_modules" rmdir /s /q "%TEMP_DIR%\frontend\node_modules" 2>nul
if exist "%TEMP_DIR%\frontend\dist" rmdir /s /q "%TEMP_DIR%\frontend\dist" 2>nul

REM 创建压缩包
echo 创建压缩包...
powershell -command "Compress-Archive -Path '%TEMP_DIR%' -DestinationPath '%OUTPUT_FILE%' -Force"

REM 清理临时目录
rmdir /s /q "%TEMP_DIR%"

echo.
echo ==========================================
echo   打包完成！
echo ==========================================
echo.
echo 输出文件: %OUTPUT_FILE%
echo.
echo 使用方法:
echo   1. 将 %PACKAGE_NAME%.zip 发送给其他用户
echo   2. 用户解压压缩包
echo   3. 进入目录
echo   4. 按照 DEPLOY.md 中的说明进行部署
echo.

pause
