# KOL Management System - Backend

基于 FastAPI 的 KOL（网红）管理系统后端 API。

## 功能特性

### 核心功能
- 🔐 **用户认证与授权**：JWT token 认证，基于角色的权限控制
- 📋 **项目管理**：创建和管理营销项目，支持多种项目类型
- 👥 **KOL 管理**：KOL 信息管理，支持多平台账号绑定
- 🏢 **供应商管理**：供应商信息和绩效评估
- 🤖 **AI 分析**：基于规则的 KOL 匹配评分系统（可扩展为真实 AI 模型）
- 📊 **数据提取**：从社交媒体平台抓取 KOL 数据（当前为 mock 实现）

### 技术栈
- **框架**：FastAPI 0.104+
- **数据库**：PostgreSQL 15+ (异步驱动 asyncpg)
- **ORM**：SQLAlchemy 2.0+ (async)
- **迁移**：Alembic
- **认证**：JWT (python-jose)
- **验证**：Pydantic v2
- **密码**：bcrypt (passlib)

## 项目结构

```
backend/
├── alembic/                  # 数据库迁移文件
│   ├── versions/            # 迁移版本
│   └── env.py               # Alembic 环境配置
├── app/
│   ├── api/
│   │   ├── dependencies.py  # 认证依赖
│   │   └── v1/
│   │       ├── __init__.py  # API 路由汇总
│   │       └── endpoints/   # API endpoints
│   │           ├── auth.py          # 认证接口
│   │           ├── projects.py      # 项目管理
│   │           ├── kols.py          # KOL 管理
│   │           ├── suppliers.py     # 供应商管理
│   │           ├── ai_analysis.py   # AI 分析
│   │           └── data_extraction.py # 数据提取
│   ├── core/
│   │   ├── config.py        # 配置管理
│   │   ├── database.py      # 数据库连接
│   │   └── security.py      # 安全工具（密码/JWT）
│   ├── models/              # SQLAlchemy 模型（9张表）
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── kol.py
│   │   ├── platform_account.py
│   │   ├── supplier.py
│   │   ├── project_kol_list.py
│   │   ├── quote.py
│   │   ├── judgment.py
│   │   └── collaboration.py
│   ├── schemas/             # Pydantic 验证模型
│   ├── services/            # 业务逻辑服务
│   │   ├── ai_analysis.py
│   │   └── data_extraction.py
│   └── main.py              # FastAPI 应用入口
├── .env.example             # 环境变量模板
├── alembic.ini              # Alembic 配置
├── requirements.txt         # Python 依赖
└── README.md
```

## 快速开始

### 1. 环境要求

- Python 3.11+
- PostgreSQL 15+
- pip / Poetry

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，修改数据库连接和密钥
```

**重要配置项：**
- `DATABASE_URL`：PostgreSQL 连接字符串
- `SECRET_KEY`：JWT 签名密钥（至少 32 字符，生产环境必须修改）
- `BACKEND_CORS_ORIGINS`：允许的前端域名列表

### 4. 初始化数据库

```bash
# 创建数据库（如果不存在）
psql -U postgres -c "CREATE DATABASE kol_management;"
psql -U postgres -c "CREATE USER kol_admin WITH PASSWORD 'kol_password_2024';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE kol_management TO kol_admin;"

