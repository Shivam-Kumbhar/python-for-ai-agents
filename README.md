# Python for AI Agents

A clean, hands-on reference repository covering core Python patterns for Applied AI Engineering — from vector databases and LangGraph RAG pipelines to FastAPI, MCP, PostgreSQL migrations, and task queues.

---

## Repository Structure (Topic-Wise)

### 1. RAG & Vector Databases (`rag/`)
- `test_chromadb.py` — Basic ChromaDB `PersistentClient`, querying, and cosine/L2 distance scoring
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

## Setup

Each module uses `uv` for isolated virtual environments:

```bash
cd rag
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Create a `.env` file (never committed) with your local LM Studio or OpenAI-compatible endpoint variables (`BASE_URL`, `OPEN_AI_API_KEY`, `MODEL`, `EMBEDDING_MODEL`).
