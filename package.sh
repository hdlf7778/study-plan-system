#!/bin/bash
# 学习计划生成系统 - 打包脚本
# 用于创建可分发的发布包

set -e

VERSION="1.0.0"
BUILD_DIR="dist"
PACKAGE_NAME="study-plan-system-v${VERSION}"
OUTPUT_FILE="${BUILD_DIR}/${PACKAGE_NAME}.tar.gz"

echo "=========================================="
echo "  学习计划生成系统 - 打包中..."
echo "  版本: ${VERSION}"
echo "=========================================="

# 清理并创建构建目录
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

# 创建临时目录用于打包
TEMP_DIR="${BUILD_DIR}/${PACKAGE_NAME}"
rm -rf "$TEMP_DIR"
mkdir -p "$TEMP_DIR"

# 复制核心文件
echo "复制核心文件..."
cp -r backend "$TEMP_DIR/"
cp -r frontend "$TEMP_DIR/"
cp README.md "$TEMP_DIR/"
cp DEPLOY.md "$TEMP_DIR/"
cp PRODUCTION.md "$TEMP_DIR/"
cp docker-compose.yml "$TEMP_DIR/"
cp docker-compose.prod.yml "$TEMP_DIR/"
cp .env.example "$TEMP_DIR/"
cp .gitignore "$TEMP_DIR/"

# 复制启动脚本
cp start-mac.sh "$TEMP_DIR/"
cp start-windows.bat "$TEMP_DIR/"
cp deploy.sh "$TEMP_DIR/"
cp deploy-prod.sh "$TEMP_DIR/"
cp deploy.bat "$TEMP_DIR/"

# 设置启动脚本权限
chmod +x "$TEMP_DIR"/start-*.sh
chmod +x "$TEMP_DIR"/deploy.sh

# 创建前端构建说明
cat > "$TEMP_DIR/BUILD_FRONTEND.md" << 'EOF'
# 前端构建说明（可选）

如果需要使用生产环境的前端（非开发模式），请执行以下步骤：

## 1. 安装依赖
cd frontend
npm install

## 2. 构建前端
npm run build

## 3. 构建完成后
- 构建产物在 frontend/dist 目录
- 使用 nginx 或其他 web 服务器托管 frontend/dist 目录
- 修改 nginx 配置指向前端静态文件
EOF

# 创建更新日志
cat > "$TEMP_DIR/CHANGELOG.md" << 'EOF'
# 更新日志

## v1.0.0 (2026-02-25)

### 新功能
- 学生管理（增删改查）
- 学科方向管理
- 课程管理（支持Excel导入）
- 时间模板管理
- 学习计划自动生成
- Excel/PDF 导出学习计划

### 技术栈
- 后端: FastAPI + SQLAlchemy + PostgreSQL
- 前端: Vue 3 + Element Plus
- 部署: Docker Compose

### 默认账号
- 用户名: admin
- 密码: admin123
EOF

# 清理临时文件
echo "清理临时文件..."
rm -f "$TEMP_DIR/backend.log"
rm -f "$TEMP_DIR/frontend.log"
rm -f "$TEMP_DIR/.backend.pid"
rm -f "$TEMP_DIR/.frontend.pid"
rm -f "$TEMP_DIR/backend/"*.db
rm -f "$TEMP_DIR/backend/"*.sqlite
rm -rf "$TEMP_DIR/backend/__pycache__"
rm -rf "$TEMP_DIR/backend/app/__pycache__"
rm -rf "$TEMP_DIR/backend/app/*/__pycache__"
rm -rf "$TEMP_DIR/venv"
rm -rf "$TEMP_DIR/frontend/node_modules"
rm -rf "$TEMP_DIR/frontend/dist"

# 创建压缩包
echo "创建压缩包..."
cd "$BUILD_DIR"
tar czf "$PACKAGE_NAME.tar.gz" "$PACKAGE_NAME"

# 等待压缩完成
sleep 1

# 计算文件大小
SIZE=$(ls -lh "$OUTPUT_FILE" 2>/dev/null | awk '{print $5}') || echo "未知"

# 清理临时目录
rm -rf "$TEMP_DIR"

echo ""
echo "=========================================="
echo "  打包完成！"
echo "=========================================="
echo ""
echo "输出文件: $OUTPUT_FILE"
echo "文件大小: $SIZE"
echo ""
echo "使用方法:"
echo "  1. 将 $OUTPUT_FILE 发送给其他用户"
echo "  2. 用户解压: tar xzf $PACKAGE_NAME.tar.gz"
echo "  3. 进入目录: cd $PACKAGE_NAME"
echo "  4. 按照 DEPLOY.md 中的说明进行部署"
echo ""
