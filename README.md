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