# 运行数据库迁移
alembic upgrade head
```

### 5. 启动开发服务器

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

服务将在 http://localhost:8000 启动

### 6. 访问 API 文档

- **Swagger UI**：http://localhost:8000/docs
- **ReDoc**：http://localhost:8000/redoc

## API 端点概览

### 认证 (`/api/v1/auth`)
- `POST /register` - 注册新用户
- `POST /login` - 用户登录（获取 token）
- `POST /refresh` - 刷新 token
- `GET /me` - 获取当前用户信息

### 项目管理 (`/api/v1/projects`)
- `POST /` - 创建项目（需要 manager 权限）
- `GET /` - 获取项目列表（支持分页和筛选）
- `GET /{project_id}` - 获取项目详情
- `PATCH /{project_id}` - 更新项目
- `DELETE /{project_id}` - 删除项目

### KOL 管理 (`/api/v1/kols`)
- `POST /` - 创建 KOL
- `GET /` - 获取 KOL 列表（支持分页、平台/状态/分类筛选、搜索、粉丝数筛选）
- `GET /{kol_id}` - 获取 KOL 基本信息
- `GET /{kol_id}/detail` - 获取 KOL 详细信息（含统计数据）
- `GET /{kol_id}/stats` - 获取 KOL 统计数据
- `PUT /{kol_id}` - 更新 KOL 信息
- `DELETE /{kol_id}` - 删除 KOL（级联删除关联任务和内容）

#### KOL 列表查询参数
- `page` (默认: 1) - 页码
- `page_size` (默认: 20, 最大: 100) - 每页数量
- `platform` - 按主平台筛选（xiaohongshu/douyin/bilibili/zhihu）
- `status` - 按状态筛选
- `category` - 按分类筛选
- `search` - 按名称或账号搜索
- `min_followers` / `max_followers` - 粉丝数范围筛选
- `sort_by` (默认: created_at) - 排序字段
- `sort_order` (默认: desc) - 排序方向（asc/desc）

#### 数据验证规则
- `name`: 1-100字符，必填
- `primary_platform`: 必填，支持 xiaohongshu/douyin/bilibili/zhihu
- `tags`: 最多20个标签
- `content_style`: review/story/daily/tutorial
- `commercial_degree`: 0-10整数
- `risk_flags`: 最多20个风险标记

### 供应商管理 (`/api/v1/suppliers`)
- `POST /` - 创建供应商
- `GET /` - 获取供应商列表
- `GET /{supplier_id}` - 获取供应商详情
- `PATCH /{supplier_id}` - 更新供应商信息

### AI 分析 (`/api/v1/ai`)
- `POST /analyze` - 分析单个 KOL 与项目的匹配度
- `POST /batch-analyze` - 批量分析多个 KOL

### 数据提取 (`/api/v1/data`)
- `POST /extract/url` - 从 URL 提取 KOL 数据
- `POST /extract/account` - 从账号 ID 提取数据
- `POST /refresh/account` - 刷新现有账号数据

## 数据库迁移

### 创建新迁移

```bash
# 自动生成迁移文件（检测模型变更）
alembic revision --autogenerate -m "描述变更内容"

# 手动创建空白迁移文件
alembic revision -m "描述变更内容"
```

### 应用迁移

```bash
# 升级到最新版本
alembic upgrade head

# 升级到指定版本
alembic upgrade <revision_id>

# 回滚一个版本
alembic downgrade -1
```

### 查看迁移历史

```bash
alembic history
alembic current
```

## 用户角色说明

系统支持 4 种用户角色（在 `UserRole` 枚举中定义）：

1. **admin** - 管理员：完全权限
2. **project_manager** - 项目经理：管理项目、KOL、供应商
3. **team_member** - 团队成员：查看和基本操作
4. **supplier** - 供应商：受限访问

权限检查通过 `require_admin`、`require_manager`、`require_team_member` 依赖实现。

## 开发指南

### 添加新的 API 端点

1. 在 `app/models/` 创建/更新数据模型
2. 在 `app/schemas/` 创建请求/响应验证模型
3. 在 `app/api/v1/endpoints/` 创建 endpoint 文件
4. 在 `app/api/v1/__init__.py` 注册路由
5. 运行 `alembic revision --autogenerate` 生成迁移

### AI 分析集成

当前 `ai_analysis.py` 使用基于规则的评分系统。要集成真实 AI 模型：

1. 安装 AI 库（OpenAI / Anthropic / HuggingFace）
2. 在 `.env` 添加 API keys
3. 修改 `AIAnalysisService.calculate_match_score()` 方法
4. 使用 LLM 分析项目需求和 KOL 特征

### 数据提取集成

当前 `data_extraction.py` 返回 mock 数据。要实现真实抓取：

1. 研究目标平台的数据获取方式：
   - 官方 API（优先）
   - 第三方数据服务
   - 网页爬虫（需遵守平台规则）
2. 实现对应的提取逻辑
3. 添加错误处理和重试机制
4. 考虑反爬虫策略（代理、限流、UA 轮换）

## 生产部署

### 环境变量检查清单

- [ ] 修改 `SECRET_KEY`（使用强随机密钥）
- [ ] 设置 `ENVIRONMENT=production`
- [ ] 设置 `DEBUG=False`
- [ ] 配置生产数据库连接
- [ ] 配置 CORS 允许的前端域名
- [ ] 配置 HTTPS（建议使用 Nginx 反向代理）

### 运行生产服务器

```bash
# 使用 Gunicorn + Uvicorn worker
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### Docker 部署（可选）

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "app.main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

## 测试

```bash
# 安装测试依赖
pip install pytest pytest-asyncio httpx

# 运行测试（待实现）
pytest
```

## 常见问题

### 数据库连接错误

确保 PostgreSQL 服务运行中，检查 `.env` 中的连接字符串是否正确。

### 迁移冲突

如果多人开发导致迁移冲突，需要手动合并迁移文件或重置数据库。

### CORS 错误

在 `.env` 中添加前端域名到 `BACKEND_CORS_ORIGINS`。

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或联系项目维护者。