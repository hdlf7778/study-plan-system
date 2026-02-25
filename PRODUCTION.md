# 生产环境部署指南

本文档介绍如何将学习计划生成系统部署到生产环境（网站服务器）。

---

## 目录

1. [环境要求](#1-环境要求)
2. [生产环境配置](#2-生产环境配置)
3. [数据库配置](#3-数据库配置)
4. [前端构建](#4-前端构建)
5. [Nginx 配置](#5-nginx-配置)
6. [SSL 证书配置](#6-ssl-证书配置)
7. [安全加固](#7-安全加固)
8. [监控和日志](#8-监控和日志)
9. [备份策略](#9-备份策略)
10. [CI/CD 配置](#10-cicd-配置)

---

## 1. 环境要求

### 服务器要求

- **操作系统**: Linux (Ubuntu 20.04+ / CentOS 7+ / Debian 10+)
- **CPU**: 2核及以上
- **内存**: 4GB 及以上
- **磁盘**: 20GB 及以上
- **网络**: 公网 IP

### 软件要求

- **Docker**: 20.10 或更高版本
- **Docker Compose**: 2.0 或更高版本
- **Nginx**: 1.18 或更高版本

---

## 2. 生产环境配置

### 2.1 创建生产环境变量

```bash
# 创建生产环境配置文件
cp .env.example .env.production
```

编辑 `.env.production` 文件：

```env
# 数据库配置（生产环境使用 PostgreSQL）
POSTGRES_USER=studyplan_prod
POSTGRES_PASSWORD=<强密码-请更换>
POSTGRES_DB=study_plan_prod
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis 配置
REDIS_HOST=redis
REDIS_PORT=6379

# 后端配置
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
SECRET_KEY=<随机生成的密钥-至少32位>
ENVIRONMENT=production
ACCESS_TOKEN_EXPIRE_MINUTES=60

# 前端配置
FRONTEND_HOST=0.0.0.0
FRONTEND_PORT=80

# 数据库 URL
DATABASE_URL=postgresql://studyplan_prod:<强密码>@db:5432/study_plan_prod
```

### 2.2 生成密钥

```bash
# 生成强密钥
python3 -c "
import secrets
print('SECRET_KEY=' + secrets.token_urlsafe(32))
print('POSTGRES_PASSWORD=' + secrets.token_urlsafe(16))
"
```

### 2.3 创建 Docker Compose 生产配置

创建 `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    container_name: studyplan_postgres_prod
    restart: unless-stopped
    environment:
      POSTGRES_USER: studyplan_prod
      POSTGRES_PASSWORD: \${POSTGRES_PASSWORD}
      POSTGRES_DB: study_plan_prod
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - studyplan_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U \${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: studyplan_redis_prod
    restart: unless-stopped
    networks:
      - studyplan_network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    container_name: studyplan_backend_prod
    restart: unless-stopped
    environment:
      - DATABASE_URL=postgresql://studyplan_prod:\${POSTGRES_PASSWORD}@db:5432/study_plan_prod
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=\${SECRET_KEY}
      - ENVIRONMENT=production
    depends_on:
      - db:
          condition: service_healthy
      - redis:
          condition: service_healthy
    networks:
      - studyplan_network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build: ./frontend
    container_name: studyplan_frontend_prod
    restart: unless-stopped
    depends_on:
      - backend:
          condition: service_healthy
    networks:
      - studyplan_network

  nginx:
    image: nginx:1.25-alpine
    container_name: studyplan_nginx_prod
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - nginx_cache:/var/cache/nginx
    depends_on:
      - frontend:
          condition: service_healthy
      - backend:
          condition: service_healthy
    networks:
      - studyplan_network

volumes:
  postgres_data:
    driver: local
  nginx_cache:

networks:
  studyplan_network:
    driver: bridge
```

---

## 3. 数据库配置

### 3.1 PostgreSQL vs SQLite

生产环境必须使用 PostgreSQL，不要使用 SQLite。

### 3.2 初始化数据库

```bash
# 连接到 PostgreSQL 容器执行数据库迁移
docker exec -it studyplan_postgres_prod alembic upgrade head
```

### 3.3 创建初始管理员

```bash
# 连接到 PostgreSQL
docker exec -it studyplan_postgres_prod psql -U studyplan_prod -d study_plan_prod

# 插入初始管理员（密码请在生成后立即修改！）
INSERT INTO users (username, hashed_password) VALUES ('admin', '$2b$12$...');  -- 替换为实际哈希值

# 插入默认学科方向
INSERT INTO directions (name, description) VALUES
('公务员', '公务员考试相关课程'),
('事业单位', '事业单位考试相关课程'),
('金融银行', '金融银行招聘考试相关课程'),
('央国企', '央企国企招聘考试相关课程'),
('其他', '其他类型课程');

\q
```

---

## 4. 前端构建

### 4.1 构建生产版本

```bash
cd frontend

# 安装依赖
npm ci

# 构建生产版本
npm run build

# 输出将在 frontend/dist 目录
```

### 4.2 修改环境配置

创建或修改 `frontend/.env.production`:

```env
VITE_API_BASE_URL=https://yourdomain.com/api
VITE_APP_TITLE=学习计划生成系统
```

### 4.3 验证构建

```bash
# 检查 dist 目录
ls -lh frontend/dist

# 使用 Docker 验证
docker run --rm -v "$(pwd)/frontend/dist:/usr/share/nginx/html" nginx:alpine ls -lh /usr/share/nginx/html
```

---

## 5. Nginx 配置

### 5.1 创建 Nginx 配置目录

```bash
mkdir -p nginx/ssl
```

### 5.2 创建 Nginx 配置文件

创建 `nginx/nginx.conf`:

```nginx
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # 日志格式
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent"';

    access_log /var/log/nginx/access.log main;

    # 基本安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # 限流配置
    limit_req_zone $binary_remote_addr zone=10m rate=10r/s;
    limit_req_status 429;

    # 上传大小限制
    client_max_body_size 20m;

    # 缓存配置
    proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=studyplan_cache:10m inactive=60m use_temp_path=off;

    # HTTP 重定向到 HTTPS
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;

        # Let's Encrypt 验证
        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }

        location / {
            return 301 https://$server_name$request_uri;
        }
    }

    # HTTPS 配置
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL 证书
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # Gzip 压缩
        gzip on;
        gzip_vary on;
        gzip_min_length 1024;
        gzip_comp_level 6;
        gzip_types
            text/plain
            text/css
            text/xml
            text/javascript
            application/json
            application/javascript
            application/xml+rss
            application/atom+xml
            image/svg+xml;

        # 前端静态文件
        location / {
            root /usr/share/nginx/html;
            try_files $uri $uri/ /index.html;
            expires 7d;
            add_header Cache-Control "public, max-age=604800, immutable";
        }

        # API 代理
        location /api/ {
            limit_req zone=$binary_remote_addr burst=20 nodelay;

            proxy_pass http://backend:8000;
            proxy_http_version 1.1;

            # 代理头
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            # 超时设置
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;

            # 缓存 GET 请求
            proxy_cache_bypass $http_upgrade;
            proxy_cache_valid 200 10m;
            proxy_cache_methods GET HEAD;
            proxy_no_cache $cookie;

            # 禁用缓存
            proxy_cache_bypass $http_pragma;
            proxy_no_cache $http_authorization;
        }

        # 健康检查端点
        location /health {
            access_log off;
            return 200 "healthy";
        }
    }
}
```

---

## 6. SSL 证书配置

### 6.1 使用 Let's Encrypt（免费）

```bash
# 安装 Certbot
sudo apt update
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# 自动续期
sudo certbot renew --dry-run
```

### 6.2 使用商业证书

将证书文件放置在 `nginx/ssl/` 目录：
- `fullchain.pem` - 完整证书链
- `privkey.pem` - 私钥

### 6.3 证书权限

```bash
chmod 600 nginx/ssl/privkey.pem
chmod 644 nginx/ssl/fullchain.pem
```

---

## 7. 安全加固

### 7.1 更改默认密码

部署后立即通过以下方式更改默认密码：

```bash
# 方式一：通过 API 修改
curl -X POST https://yourdomain.com/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin-token>" \
  -d '{"old_password": "admin123", "new_password": "<强密码>"}'

# 方式二：直接修改数据库
docker exec -it studyplan_postgres_prod psql -U studyplan_prod -d study_plan_prod
UPDATE users SET hashed_password = '<新密码哈希>' WHERE username = 'admin';
```

### 7.2 防火墙配置

```bash
# Ubuntu/Debian
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --reload
```

### 7.3 禁用不必要的服务

```bash
# 在服务器上停止不需要的 Docker 服务
# 不要停止必要的服务，如 PostgreSQL 和 Redis（由 Docker Compose 管理）
```

---

## 8. 监控和日志

### 8.1 日志配置

创建日志挂载目录：

```yaml
# 在 docker-compose.prod.yml 中添加
services:
  backend:
    volumes:
      - ./logs/backend:/app/logs
      - ./logs/nginx:/var/log/nginx
```

### 8.2 日志轮转

创建 `logrotate` 配置：

```bash
# /etc/logrotate.d/studyplan-nginx
/var/log/nginx/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data
    sharedscripts
        postrotate
            test ! -f /var/run/nginx.pid || exit 0
            kill -USR1 `cat /var/run/nginx.pid`
}
```

### 8.3 监控脚本

创建 `scripts/monitor.sh`:

```bash
#!/bin/bash
# 简单的健康检查脚本

BACKEND_URL="https://yourdomain.com/api/health"
FRONTEND_URL="https://yourdomain.com"

check_backend() {
    response=$(curl -s -w "%{http_code}" -o /dev/null "$BACKEND_URL")
    if [ "$response" != "200" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Backend is DOWN: HTTP $response"
        # 可以在这里添加告警通知
        return 1
    fi
    return 0
}

check_frontend() {
    response=$(curl -s -w "%{http_code}" -o /dev/null "$FRONTEND_URL")
    if [ "$response" != "200" ] && [ "$response" != "301" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Frontend is DOWN: HTTP $response"
        return 1
    fi
    return 0
}

# 主检查
if check_backend && check_frontend; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] All services are UP"
    exit 0
else
    exit 1
fi
```

---

## 9. 备份策略

### 9.1 数据库备份脚本

创建 `scripts/backup.sh`:

```bash
#!/bin/bash
# 数据库备份脚本

BACKUP_DIR="/backups/studyplan"
TIMESTAMP=$(date '+%Y%m%d_%H%M%S')
DB_CONTAINER="studyplan_postgres_prod"
DB_NAME="study_plan_prod"

# 创建备份目录
mkdir -p "$BACKUP_DIR"

# 备份数据库
echo "Starting database backup..."
docker exec "$DB_CONTAINER" pg_dump -U studyplan_prod -d "$DB_NAME" | gzip > "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz"

# 验证备份
if [ -f "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz" ]; then
    SIZE=$(du -h "$BACKUP_DIR/studyplan_$TIMESTAMP.sql.gz" | cut -f1)
    echo "Backup completed: $SIZE"

    # 删除 7 天前的备份（保留 7 个备份）
    find "$BACKUP_DIR" -name "studyplan_*.sql.gz" -mtime +7 -delete

    exit 0
else
    echo "Backup failed!"
    exit 1
fi
```

### 9.2 恢复脚本

创建 `scripts/restore.sh`:

```bash
#!/bin/bash
# 数据库恢复脚本

BACKUP_FILE="$1"
DB_CONTAINER="studyplan_postgres_prod"
DB_NAME="study_plan_prod"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

echo "Warning: This will overwrite the current database!"
read -p "Continue? (y/n) "

if [ "$REPLY" != "y" ]; then
    exit 0
fi

# 恢复数据库
echo "Restoring database..."
gunzip -c "$BACKUP_FILE" | docker exec -i "$DB_CONTAINER" psql -U studyplan_prod -d "$DB_NAME"

echo "Restore completed!"
```

### 9.3 自动备份（Cron）

```bash
# 编辑 crontab
crontab -e

# 每天凌晨 2 点备份数据库
0 2 * * * /path/to/scripts/backup.sh >> /var/log/studyplan-backup.log 2>&1
```

---

## 10. CI/CD 配置（可选但推荐）

### 10.1 GitHub Actions 工作流

创建 `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
    tags: ['v*']

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Setup Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Login to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push images
        run: |
          docker buildx build --platform linux/amd64,linux/arm64 -t your-username/studyplan-backend:latest ./backend
          docker buildx build --platform linux/amd64,linux/arm64 -t your-username/studyplan-frontend:latest ./frontend
          docker push your-username/studyplan-backend:latest
          docker push your-username/studyplan-frontend:latest

      - name: Deploy to server
        uses: appleboy/ssh-action@v1.0.0
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /opt/studyplan
            docker-compose -f docker-compose.prod.yml pull
            docker-compose -f docker-compose.prod.yml up -d
```

### 10.2 设置 GitHub Secrets

在 GitHub 仓库设置中添加以下 Secrets：
- `DOCKER_USERNAME`: Docker Hub 用户名
- `DOCKER_PASSWORD`: Docker Hub 密码或访问令牌
- `SERVER_HOST`: 服务器 IP 或域名
- `SERVER_USER`: SSH 用户名
- `SSH_PRIVATE_KEY`: SSH 私钥内容

---

## 部署步骤总结

### 首次部署

1. **准备服务器**
   ```bash
   # 更新系统
   sudo apt update && sudo apt upgrade -y

   # 安装 Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh

   # 安装 Docker Compose
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

2. **上传文件到服务器**
   ```bash
   # 方式一：使用 SCP
   scp -r dist/ user@yourserver:/opt/studyplan/

   # 方式二：使用 Git
   ssh user@yourserver "cd /opt && git clone https://github.com/hdlf7778/study-plan-system.git"
   ```

3. **配置环境**
   ```bash
   ssh user@yourserver
   cd /opt/studyplan
   cp .env.example .env
   # 编辑 .env 文件，设置生产环境变量
   ```

4. **启动服务**
   ```bash
   ssh user@yourserver
   cd /opt/studyplan
   docker-compose -f docker-compose.prod.yml up -d
   ```

5. **配置 SSL**
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

6. **验证部署**
   ```bash
   # 检查服务状态
   docker-compose ps

   # 检查健康端点
   curl https://yourdomain.com/api/health
   curl https://yourdomain.com/
   ```

### 日常维护

1. **查看日志**
   ```bash
   docker-compose logs -f --tail=100
   ```

2. **备份数据**
   ```bash
   /opt/studyplan/scripts/backup.sh
   ```

3. **更新部署**
   ```bash
   # 拉取最新代码
   git pull

   # 重新构建并启动
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

---

## 性能优化建议

1. **数据库优化**
   - 配置 PostgreSQL 连接池
   - 为常用查询添加索引
   - 定期运行 VACUUM 和 ANALYZE

2. **缓存策略**
   - 启用 Redis 缓存频繁查询的数据
   - 使用 Nginx 静态文件缓存
   - 配置浏览器缓存头

3. **资源限制**
   ```yaml
   # 在 docker-compose.prod.yml 中设置资源限制
   services:
     backend:
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 2G
   ```

---

## 故障排查

### 问题：服务无法启动
```bash
# 查看日志
docker-compose logs

# 检查端口占用
netstat -tuln | grep -E ':80|:443|:8000'

# 检查磁盘空间
df -h
```

### 问题：数据库连接失败
```bash
# 检查数据库容器状态
docker ps | grep postgres

# 测试数据库连接
docker exec -it studyplan_postgres_prod psql -U studyplan_prod -d study_plan_prod
```

### 问题：SSL 证书错误
```bash
# 检查证书过期日期
sudo certbot certificates

# 强制续期
sudo certbot renew --force
```

---

## 联系方式

如有任何问题，请通过以下方式联系：
- GitHub Issues: https://github.com/hdlf7778/study-plan-system/issues
- Email: admin@yourdomain.com
