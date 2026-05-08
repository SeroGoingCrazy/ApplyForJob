# Apply4Job 全栈 Web 应用 — 实施计划

## 背景

现有 Apply4Job 是 Python CLI + Streamlit 工具，使用 CrewAI 多 Agent 编排实现自动求职。现需升级为**交互式全栈 Web 应用**，用户可以：上传简历(PDF)、搜索岗位、查看 JD 并获取简历优化建议、追踪投递状态、LLM 自动读取邮件更新状态。

**核心转变**：从全自动流水线 (搜索→优化→投递) 变为 **用户主导、AI 辅助** 的交互式工作流。

---

## 架构总览

```
frontend/ (Next.js + CopilotKit)     backend/ (FastAPI)           src/apply4job/ (现有，不改动)
  │                                      │                            │
  ├─ /resume     ── POST /upload ──→   pdf_parser.py ───→          models/resume.py
  ├─ /jobs       ── POST /search ──→   routers/jobs.py ──→         tools/search_tools.py
  ├─ /jobs/[id]  ── POST /scrape ──→   jd_scraper.py               (新服务)
  ├─ /jobs/[id]  ── POST /suggest ──→  suggestion_engine.py ──→    crews/resume_crew prompts
  ├─ /apps       ── CRUD /apps   ──→   routers/applications.py ──→ tools/db_tools.py
  ├─ /apps       ── POST /email  ──→   email_service.py            (新服务)
  └─ CopilotKit  ── POST /copilot ──→  copilotkit runtime          (封装以上所有)
```

---

## 新增项目结构

```
Apply4Job/
├── backend/
│   ├── server.py                    # FastAPI 入口, CORS, 挂载路由
│   ├── schemas.py                   # 请求/响应模型 (继承现有 Pydantic)
│   ├── routers/
│   │   ├── resume.py                # PDF 上传、简历 CRUD、PDF 下载
│   │   ├── jobs.py                  # 搜索 + JD 爬取
│   │   ├── suggestions.py           # LLM 简历建议
│   │   ├── applications.py          # 投递记录 CRUD + 状态 + 统计
│   │   ├── email_reader.py          # IMAP 邮件扫描
│   │   └── copilotkit.py            # CopilotKit 运行时
│   └── services/
│       ├── pdf_parser.py            # PDF → Resume YAML (PyMuPDF + LLM)
│       ├── jd_scraper.py            # URL → JD 文本 (httpx + BeautifulSoup)
│       ├── suggestion_engine.py     # JD + 简历 → 结构化建议 (LLM 直调)
│       └── email_service.py         # IMAP 读取 + LLM 状态分类
├── frontend/
│   ├── app/
│   │   ├── layout.tsx               # CopilotKit 全局 Provider
│   │   ├── page.tsx                 # 数据看板 (统计卡片 + 图表)
│   │   ├── resume/page.tsx          # PDF 上传 + 预览 + 编辑
│   │   ├── jobs/page.tsx            # 搜索表单 + 结果网格
│   │   ├── jobs/[id]/page.tsx       # JD 详情 + 建议面板
│   │   ├── applications/page.tsx    # 看板/表格追踪
│   │   └── api/copilotkit/route.ts  # 代理转发到后端
│   ├── components/                  # ResumeUploader, JobCard, SuggestionPanel 等
│   └── lib/
│       ├── api.ts                   # 后端 fetch 封装
│       └── types.ts                 # TS 类型 (镜像 Pydantic 模型)
└── pyproject.toml                   # 新增: fastapi, uvicorn, pymupdf, httpx, bs4, copilotkit
```

---

## API 接口设计

### 简历 `/api/v1/resume`
| 方法 | 路径 | 说明 | 复用 |
|------|------|------|------|
| `POST` | `/upload` | 上传 PDF → PyMuPDF + LLM 解析 → 存为 YAML | `models/resume.py` |
| `GET` | `/{lang}` | 返回简历 JSON | `config_loader.load_resume()` |
| `PUT` | `/{lang}` | 从 JSON 更新简历 YAML | `models/resume.py` |
| `GET` | `/{lang}/pdf` | 渲染并下载 PDF | `resume_renderer.render_to_pdf()` |

### 岗位 `/api/v1/jobs`
| 方法 | 路径 | 说明 | 复用 |
|------|------|------|------|
| `POST` | `/search` | 搜索岗位 | `JobSearchTool._run()` 直接调用 |
| `POST` | `/scrape-jd` | 从 URL 爬取完整 JD | 新服务 (httpx + BS4) |

### 建议 `/api/v1/suggestions`
| 方法 | 路径 | 说明 | 复用 |
|------|------|------|------|
| `POST` | `/generate` | JD + 简历 → 优势/差距/关键词/改写建议 | `analyze_match_task` 提示词 |

