# Paper Finding Platform

一个学术论文搜索平台，能够跨多个学术数据库（arXiv、Semantic Scholar、OpenAlex等）搜索论文，并提供去重、摘要生成功能。

## 功能特性

- 多源聚合搜索：整合多个学术数据库
- 智能去重：基于 DOI 和标题相似度算法对搜索结果进行去重处理
- 论文摘要：提供 AI 驱动的论文摘要生成功能
- PDF 下载：支持直接下载开放获取的论文 PDF
- 导出功能：支持将搜索结果导出为 Markdown 和 BibTeX 格式
- 收藏功能：用户可以收藏感兴趣的论文

## 技术架构

- 前端：Next.js + React + TypeScript + Tailwind CSS
- 后端：FastAPI + Python
- 数据源：arXiv、Semantic Scholar、OpenAlex、CORE

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 14+
- npm 或 yarn

### 后端运行

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

### 前端运行

```bash
cd frontend
npm install
npm run dev -- -p 3000
```

访问 `http://localhost:3000` 查看应用。

## 部署

详细部署说明请查看 [DEPLOY_README.md](DEPLOY_README.md) 文件。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## 许可证

[MIT](LICENSE)