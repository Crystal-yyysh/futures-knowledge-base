# 部署指南（前后端分离）

## 架构

- **前端**: Vercel（Next.js）
- **后端**: Render（Python FastAPI + PostgreSQL）

---

## 第一步：后端部署到 Render

### 1. 创建GitHub仓库
把整个 `futures-knowledge-base` 文件夹推送到的GitHub

### 2. 注册Render
访问 https://render.com，注册账户

### 3. 创建PostgreSQL
- Dashboard → New → PostgreSQL
- 选择免费计划
- 记下 `Internal Database URL`（格式 `postgres://...`）

### 4. 创建Python服务
- Dashboard → New → Web Service
- 连接到你的GitHub仓库
- 选择 `futures-knowledge-base/backend` 作为根目录
- 配置：
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- 环境变量：
  - `DATABASE_URL`: 填入上一步的PostgreSQL URL
  - `SECRET_KEY`: 填入一个随机字符串

### 5. 等待部署完成
- 记下后端URL（格式 `https://xxx.onrender.com`）

---

## 第二步：前端部署到 Vercel

### 1. 注册Vercel
访问 https://vercel.com，注册账户

### 2. 导入项目
- New Project → Import Git Repository
- 选择 `futures-knowledge-base/frontend` 目录

### 3. 配置环境变量
- Environment Variables:
  - `NEXT_PUBLIC_API_URL`: 填入后端URL + `/api/v1`
  - 例如：`https://your-backend.onrender.com/api/v1`

### 4. 部署
- Deploy！

---

## 测试

部署完成后访问 Vercel 给的 URL 即可使用。

默认账户：
- 管理员: `admin` / `admin123`
- 普通成员: `member` / `member123`

---

## 注意事项

1. **免费额度**：
   - Render免费PostgreSQL会在90天后过期，需要续期
   - Render免费Web服务有750小时/月的额度

2. **唤醒**：
   - 免费服务 inactivity 15分钟后会休眠，首次访问可能需要等待30秒启动

3. **HTTPS**：
   - Vercel和Render都自动提供HTTPS