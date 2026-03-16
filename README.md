# Novel Review - 小说内容查看系统

一个用于查看和管理小说创作项目文件的 Web 应用系统。

## 功能特性

- 📚 **项目管理** - 以小说项目为单位组织文件
- 🌳 **文件树浏览** - 保留原有文件夹层级结构
- 📖 **Markdown 渲染** - 支持 GFM 语法，自动生成目录导航
- 🔍 **全文搜索** - 中文分词支持（jieba + FTS5）
- 📦 **一键导出** - ZIP 打包下载整个项目
- 🐳 **Docker 部署** - 一键启动前后端服务

## 技术栈

### 后端
- FastAPI (Python 3.11+)
- SQLite + FTS5 全文索引
- jieba 中文分词
- SQLAlchemy (async)

### 前端
- React 18 + TypeScript
- Vite 5
- Ant Design 5
- react-markdown + remark-gfm

### 部署
- Docker + Docker Compose
- Nginx (前端静态文件 + API 代理)

## 快速开始

### 使用 Docker Compose（推荐）

```bash
# 1. 克隆仓库
git clone https://github.com/Zanesong19/Novel_Review.git
cd Novel_Review

# 2. 创建数据目录
mkdir -p ~/Novels ~/novel-data

# 3. 将小说文件放入 ~/Novels 目录

# 4. 启动服务
docker-compose up -d --build

# 5. 访问应用
open http://localhost:3000
```

### 本地开发

**后端**：
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**前端**：
```bash
cd frontend
npm install
npm run dev
```

## 项目结构

```
Novel_Review/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── main.py            # FastAPI 入口
│   │   ├── config.py          # 配置
│   │   ├── routers/           # API 路由
│   │   │   ├── projects.py
│   │   │   ├── files.py
│   │   │   └── search.py
│   │   ├── services/          # 业务逻辑
│   │   │   ├── scanner.py     # 文件扫描
│   │   │   └── exporter.py    # 导出服务
│   │   ├── models/            # 数据模型
│   │   │   └── database.py
│   │   └── utils/             # 工具函数
│   │       └── tokenizer.py   # 中文分词
│   ├── tests/                 # 测试用例
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/        # React 组件
│   │   ├── pages/             # 页面
│   │   ├── hooks/             # 自定义 Hooks
│   │   └── utils/             # 工具函数
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml          # Docker 编排
├── LICENSE
└── README.md
```

## API 文档

启动后端后访问 `http://localhost:8000/docs` 查看完整的 API 文档。

### 主要端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/projects` | GET | 获取所有项目列表 |
| `/api/projects/{id}/files` | GET | 获取项目文件树 |
| `/api/files/{id}` | GET | 获取文件内容 |
| `/api/search` | GET | 搜索文件（支持中文分词） |
| `/api/export/{id}` | GET | 导出项目为 ZIP |
| `/api/refresh` | POST | 刷新文件索引 |

## 配置说明

| 环境变量 | 默认值 | 说明 |
|----------|--------|------|
| `NOVELS_DIR` | `/data/novels` | 小说文件目录 |
| `DATABASE_URL` | `sqlite+aiosqlite:///data/db/novels.db` | 数据库连接 |
| `FRONTEND_PORT` | `3000` | 前端访问端口 |
| `BACKEND_PORT` | `8000` | 后端 API 端口 |

## 中文搜索优化

本系统使用 **jieba + FTS5** 组合实现中文全文搜索：

1. **索引时**：对文件内容进行 jieba 分词，将分词结果存入 FTS5
2. **搜索时**：对查询词进行分词，构建 OR 查询

示例：
```
用户搜索: "崇祯皇帝"
    ↓ jieba 分词
["崇祯", "皇帝"]
    ↓ FTS5 查询
"崇祯" OR "皇帝"
    ↓ 结果
返回包含任一关键词的文件
```

## 开发

### 运行测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm run test
```

### 构建生产版本

```bash
# 后端无需构建
# 前端构建
cd frontend
npm run build
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

---

由 HiClaw AI 团队开发 🦄