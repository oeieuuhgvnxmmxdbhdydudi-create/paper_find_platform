# PaperFinder 部署指南

本文档介绍 PaperFinder 项目的整体架构、功能特性以及多种部署方式，包括本地开发环境运行和生产环境部署。

## 1. 项目概述

PaperFinder 是一个学术论文搜索平台，能够跨多个学术数据库搜索论文，提供去重、摘要生成等功能。该项目采用前后端分离架构，前端使用 Next.js 构建，后端使用 FastAPI 实现。

### 1.1 核心功能

- **多源聚合搜索**: 整合 arXiv、Semantic Scholar、OpenAlex、CORE 等多个学术数据库
- **智能去重**: 基于 DOI 和标题相似度算法对搜索结果进行去重处理
- **论文摘要**: 提供 AI 驱动的论文摘要生成功能
- **PDF 下载**: 支持直接下载开放获取的论文 PDF
- **导出功能**: 支持将搜索结果导出为 Markdown 和 BibTeX 格式
- **收藏功能**: 用户可以收藏感兴趣的论文

### 1.2 技术架构

```
┌─────────────────┐    HTTP    ┌────────────────┐
│   Frontend      │ ──────────▶│   Backend      │
│   (Next.js)     │            │   (FastAPI)    │
└─────────────────┘            └────────────────┘
                                          │
                   ┌──────────────────────┼──────────────────────┐
                   ▼                      ▼                      ▼
             ┌──────────┐           ┌────────────┐         ┌──────────┐
             │ arXiv    │           │ OpenAlex   │         │ CORE     │
             └──────────┘           └────────────┘         └──────────┘
                   ▲                      ▲                      ▲
                   └──────────────────────┼──────────────────────┘
                                          ▼
                              ┌─────────────────────┐
                              │ Semantic Scholar    │
                              └─────────────────────┘
```

### 1.3 目录结构

```
.
├── backend/                         # FastAPI 后端服务
│   ├── models/                      # 数据模型定义
│   ├── services/                    # 各种服务实现（数据源适配器、摘要服务等）
│   ├── utils/                       # 工具类
│   ├── app.py                       # 主应用入口
│   └── requirements.txt             # Python 依赖
├── frontend/                        # Next.js 前端应用
│   ├── src/
│   │   ├── components/              # React 组件
│   │   └── pages/                   # 页面组件
│   ├── package.json                 # Node.js 依赖
│   └── next.config.js               # Next.js 配置
└── deploy/                          # 部署相关配置
    └── nginx/
```

## 2. 开发环境运行

### 2.1 后端服务

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

后端服务将在 `http://127.0.0.1:8000` 启动，可以通过访问 `http://127.0.0.1:8000/api/health` 验证是否正常运行。

### 2.2 前端应用

```bash
cd frontend
npm install
npm run dev -- -p 3000
```

前端应用将在 `http://localhost:3000` 启动，默认会通过相对路径 `/api` 访问后端服务。

如果后端运行在不同端口或主机上，可以通过设置环境变量 `NEXT_PUBLIC_BACKEND_URL` 来指定后端地址：

```bash
echo "NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8000" > .env.local
```

## 3. 生产环境部署

推荐使用 Nginx + Systemd 的方式在 Linux 服务器上部署 PaperFinder。

### 3.1 系统要求

- Ubuntu 20.04+ 或其他 Linux 发行版
- Python 3.8+
- Node.js 14+
- Nginx
- Systemd

