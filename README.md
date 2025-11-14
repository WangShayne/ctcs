# ctcs
create test cases by AI

## Folder layout

- `/web`: Vue 3 + Element Plus frontend (Vite tooling, TypeScript recommended).
- `/backend`: FastAPI backend (Python 3.11+, uvicorn for local dev).

Keep root-level assets (docs, CI, scripts) minimal and colocate stack-specific files inside the matching folder.

## Frontend stack (Pure Admin Thin)

1. **Template同步**  
   `web/` 目录直接取自 [pure-admin-thin](https://github.com/pure-admin/pure-admin-thin)，保留其预配置的 Vite、Pinia、Element Plus 与多布局能力。模板本身已经包括复杂的构建链路（Tailwind、lint、mock、权限等），无需再手动脚手架。

2. **依赖安装**  
   模板强制使用 `pnpm`，请按照其 `preinstall` 脚本提示：
   ```bash
   cd web
   pnpm install
   pnpm dev
   ```
   若需静态产物，执行 `pnpm build`。

3. **后端代理**  
   `vite.config.ts` 已设置：
   ```ts
   proxy: {
     '/api': {
       target: 'http://127.0.0.1:8000',
       changeOrigin: true,
     },
   }
   ```
   因此所有 `/api` 调用会透传到 FastAPI，继续沿用之前的联调方式。

4. **菜单与页面**  
   - 侧边栏挂载了五个顶级路由（`src/router/modules/{project,model,user,files,rag}.ts`），分别对应「项目管理」「大模型管理」「用户管理」「文件管理」「RAG 数据管理」。
   - `src/views/platform/project/index.vue` 提供项目新增/删除，并展示各类型文档数量（与数据库、RAG 文档仓库联动）。
   - `src/views/platform/model/index.vue` 接入 `/api/ai/providers`，支持编辑基础 URL / API Key 并设置默认 AI。
   - `src/views/platform/rag/index.vue` 提供项目下的文档上传、AI 测试文档生成和类型统计，可直接触发 `/api/projects/{code}/rag/generate-test-doc`。

## Backend stack (FastAPI + RAG-Anything)

1. **Structure overview**
   ```
   backend/
     app/
       api/routes/{health,test_cases,rag,ai_providers,projects}.py
       core/{config.py,data.py}
       db/{session.py,models/project.py}
       models/schemas.py
       services/{rag_service.py,ai_provider_service.py,project_docs_service.py}
     storage/             # 项目文档及索引，已加入 .gitignore
     tests/
   ```
   - Routers live under `app/api/routes` and are composed via `get_api_router()`.
   - Shared settings/data live in `app/core`, the SQLAlchemy layer sits under `app/db`, and long-running logic (RAG、项目文档管理) 在 `app/services`。

2. **Environment + deps**
   ```bash
   cd backend
   uv venv            # create .venv via uv
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```
   `requirements.txt` now includes `raganything>=1.2.8` (per the Context7 docs) so that the backend can drive batch ingestion jobs.

3. **`.env` 配置**
   后端使用 `pydantic-settings` 自动读取 `backend/.env`，其中需要声明数据库与 AI 供应商信息：
   ```bash
   APP_NAME=CTCS API
   BACKEND_CORS_ORIGINS=["http://localhost:5173"]

   DATABASE_URL=mysql+pymysql://ctcs:ctcs@localhost:3306/ctcs
   REDIS_URL=redis://localhost:6379/0
   AI_NAME=DeepSeek-R1
   AI_HOST=https://api.deepseek.com
   AI_API_KEY=replace-with-real-key
   ENABLE_RAG_ANYTHING=false
   ```
   可以复制 `backend/.env.example` 为 `.env`（或 `.env.local`）后再编辑，`Settings` 会暴露 `settings.database_url`、`settings.ai_name` 等属性用于服务内部调用。
   > 当 `ENABLE_RAG_ANYTHING=true` 时会调用 RAG-Anything 对上传文档进行真实处理，默认 `false` 只生成示例测试文档以便本地快速体验。

4. **Application entrypoint** (`backend/app/main.py`)
   ```python
   from fastapi import FastAPI
   from fastapi.middleware.cors import CORSMiddleware

   from app.api.routes import get_api_router
   from app.core.config import settings

   app = FastAPI(title=settings.app_name, version='0.1.0')
   app.add_middleware(
       CORSMiddleware,
       allow_origins=settings.backend_cors_origins,
       allow_credentials=True,
       allow_methods=['*'],
       allow_headers=['*'],
   )
   app.include_router(get_api_router())
   ```
   Each router continues to expose the same surface area, so local URLs remain `/api/health`, `/api/test-cases`, and `/api/rag/process`.

5. **RAG-Anything workflow**  
   `app/services/rag_service.py` wraps `raganything.RAGAnything.process_documents_batch` exactly as described in the Context7 snippet:
   ```python
   rag = RAGAnything()
   result = rag.process_documents_batch(
       file_paths=["doc1.pdf", "doc2.docx"],
       output_dir="./output",
       max_workers=4,
       show_progress=True,
   )
   ```
   The REST surface lives at `POST /api/rag/process` and accepts:
   ```json
   {
     "files": ["/abs/path/doc1.pdf"],
     "output_dir": "./output",
     "max_workers": 4,
     "show_progress": false
   }
   ```
   Successful responses echo a summary:
   ```json
   {
     "summary": {
       "processed": 1,
       "successful_files": ["/abs/path/doc1.pdf"],
       "failed_files": {}
     }
   }
   ```
   If `raganything` is missing (ImportError), the endpoint returns `500` with remediation details. Install system packages like `pandoc`/`wkhtmltopdf` when enabling the PDF conversion backends highlighted in the docs.

6. **Testing**  
   `backend/tests/test_main.py` still exercises the health + test case routers with `TestClient`. Add extra cases as you expose more RAG options.

7. **API contract (current)**  
   - `GET /api/health` → `{"status": "ok"}` readiness probe。  
   - `GET /api/test-cases` → `{"test_cases": [...]}` feed consumed by the Vue client。  
   - `POST /api/rag/process` → summarises a rag-anything batch run。  
   - `GET /api/ai/providers` / `PUT /api/ai/providers/{id}` / `POST /api/ai/providers/{id}/primary` → 大模型供应商管理。  
   - `GET /api/projects` / `POST /api/projects` / `DELETE /api/projects/{code}` → 项目管理（写入数据库）。  
   - `GET /api/projects/{code}/documents` / `POST /api/projects/{code}/documents/upload` → 项目文档列表 + 上传。  
   - `POST /api/projects/{code}/rag/generate-test-doc` → 触发 RAG-Anything（可由 `.env` 开关控制）生成测试文档并回写到项目文档仓库。

## Full-stack run sequence

1. Terminal #1
   ```bash
   cd backend
   uv venv && source .venv/bin/activate
   uv pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
2. Terminal #2
   ```bash
   cd web
   pnpm install
   pnpm dev --host
   ```
   Navigate to `http://localhost:5173` and you will see Element Plus components rendering the `/api/test-cases` payload streamed from FastAPI.

## Doc sources (via Context7 MCP)

- Vue 3 setup and testing guidance — `/vuejs/docs`
- Element Plus installation + auto-import guidance — `/element-plus/element-plus`
- FastAPI structure + settings best practices — `/fastapi/fastapi`
- RAG-Anything quickstart + batch processing — `/hkuds/rag-anything`
- Pure Admin Thin 模板 — https://github.com/pure-admin/pure-admin-thin
