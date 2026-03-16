# Novel Viewer Backend

FastAPI 后端服务，用于小说内容查看系统。

## 功能特性

- **项目管理**: 扫描和索引小说项目
- **文件浏览**: 树形结构展示文件
- **内容读取**: 支持 .md / .txt / .html 文件
- **全文搜索**: 基于 SQLite FTS5
- **ZIP 导出**: 一键打包下载项目
- **自动刷新**: 重新扫描文件索引

## 技术栈

- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- SQLite + FTS5

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境变量

创建 `.env` 文件：

```env
NOVELS_DIR=/data/novels
DATA_DIR=/data/novel-data
DEBUG=false
```

### 运行服务

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Docker 运行

```bash
docker build -t novel-viewer-backend .
docker run -p 8000:8000 -v ~/Novels:/data/novels -v ~/novel-data:/data/novel-data novel-viewer-backend
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/projects` | GET | 获取所有项目列表 |
| `/api/projects/{id}` | GET | 获取项目详情 |
| `/api/projects/{id}/files` | GET | 获取项目文件树 |
| `/api/files/{id}` | GET | 获取文件内容 |
| `/api/files/{id}/info` | GET | 获取文件元信息 |
| `/api/search` | GET | 搜索文件 (?q=keyword&type=content|filename) |
| `/api/export/{project_id}` | GET | 导出项目为 ZIP |
| `/api/export/{project_id}/info` | GET | 获取导出信息 |
| `/api/refresh` | POST | 刷新文件索引 |

## 测试

```bash
pytest tests/ -v
```

## 目录结构

```
backend/
├── app/
│   ├── main.py          # FastAPI 入口
│   ├── config.py        # 配置
│   ├── database.py      # 数据库会话
│   ├── routers/         # API 路由
│   │   ├── projects.py
│   │   ├── files.py
│   │   ├── search.py
│   │   ├── export.py
│   │   └── refresh.py
│   ├── services/        # 业务服务
│   │   └── scanner.py
│   ├── models/          # 数据模型
│   │   └── database.py
│   └── utils/           # 工具函数
│       └── file_utils.py
├── tests/               # 测试文件
├── requirements.txt
├── Dockerfile
└── README.md
```

## 许可证

MIT License