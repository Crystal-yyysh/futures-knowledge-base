# 期货与期权综合知识库系统

生产级智能问答平台，支持混合检索（Embedding + BM25 + 结构化字段 + RRF融合）

## 项目概述

本系统是一个基于RAG（检索增强生成）技术的知识库系统，专门用于管理期货与期权相关的业务知识。用户可以通过自然语言提问，AI从知识库中精准检索答案并标注来源。

### 核心功能

- 📤 **Excel文档上传**: 支持批量上传、自动解析Sheet和字段
- 🔍 **混合检索**: Embedding向量 + BM25关键词 + 结构化字段 + RRF融合
- 💬 **智能问答**: 类似ChatGPT的聊天界面，支持多轮对话
- 📚 **来源追溯**: 每个回答标注来源文件、Sheet、单元格、更新时间
- 👥 **权限管理**: 管理员、普通成员、游客三级权限
- 📊 **管理员后台**: 文档管理、历史版本、重建索引

### 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Next.js 15 + TypeScript + TailwindCSS + Shadcn UI |
| 后端 | Python FastAPI + SQLAlchemy |
| 数据库 | PostgreSQL + pgvector |
| 缓存 | Redis |
| 对象存储 | MinIO |
| Embedding | Sentence-Transformers |
| 部署 | Docker + Docker Compose + Nginx |

## 快速开始

### 前置要求

- Docker >= 24.0
- Docker Compose >= 2.20

### 启动步骤

```bash
# 1. 克隆或进入项目目录
cd futures-knowledge-base

# 2. 复制环境变量配置
cp .env.example .env

# 3. 启动所有服务
docker-compose up -d

# 4. 查看服务状态
docker-compose ps

# 5. 访问系统
# 前端: http://localhost
# 后端API: http://localhost:8000
# MinIO控制台: http://localhost:9001 (minioadmin/minioadmin)
```

### 默认账户

```
管理员: admin / admin123
普通成员: member / member123
```

## 项目结构

```
futures-knowledge-base/
├── backend/                    # Python FastAPI后端
│   ├── app/
│   │   ├── api/             # API路由
│   │   ├── core/            # 核心配置
│   │   ├── models/          # 数据库模型
│   │   ├── schemas/         # Pydantic Schema
│   │   └── services/        # 业务服务
│   ├── init.sql             # 数据库初始化
│   └── requirements.txt     # Python依赖
├── frontend/                 # Next.js前端
│   ├── app/
│   │   ├── admin/          # 管理员页面
│   │   ├── chat/           # 聊天页面
│   │   └── lib/            # 工具函数
│   └── package.json
├── docker/                   # Docker配置文件
│   ├── nginx.conf
│   ├── backend.Dockerfile
│   ├── postgres.Dockerfile
│   ├── redis.Dockerfile
│   └── minio.Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## API文档

启动后访问: http://localhost:8000/docs

### 核心接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/auth/register` | POST | 用户注册 |
| `/api/v1/auth/login` | POST | 用户登录 |
| `/api/v1/documents/upload` | POST | 上传文档 |
| `/api/v1/documents` | GET | 文档列表 |
| `/api/v1/knowledge/search` | POST | 知识检索 |
| `/api/v1/chat/message` | POST | 发送消息 |

## 使用示例

### 上传Excel文档

Excel文件应包含以下结构：

```excel
| 品种名称 | 交易代码 | 交易单位 | 最小变动价位 | 保证金比例 | 涨跌停板 |
|----------|----------|----------|--------------|-----------|----------|
| 豆粕     | M        | 10吨/手   | 1元/吨      | 10%       | ±4%      |
| 铁矿石   | I        | 100吨/手 | 0.5元/吨   | 10%       | ±8%      |
```

### 提问示例

- 豆粕保证金是多少？
- 鸡蛋涨跌停板是多少？
- 铁矿石夜盘交易时间？
- 豆粕期权行权方式？
- 哪些品种支持期权？
- 焦煤交割地点有哪些？

## 性能指标

- 知识块数量: 10万以内
- 响应时间: < 3秒
- 并发用户: 100

## 混合检索架构

```
用户查询
    │
    ├── 1. Embedding检索 (向量相似度) ──┐
    │                                 │
    ├── 2. BM25检索 (关键词匹配) ──────┼──> RRF融合 ──> 最终结果
    │                                 │
    └── 3. 结构化字段检索 (精确匹配) ──┘
```

## 许可证

MIT License

## 联系方式

如有问题，请提交Issue或联系管理员。