# 学习计划生成系统 - 部署说明

## 系统要求

### 方案一：使用 Docker（推荐）

- **Windows**: Windows 10/11, Docker Desktop for Windows
- **Mac**: macOS 10.15+, Docker Desktop for Mac
- **Linux**: 支持 Docker 的 Linux 发行版

### 方案二：手动部署（需要安装依赖）

- Python 3.9 或更高版本
- Node.js 18 或更高版本
- npm 或 yarn

---

## 快速开始（Docker 方式）

### 第一步：安装 Docker

#### Windows
1. 下载 Docker Desktop: https://www.docker.com/products/docker-desktop
2. 运行安装程序，按提示完成安装
3. 启动 Docker Desktop

#### Mac
1. 下载 Docker Desktop: https://www.docker.com/products/docker-desktop/mac
2. 安装 .dmg 文件
3. 启动 Docker Desktop

### 第二步：解压程序

将 `study-plan-system` 文件夹解压到任意位置，例如：
- Windows: `C:\study-plan-system`
- Mac/Linux: `~/study-plan-system`

### 第三步：启动程序

#### Windows
双击运行 `deploy.bat` 文件，或在命令行中运行：
```cmd
cd C:\study-plan-system
deploy.bat
```

#### Mac/Linux
在终端中运行：
```bash
cd ~/study-plan-system
chmod +x deploy.sh
./deploy.sh
```

### 第四步：访问程序

打开浏览器访问：http://localhost

**默认登录账号：**
- 用户名: `admin`
- 密码: `admin123`

---

## 手动部署方式（无需 Docker）

### 安装 Python 依赖

#### Windows
```cmd
python -m venv venv
venv\Scripts\activate
cd backend
pip install -r requirements.txt
```

#### Mac/Linux
```bash
python3 -m venv venv
source venv/bin/activate
cd backend
pip install -r requirements.txt
```

### 安装前端依赖

```bash
cd ../frontend
npm install
npm run build
```

### 启动后端

#### Windows
```cmd
cd ../backend
venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Mac/Linux
```bash
cd backend
source ../venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 启动前端（开发模式）

```bash
cd frontend
npm run dev
```

访问：http://localhost:3000

---

## 常用命令（Docker 方式）

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs

# 查看实时日志
docker-compose logs -f

# 停止并删除数据（清空数据）
docker-compose down -v
```

---

## 数据备份与恢复

### 备份数据

```bash
# 备份 Docker 卷中的数据
docker run --rm -v studyplan_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/studyplan-backup.tar.gz -C /data .
```

### 恢复数据

```bash
docker run --rm -v studyplan_postgres_data:/data -v $(pwd):/backup alpine tar xzf /backup/studyplan-backup.tar.gz -C /data
```

---

## 数据库位置

### Docker 方式
数据存储在 Docker 卷中，位置由 Docker 管理

### 本地部署方式
数据文件位置：`backend/study_plan.db`

---

## 常见问题

### 1. 端口被占用
如果 80 或 8000 端口被占用，修改 `.env` 文件中的端口号：
```
FRONTEND_PORT=8080
BACKEND_PORT=8001
```

### 2. 启动失败
检查 Docker 是否正在运行：
```bash
docker ps
```

### 3. 数据丢失
使用 `docker-compose down` 停止服务时会保留数据
使用 `docker-compose down -v` 会删除数据

### 4. 如何修改默认密码
首次登录后，可以通过 API 或直接修改数据库来更改密码

---

## 技术支持

如遇到问题，请检查：
1. Docker Desktop 是否正常运行
2. 端口是否被其他程序占用
3. 防火墙是否阻止了程序访问

---

## 许可证

MIT License
