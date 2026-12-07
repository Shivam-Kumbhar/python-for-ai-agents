# Python for AI Agents

A clean, hands-on collaborative reference repository covering core Python patterns for Applied AI Engineering — from vector databases and LangGraph RAG pipelines to FastAPI, MCP, PostgreSQL migrations, and task queues.

---

## Repository Structure (Topic-Wise)

### 1. RAG & Vector Databases (`rag/`)
- `test_chromadb.py` — Basic ChromaDB `PersistentClient`, querying, and distance/similarity scoring
- `meta.py` — Metadata filtering (`filter={"topic": ...}`, `filter={"year": ...}`) with explicit document IDs
- `basic-rag.py` — Minimal 2-node LangGraph `StateGraph` (`retrieve -> generate`) wired to ChromaDB, text splitting (`RecursiveCharacterTextSplitter`), and local LM Studio / OpenAI-compatible endpoints
- `requirements.txt` — Core dependencies (`chromadb`, `langchain-chroma`, `langchain-openai`, `langchain-text-splitters`, `langgraph`, `pydantic`, `python-dotenv`)

### 2. Model Context Protocol (`MCP/`)
- `server.py` — Custom MCP server implementation
- `client-server.py` & `client-sse.py` — MCP client connections (stdio and SSE)
- `ARCHITECTURE.md` & `MASTER_PROMPT.md` — Architecture notes and design references

### 3. Production APIs (`FastApi/`)
- `app/main.py` — FastAPI application practice and endpoint patterns

### 4. Database Migrations & SQL (`alembic/` & `celery/`)
- `alembic/` — Alembic migration scripts (`alembic.ini`, `sweet/env.py`, `sweet/versions/`) with Docker Compose setup
- `celery/create-table-template.sql` — PostgreSQL DDL/DML practice queries
- `celery/main.py` & `celery/docker-compose.yml` — Background task queue setup

### 5. Python & Data Foundations (`py-for-ai/`)
- `getdata.py`, `sales-analysis/` — Python scripting, CSV/JSON/Excel data processing, and API/chart exercises

---

## Quick Start (For Contributors)

1. **Clone and enter the RAG module:**
   ```bash
   git clone https://github.com/Shivam-Kumbhar/python-for-ai-agents.git
   cd python-for-ai-agents/rag
   ```

2. **Create environment & install dependencies with `uv`:**
   ```bash
   uv venv
   source .venv/bin/activate        # Fish: source .venv/bin/activate.fish
   uv pip install -r requirements.txt
   ```

3. **Create `rag/.env` (ignored by Git):**
   ```env
   BASE_URL=http://127.0.0.1:1234/v1
   OPEN_AI_API_KEY=lm-studio
   MODEL=your-local-chat-model
   EMBEDDING_MODEL=your-local-embedding-model
   ```
   *(Works with LM Studio locally or any OpenAI-compatible endpoint.)*

4. **Run the RAG scripts:**
   ```bash
   uv run python test_chromadb.py   # Raw ChromaDB similarity search
   uv run python meta.py            # Metadata filtering
   uv run python basic-rag.py       # LangGraph RAG pipeline (requires LM Studio running)
   ```

---

## Git Workflow Notes
- Always `git pull origin main` before starting work.
- Never commit `.env`, `.venv/`, or local `chroma_*_db/` folders (already blocked by `.gitignore`).
- Update `requirements.txt` if you add new packages (`uv pip freeze > requirements.txt` or add manually).