### 投递追踪 `/api/v1/applications`
| 方法 | 路径 | 说明 | 复用 |
|------|------|------|------|
| `GET` | `/` | 列出全部 (可选 `?status=` 过滤) | `db_tools._get_conn()` |
| `POST` | `/` | 新增投递记录 | `RecordApplicationTool` 逻辑 |
| `PATCH` | `/{job_id}` | 更新状态/备注 | 新增 SQL |
| `DELETE` | `/{job_id}` | 删除记录 | 新增 SQL |
| `GET` | `/stats` | 按状态聚合统计 | 新增 SQL |

### 邮件 `/api/v1/email`
| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/connect` | 测试 IMAP 连接 |
| `POST` | `/scan` | 扫描收件箱 → 返回建议状态更新 |
| `POST` | `/apply-updates` | 确认后写入 DB |

### CopilotKit `/api/v1/copilotkit`
| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/` | CopilotKit 运行时 (actions: 搜索、建议、更新状态、扫描邮件) |

---

## 关键实现细节

### PDF 解析 (`backend/services/pdf_parser.py`)
- **库**: `pymupdf` (PyMuPDF) 提取文本
- **流程**: PDF bytes → `fitz.open()` → 纯文本 → LLM 结构化提示 → YAML → 用 `Resume` Pydantic 模型验证 → 保存到 `data/resume_{lang}.yaml`
- **复用**: 现有 `Resume`, `ResumeSection`, `ResumeItem` 模型 (`src/apply4job/models/resume.py`)

### JD 爬取 (`backend/services/jd_scraper.py`)
- **库**: `httpx` + `beautifulsoup4` (主要), `selenium` (JS 渲染页面备用)
- **站点适配**: LinkedIn (`div.description__text`), Indeed (`div#jobDescriptionText`), 通用 (最大 `<main>/<article>` 文本块)
- **输出**: `{title, company, requirements[], full_description}`

### 建议引擎 (`backend/services/suggestion_engine.py`)
- **复用** `src/apply4job/crews/resume_crew/config/tasks.yaml` 中 `analyze_match_task` 提示词
- **直接 LLM 调用** (通过 `litellm` 或 `openai` SDK, 使用 `get_model()`)，不启动 CrewAI Crew
- **结构化 JSON 输出**: `{strengths[], gaps[], keywords[], rewrites[{section, before, after}], ats_tips[]}`

### 邮件服务 (`backend/services/email_service.py`)
- **库**: Python 标准库 `imaplib` + `email`
- **流程**: IMAP 连接 → 搜索含 HR 关键词的近期邮件 → 用公司名与 `applications` 表交叉匹配 → LLM 分类状态 (interview/rejected/offer) → 返回建议更新 → 用户确认后写入
- **安全**: IMAP 凭据仅存于会话，不持久化

### CopilotKit 集成
- **后端**: `copilotkit` Python SDK, 注册 actions 封装各服务函数
- **前端**: `@copilotkit/react-core` + `@copilotkit/react-ui`, `<CopilotSidebar>`, `useCopilotReadable()` 提供上下文
- **代理**: `frontend/app/api/copilotkit/route.ts` 转发到后端 (避免 CORS)

---

## 分阶段实施

### Phase 1: 基础搭建 ✅ 后端 + 前端脚手架
- [x] `pyproject.toml` 新增依赖: `fastapi`, `uvicorn[standard]`, `python-multipart`, `pymupdf`, `httpx`, `beautifulsoup4`
- [x] 创建 `backend/server.py` (FastAPI 应用, CORS, 健康检查)
- [x] 创建 `backend/routers/resume.py` — `GET /resume/{lang}` (封装 `load_resume()`)
- [x] 创建 `backend/routers/applications.py` — 完整 CRUD (封装 `db_tools.py`)
- [x] `npx create-next-app@latest --typescript --tailwind --app` 脚手架前端
- [x] 创建 `frontend/lib/types.ts` + `frontend/lib/api.ts`
- [x] 构建 Dashboard 页面 + Applications 页面 (表格 + 状态下拉)
- **验证**: `curl localhost:8000/api/v1/resume/en` 返回 JSON; 前端看板渲染正常

### Phase 2: PDF 简历上传 ✅
- [x] 创建 `backend/services/pdf_parser.py` (PyMuPDF + LLM 解析)
- [x] 创建 `POST /resume/upload` 接口
- [x] 构建 `frontend/app/resume/page.tsx` 拖拽上传 (`react-dropzone`)
- [x] 简历预览组件 + 手动修正表单
- [x] `GET /resume/{lang}/pdf` 下载接口
- **验证**: 上传测试 PDF → YAML 结构与原简历一致

