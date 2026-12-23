# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库现状（先读这一节）

这是一个**尚未开工的考试项目**：目录下没有任何代码，也还不是 git 仓库。原有两个文件：

- `2601B第一周周考技能试题.docx` — 本次考试的题目与评分标准（内含 3 张截图）
- `开发流程.md` — AI 辅助开发标准流程手册（阶段 0-6、每阶段产物与验收门、每步该用哪个 Skill）

需求、技术栈、分支规范、容器化要求**全部由那份试卷定义**，下面各节是它的提炼。动手前先读完试卷；要改需求先问用户，不要自行假设。

## 要做的东西：DeepSeek 聊天页面（满分 100）

以 vibe coding 的形式从零开发一套 DeepSeek 聊天页面。工作区归属：高艺格（2601B 班）。

**功能需求**

- 用户登录 / 注册
- SSE 流式对话输出
- 会话管理：会话列表、新建会话、删除会话、重命名会话
- 支持「深度思考」和「联网搜索」
- Markdown 流式渲染
- 用户可手动切换 flash 与 v4 Pro 模型

**指定技术栈（硬性，不得替换）**：前端 React 技术栈，后端 FastAPI，数据库 MySQL。

**UI 参考**：`docs/prototypes/ui-reference-deepseek.png`（已从试卷中提取）— 左侧「+ 新建对话」+ 会话列表，左下「余额 / 更换 API Key」，底部输入框带「深度思考」「联网搜索」两个开关和模型下拉。

试卷里另外两张截图（学生列表筛选、新增学生弹窗）属于别的题目示例，**不是本项目需求**，不要照着做。

DeepSeek 开放平台的接口细节（base_url、模型名、流式字段、深度思考/联网搜索参数）**不要凭记忆写**：本机全局规则要求先查 context7 文档。注意试卷截图里的模型名是 `DeepSeek-V4.1-Flash`，而试卷正文要求可切换「flash 和 v4 Pro」，实际命名以官方 API 文档为准。

## 评分构成与硬性规范

**一、开发规范要求（50 分）**

| 要求 | 分值 |
|---|---|
| 前后端分别进行项目初始化与配置：React / FastAPI / MySQL | 5 |
| 产出规格设计文件、计划文档 | 5 |
| 设计合理的 gitflow 并要求 Agent 严格遵守 | 10 |
| 功能开发完毕推送 dev 到远程，再提交 PR 合并到主分支 | 10 |
| 远程仓库 main 分支不允许删除、不允许推送，合并必须走 PR | 5 |
| 项目开发完毕后用 Docker 容器化部署 | 5 |
| 结合 AI 生成前后端对应的 Dockerfile | 5 |
| 用 docker compose 编排前端、后端、数据库三个容器 | 5 |

**二、开发任务（50 分）**：所有功能运行正常无报错无 bug（5）、登录注册（10）、Markdown 流式渲染（5）、深度思考（10）、联网搜索（10）、会话管理（5）、模型切换（5）。

### Git 分支规范 —— Agent 必须严格遵守（共 20 分）

- 分支模型：`main` / `dev` / `feature/*`
- **main 分支不允许修改、提交、推送**。任何情况下都不要切到 main 改代码、commit 或 push。
- 每个 task 都必须**基于 dev 新建对应的 feature 分支**开发，开发完成后合并回 dev。
- 功能开发完毕后：**推送 dev 到远程仓库，然后提交 PR 合并到主分支**。即 main 只能通过 PR 变更。
- 远程仓库要把 main 设为受保护：禁止删除、禁止直接推送、合并必须提交 PR。这需要在托管平台上配置 —— GitHub 可用 `gh api` 设分支保护，其他平台在网页设置里手动配置；仓库建好后主动提醒用户去确认这一项。

## 目录与产物约定（来自 `开发流程.md`）

- 目录骨架：`docs/`、`src/`、`tests/`、`plans/`
- 文档放 `docs/`（`00-立项书` … `06-测试报告`），接口 `docs/api/openapi.yaml`，表结构 `docs/schema.sql`
- 实现计划放 `plans/<功能>.md`
- 原则：每阶段有产物和验收门；先澄清再动手；一切进 git

按该文档自己的「项目规模裁剪建议」，3.5 小时的周考属于「个人小工具」这一档：必做阶段 0 初始化、阶段 2 简化需求、阶段 4 开发（含单测）、阶段 5 冒烟 + E2E；立项书和 HLD 压缩成 README 里的几段话，LLD 只写数据表。不要在考试时间里跑完整六阶段流程。

