# DeepSeek 聊天页面

2601B 第一周周考技能试题。前端 React，后端 FastAPI，数据库 MySQL，Docker 三容器编排。

## 功能

- 用户注册、登录（JWT + bcrypt 密码哈希）
- SSE 流式对话输出
- 会话管理：会话列表、新建会话、删除会话、重命名会话
- 深度思考：调用 DeepSeek `thinking`，流式渲染 `reasoning_content`
- 联网搜索：启用 `deepseek_web_search` / `deepseek_read_url` 服务端工具，展示来源链接
- Markdown 流式渲染（react-markdown + remark-gfm + 代码高亮）
- 模型切换：DeepSeek-V4.1-Flash 与 DeepSeek-V4-Pro

## 技术栈

| 层 | 选型 |
|---|---|
| 前端 | React 18 + TypeScript + Vite，zustand 状态管理，react-markdown |
| 后端 | FastAPI + SQLAlchemy 2.0 async + httpx |
| 数据库 | MySQL 8（经 `aiomysql` 异步驱动） |
| 认证 | JWT + bcrypt |
| 部署 | Docker + docker compose（frontend / backend / mysql 三容器） |

## 架构要点

后端分四层，`api/` 只做参数校验与鉴权，`services/` 负责编排，`llm/` 与 `db/` 是两个可替换边界：

- **模型可插拔**：`app/llm/base.py` 定义 `ChatProvider` 协议，`deepseek.py` 是首个实现，`registry.py` 登记。`GET /api/models` 从注册表出，前端下拉不硬编码。接入其他模型只需新增一个实现类并注册一行。
- **数据库可插拔**：`app/db/base.py` 用方言注册表按 URL scheme 建引擎，已登记 `mysql+aiomysql` 与 `sqlite+aiosqlite`。接入 PostgreSQL 等只需加一行注册与对应驱动，ORM 模型与查询不变。单测跑 SQLite，生产跑 MySQL，同一套模型两种库。
- **上下文记忆**：消息落库，每次请求把该会话历史拼进 `messages` 数组，超出 `CONTEXT_MAX_MESSAGES` 时保留最近若干轮。深度思考内容单独存 `reasoning_content`，不计入下一轮上下文。
- **前端流式**：用 `fetch` + `ReadableStream` 而非 `EventSource`，因为 `EventSource` 无法携带 `Authorization` 头。

## 启动方式

### Docker（推荐，一条命令拉起三容器）

```bash
cp .env.example .env      # 填入 DEEPSEEK_API_KEY
docker compose up --build
```

浏览器打开 http://localhost:8080

### 本地开发

后端：

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env   # DATABASE_URL 可改为 sqlite+aiosqlite:///./local.db
uvicorn app.main:app --reload --port 8000
```

前端：

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 http://localhost:5173

## 目录结构

```
├─ frontend/          React + TS + Vite
│   ├─ Dockerfile     多阶段构建：node 打包，nginx 托管并反代 /api
│   └─ nginx.conf     关闭代理缓冲，保证容器内仍为逐帧 SSE 流式
├─ backend/           FastAPI
│   ├─ app/api/       路由层
│   ├─ app/services/  编排与上下文记忆
│   ├─ app/llm/       模型供应商抽象与 DeepSeek 实现
│   └─ app/db/        数据库方言注册表、模型、仓储
├─ docs/              规格设计文档、证据截图
├─ plans/             开发计划
└─ docker-compose.yml 编排 frontend / backend / mysql
```

## 分支规范

`main` / `dev` / `feature/*` 三分支模型。

- `main` 不允许修改、提交、推送，变更只能通过 PR 进入
- 所有开发基于 `dev` 新建 `feature/*` 分支，完成后 `--no-ff` 合并回 `dev`
- 功能完成后推送 `dev` 到远程，提交 PR 合并到 `main`
- 远程 `main` 已配置分支保护：禁止删除、禁止强推、合并必须走 PR

## 文档

- `docs/规格设计文档.md` —— 系统模块规划与技术选型
- `plans/开发计划.md` —— 开发计划与任务拆分
- `docs/验收清单.md` —— 逐条对照试卷得分点的证据索引