### Phase 3: 岗位搜索 + JD 爬取 ✅
- [x] 创建 `backend/routers/jobs.py` — 直接调用 `jobspy.scrape_jobs()`, 返回结构化 `Job` 对象
- [x] 创建 `backend/services/jd_scraper.py`
- [x] 构建 `frontend/app/jobs/page.tsx` (搜索表单 + 结果网格)
- [x] 构建 `frontend/app/jobs/[id]/page.tsx` (JD 详情)
- **验证**: 搜索 "Python Engineer, San Francisco" → 结果渲染; 点击岗位 → JD 爬取展示

### Phase 4: LLM 简历优化建议
- [ ] 创建 `backend/services/suggestion_engine.py` — 提取 `analyze_match_task` 提示词, 直接调 LLM
- [ ] 创建 `POST /suggestions/generate` 接口
- [ ] 构建 `SuggestionPanel` 组件 (可折叠: 优势/差距/关键词/改写建议)
- [ ] JD 与简历并排对比，高亮差距
- **验证**: 点击"获取建议" → 结构化建议正确渲染

### Phase 5: 投递追踪看板 ✅
- [x] 数据库重构: migration 系统 + `jobs` 表 + `applications` 扩展 (`board_order`, `updated_at`)
- [x] FastAPI Depends 连接管理 + 启动时自动 migration
- [x] 增强 `/applications` 为看板视图 (`@hello-pangea/dnd`)
- [x] 拖拽状态切换 (Applied → Interview → Offer / Rejected)
- [x] 内联编辑备注
- [x] 对接 `PATCH /applications/{job_id}` + `PATCH /applications/reorder`
- [x] Board/Table 视图切换 (localStorage 持久化)
- **验证**: 拖拽卡片 → DB 状态更新

### Phase 6: CopilotKit 集成
- [ ] 后端安装 `copilotkit`, 创建 `backend/routers/copilotkit.py`
- [ ] 注册 actions: `search_jobs`, `get_suggestions`, `update_status`, `scan_emails`
- [ ] 前端安装 `@copilotkit/react-core`, `@copilotkit/react-ui`
- [ ] `layout.tsx` 包裹 `<CopilotKit>`, 添加 `<CopilotSidebar>`
- [ ] `useCopilotReadable()` 提供上下文 (简历、岗位列表、投递统计)
- **验证**: 对话框输入"搜索纽约的 React 岗位" → 结果出现

### Phase 7: 邮件阅读 + 自动状态更新
- [ ] 创建 `backend/services/email_service.py` (IMAP + LLM 分类)
- [ ] 创建 `backend/routers/email_reader.py` 接口
- [ ] 前端"连接邮箱"弹窗 + "扫描邮件"按钮
- [ ] 展示建议更新 + 确认/拒绝 UI
- **验证**: 连接测试邮箱 → 扫描 → 建议更新正确展示

### Phase 8: 数据图表 + 打磨
- [ ] `GET /applications/stats` 接口
- [ ] `DashboardCharts` 组件 (`recharts`: 状态饼图、活动时间线)
- [ ] 响应式设计、加载状态、错误边界、Toast 通知
- **验证**: 看板图表与实际投递数据一致

---

## 关键设计决策

1. **直接调用工具，不启动 Crew**: 后端直接调用 `JobSearchTool._run()`, `_get_conn()`, `load_resume()` 等函数，避免多 Agent 编排的开销。仅建议引擎使用 LLM 调用。

2. **现有代码作为库**: `src/apply4job/` 不做修改，后端通过 import 复用。

3. **SQLite + WAL 模式**: 使用 `aiosqlite` + `PRAGMA journal_mode=WAL` 支持 FastAPI 异步。后期可迁移 PostgreSQL。

4. **简历 YAML 仍为单一真相源**: PDF 上传后解析为 YAML → 保存到 `data/resume_{lang}.yaml`，所有下游操作读 YAML。

---

## 关键复用文件

| 文件 | 复用点 |
|------|--------|
| `src/apply4job/models/resume.py` | PDF 解析器必须输出的结构、前端必须渲染的 schema |
| `src/apply4job/tools/db_tools.py` | `_get_conn()` + 表结构 → 后端 CRUD 路由封装 |
| `src/apply4job/tools/search_tools.py` | `JobSearchTool._run()` → 搜索接口直接调用 |
| `src/apply4job/utils/config_loader.py` | `PROJECT_ROOT`, `DATA_DIR`, `load_resume()`, `get_model()` |
| `src/apply4job/crews/resume_crew/config/tasks.yaml` | `analyze_match_task` 提示词 → 建议引擎复用 |
| `src/apply4job/utils/resume_renderer.py` | `render_to_pdf()` → PDF 下载接口复用 |