### 3.2 安装依赖

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx certbot python3-certbot-nginx nodejs npm
```

### 3.3 获取代码

```bash
sudo mkdir -p /opt/paperfinder
sudo chown -R $USER:$USER /opt/paperfinder
cd /opt/paperfinder
# git clone https://your-repo.git .  # 如果使用 Git
```

### 3.4 配置后端服务

```bash
cd /opt/paperfinder/backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.production.example .env
```

编辑 `.env` 文件配置相关参数：
- `CORS_ALLOWED_ORIGINS`: 设置允许访问后端的域名
- `SEARCH_BATCH_LIMIT`: 设置每次搜索请求的数量上限
- `HF_SUMMARY_ENABLED`: 是否启用 Hugging Face 摘要功能
- `HF_API_TOKEN`: Hugging Face API Token（可选）

### 3.5 配置前端应用

```bash
cd /opt/paperfinder/frontend
npm install
cp .env.production.example .env.production
npm run build
```

如果使用 Nginx 将 `/api` 代理到后端，则 `NEXT_PUBLIC_BACKEND_URL` 可以留空。

### 3.6 配置 Systemd 服务

创建后端服务文件 `/etc/systemd/system/paperfinder-backend.service`：

```ini
[Unit]
Description=PaperFinder Backend (FastAPI)
After=network.target

[Service]
WorkingDirectory=/opt/paperfinder/backend
EnvironmentFile=/opt/paperfinder/backend/.env
ExecStart=/opt/paperfinder/backend/.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
User=www-data
Group=www-data
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

创建前端服务文件 `/etc/systemd/system/paperfinder-frontend.service`：

```ini
[Unit]
Description=PaperFinder Frontend (Next.js)
After=network.target

[Service]
WorkingDirectory=/opt/paperfinder/frontend
Environment=NODE_ENV=production
Environment=PORT=3000
EnvironmentFile=-/opt/paperfinder/frontend/.env.production
ExecStart=/usr/bin/npm run start --prefix /opt/paperfinder/frontend -- -p 3000
Restart=always
User=www-data
Group=www-data
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable paperfinder-backend paperfinder-frontend
sudo systemctl start paperfinder-backend paperfinder-frontend
sudo systemctl status paperfinder-backend paperfinder-frontend
```

### 3.7 配置 Nginx 反向代理

创建 Nginx 配置文件 `/etc/nginx/sites-available/paperfinder.conf`：

```nginx
server {
    listen 80;
    server_name paperfinder.example.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
}

server {
    listen 443 ssl http2;
    server_name paperfinder.example.com;

    ssl_certificate     /etc/letsencrypt/live/paperfinder.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/paperfinder.example.com/privkey.pem;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

启用配置并重启 Nginx：

```bash
sudo ln -s /etc/nginx/sites-available/paperfinder.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3.8 SSL 证书配置

使用 Let's Encrypt 为域名申请 SSL 证书：

```bash
sudo certbot --nginx -d paperfinder.example.com
```

### 3.9 验证部署

```bash
curl http://127.0.0.1:8000/api/health
curl http://127.0.0.1:3000
journalctl -u paperfinder-backend -f
journalctl -u paperfinder-frontend -f
```

访问 `https://paperfinder.example.com` 验证前端应用是否正常工作。

## 4. 故障排除

常见问题及解决方案：

- **Network Error**: 确认后端服务正在运行，检查 Nginx 的 `/api` 代理配置是否正确，验证 `NEXT_PUBLIC_BACKEND_URL` 设置是否合理
- **ImportError: attempted relative import beyond top-level package**: 确保 `services/dedupe.py` 中使用正确的导入语句 `from models.schemas import Paper`
- **ValueError: invalid literal for int()**: 检查 `SEARCH_BATCH_LIMIT` 环境变量是否设置为纯数字
- **HuggingFace 调用失败**: 查看后端日志，可适当增大 `HF_SUMMARY_TIMEOUT` 或关闭 `HF_SUMMARY_ENABLED`

## 5. 扩展建议

- 引入 Redis 缓存搜索结果以减少外部 API 压力
- 对外部 API 增加限速和熔断机制
- 接入监控系统（如 journal、Prometheus 等）
- 若有 GPU/CPU 资源，可将 HuggingFace 摘要服务替换为本地模型服务

---
如需 Docker 或 Kubernetes 部署方案，可在现有方案基础上进行调整。