# 学习计划生成系统

一个为老师/管理员提供学习计划生成服务的 Web 应用。根据学生的学科方向、每日可用时间段，以及课程库中的直播课、录播课、作业等资源，自动生成个性化的周学习计划表。

## 技术栈

- **后端**: FastAPI + SQLAlchemy 2.0 + PostgreSQL + Redis
- **前端**: Vue 3 + Element Plus + Pinia + Vue Router
- **导出**: openpyxl (Excel), reportlab (PDF)
- **部署**: Docker + Docker Compose

## 快速开始

### 1. 环境准备

确保已安装 Docker 和 Docker Compose。

### 2. 配置环境变量

```bash
cp .env.example .env
```

### 3. 启动服务

```bash
docker-compose up -d
```

服务启动后：
- 前端访问: http://localhost
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 4. 登录系统

默认管理员账号：
- 用户名: `admin`
- 密码: `admin123`

## 使用流程

1. **创建学生** - 添加学生信息，选择学科方向
2. **设置时段** - 为学生设置每日可用时间段
3. **导入课程** - 通过 Excel 批量导入课程（直播课、录播课、作业）
4. **生成计划** - 选择学生和周次，自动生成学习计划
5. **查看编辑** - 查看计划详情，可手动调整
6. **导出计划** - 导出 Excel 或 PDF 格式的学习计划表

## Excel 课程导入模板

| 课程标题 | 类型 | 学科方向 | 时长(分钟) | 直播时间 | 内容描述 |
|----------|------|----------|------------|----------|----------|
| 数学直播课 | live | 数学 | 90 | 2026-02-25 19:00 | 二次函数 |
| 英语录播课 | video | 英语 | 60 | | 语法专项 |
| 编程作业 | homework | 编程 | 120 | | 练习题 |

**说明**:
- 类型: live(直播)/video(录播)/homework(作业)/other(其他)
- 直播时间: 仅直播课需要填写，格式: YYYY-MM-DD HH:mm
- 学科方向: 需与数据库中的方向名称一致

## API 文档

启动后端服务后，访问 http://localhost:8000/docs 查看 Swagger API 文档。

## 项目结构

```
study-plan-system/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI 应用入口
│   │   ├── config.py         # 配置
│   │   ├── database.py       # 数据库连接
│   │   ├── auth.py           # JWT 认证
│   │   ├── models/           # 数据库模型
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── api/              # API 路由
│   │   ├── core/             # 核心工具
│   │   ├── services/         # 业务逻辑
│   │   └── utils/            # 工具函数
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── router/           # 路由配置
│   │   ├── stores/           # Pinia stores
│   │   ├── api/              # API 调用
│   │   ├── views/            # 页面组件
│   │   └── components/       # 通用组件
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 许可证

MIT

---

## 生产环境部署

### 快速部署指南

详细的生产环境部署文档请查看 [PRODUCTION.md](PRODUCTION.md)

### 部署步骤概要

1. **准备服务器**
   - 安装 Docker 和 Docker Compose
   - 购买域名并配置 DNS 解析

2. **配置环境**
   - 复制 .env.example 到 .env.production
   - 设置生产环境变量（数据库密码、密钥等）

3. **上传项目**
   - 将项目上传到服务器
   - 或直接在服务器上克隆 GitHub 仓库

4. **启动服务**
   \`\`\`bash
   chmod +x deploy-prod.sh
   ./deploy-prod.sh start
   \`\`\`

5. **配置 SSL（HTTPS）**
   - 使用 Let's Encrypt 免费证书
   - 或上传商业证书到 nginx/ssl/ 目录

6. **验证部署**
   \`\`\`bash
   curl https://yourdomain.com/health
   curl https://yourdomain.com/api/docs
   \`\`\`

### 生产环境特点

- ✅ PostgreSQL 数据库（生产级）
- ✅ Redis 缓存
- ✅ Nginx 反向代理
- ✅ SSL/HTTPS 加密
- ✅ 自动健康检查
- ✅ 日志记录和监控
- ✅ 数据库自动备份

### 管理命令

\`\`\`bash
# 启动生产服务
./deploy-prod.sh start

# 停止服务
./deploy-prod.sh stop

# 重启服务
./deploy-prod.sh restart

# 查看服务状态
./deploy-prod.sh status

# 查看日志
./deploy-prod.sh logs

# 运行数据库迁移
./deploy-prod.sh migrate
\`\`\`

### 备份和恢复

\`\`\`bash
# 数据库备份
./scripts/backup.sh

# 数据库恢复
./scripts/restore.sh

# 启动监控（每 60 秒检查服务）
./scripts/monitor.sh
\`\`\`

### 安全建议

1. **修改默认密码** - 首次登录后立即修改 admin 密码
2. **使用强密码** - 生产环境密码至少 12 位
3. **配置防火墙** - 只开放必要的端口
4. **启用 SSL** - 使用 HTTPS 保护数据传输
5. **定期更新** - 保持系统和依赖库最新
6. **配置备份** - 启用自动数据库备份

### 故障排查

查看详细的生产环境部署文档：[PRODUCTION.md](PRODUCTION.md)

---

## 相关资源