## 常用命令

以下命令均已实测可用（2026-12-23 回填）。

```bash
# Docker 三容器（推荐）
cp .env.example .env          # 填入 DEEPSEEK_API_KEY
docker compose up --build     # 前端 8080 / 后端 8000 / MySQL 3307
docker compose ps             # 查看三容器状态
docker compose logs -f backend

# 后端本地开发
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端本地开发
cd frontend && npm install && npm run dev      # http://localhost:5173
cd frontend && npm run build                   # 生产构建（含 tsc 类型检查）

# 验证
curl http://localhost:8080/api/health
cd backend && pytest -v
```

compose 的项目名已固定为 `deepseek-chat`（工作目录名为中文，否则 docker compose 无法启动）。

## 本机环境（2026-12-23 实测）

- Node v24.18.0 / npm 11.16.0；全局没装 vite/CRA，脚手架要用 `npx` 或本地安装
- Python 3.13.13，位于 `D:\miniconda3\python.exe`；`py` launcher 报 No installed Pythons，别用 `py`
- Git 2.55.0，全局身份已配置（gaoyige）；**`git init` 默认分支是 `master`，建仓必须 `git init -b main`**
- Docker 29.2.1 已安装，但当前 daemon 没在运行 —— 跑 compose 前要先启动 Docker Desktop
- `gh` CLI 在 `C:\Program Files\GitHub CLI\gh`；PATH 上没有 `mysql` 客户端；`DEEPSEEK_API_KEY` 未设置
- 全局只配置了 context7 一个 MCP server

## Skill 与 MCP 可用性 —— 别去调不存在的

`开发流程.md` 里标注的 `Skill: xxx`，本机实际状态如下。

**已安装，可直接用**：superpowers 插件的 15 个 —— brainstorming、writing-plans、executing-plans、subagent-driven-development、dispatching-parallel-agents、test-driven-development、systematic-debugging、verification-before-completion、requesting-code-review、receiving-code-review、using-git-worktrees、finishing-a-development-branch、writing-skills、using-superpowers、diagnosing-superpowers；内置 init、run、loop、code-review、simplify、security-review、dataviz、claude-api、update-config、keybindings-help，以及自建 skill `context7-mcp`。

**文档引用但本机未安装**（调用会失败，用已安装的替代）：python-project-structure、ask-before-answer、docx、pdf、pptx、xlsx、frontend-design、web-artifacts-builder、webapp-testing、canvas-design、api-design-principles、openapi-spec-generation、auth-implementation-patterns、secrets-management、postgresql-table-design、database-migration、sql-optimization-patterns、fastapi-templates、nodejs-backend-patterns、typescript-advanced-types、java-spring-boot、async-python-patterns、python-type-safety、python-testing-patterns、deployment-pipeline-design、k8s-manifest-generator、mcp-builder、skill-creator（用 writing-skills 代替）。

替代办法：`ask-before-answer` → brainstorming 的逐个提问；`skill-creator` → writing-skills；各技术栈规范 skill 缺失时按 context7 查到的官方文档写。

**MCP**：文档提到的 serena / pycharm / Figma / playwright 都不可用，本机只有 context7。E2E 与浏览器验证需要自己装 Playwright，或交给用户人工验证。

## 试卷自带的考场约束

- 技能题**必须新建项目**，不允许在旧项目上实现（违反者 0 分）—— 本目录就是新项目的根目录，不要在别处建项目。
- 明确允许：AI 生成代码、用 AI 查代码和查报错、查看相关资料、拷贝资料中的示例代码。
- 全程录屏 + 录音，摄像头窗口置于屏幕左上角，录屏不允许暂停（暂停按作弊处理）；桌面须有自己的学院、班级、姓名；试卷与视频文件命名为「学院+班级+姓名+周考/月考」；机试和笔试文档存入 U 盘上交，U 盘中只允许有自己考试的项目 —— 不要把无关项目或临时产物堆进这个目录。
- 试卷第 6 条写「不允许使用编辑器，否则按作弊处理」，而允许条款明确写了「可 AI 生成代码、可以用 AI 查代码、查报错」。这两条的边界如有疑问，先向监考确认，再决定用什么工具写代码。
