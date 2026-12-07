# MASTER PROMPT: Production AI Assistant with Local LLM & MCP

> **How to use this Master Prompt:**  
> Copy and paste this prompt into your AI coding assistant (Antigravity, Cursor, Claude, or ChatGPT) to kick off the development of this project.

---

```markdown
# 🚀 Master Project Prompt: Production AI Assistant Backend (Local Qwen 4B + MCP + PostgreSQL + Docker)

## 🎯 Project Overview & Objective
You are an expert Applied AI Systems Engineer. Your objective is to build a production-grade AI Assistant Backend that integrates:
1. A **FastAPI REST API** acting as the MCP Host and Agent Orchestrator.
2. A **PostgreSQL Database** managing persistent session states, message histories, and tool execution audit logs.
3. A **Locally-Hosted Qwen-4B Model** (served via Ollama or vLLM at `http://localhost:11434/v1`) using standard OpenAI-compatible function calling.
4. A **Custom MCP (Model Context Protocol) Server** exposing practical tools (Docker management, System diagnostics, and Math/Analytics).
5. A **Docker Compose** environment orchestrating all services together.

---

## 🏛️ System Architecture & Pictorial Data Flow

Refer to the block diagram below for the component hierarchy and data flow:

```text
+-----------------------------------------------------------------------------------------------+
|                                  USER / CLIENT (Web / CLI)                                    |
+-----------------------------------------------------------------------------------------------+
                       |                                                   ^
        1. POST /ask   |                                                   |  11. Stream Response
    {session_id, msg}  v                                                   |
+-----------------------------------------------------------------------------------------------+
|                                  FASTAPI BACKEND (MCP Host)                                   |
|                                                                                               |
|  [ API Router ] ──> [ SESSION STATE MANAGER ] <══════> [ PostgreSQL Database ]                |
|                              |                         2. Query/Store conversation history    |
|                              |                            keyed by session_id                 |
|                              v                                                                |
|                  [ CONTEXT BUILDER ] <────────────────── [ MCP Client Session ]               |
|                  - Injects Past History                                  |                    |
|                  - Injects User Prompt                                   | 3. List Tools      |
|                  - Injects Tool Schemas                                  |                    |
|                              |                                           |                    |
|                              v                                           v                    |
|                  [ AGENT ORCHESTRATION LOOP ]                  [ CUSTOM MCP SERVER ]          |
|                     |                  ^                       - Docker Monitor               |
|   4. Initial Prompt |                  | 8. Synthesize         - System Stats                 |
|      + Tools        |                  |    with Result        - Math                         |
|                     v                  |                                 ^                    |
|             +---------------+          |                                 |                    |
|             |  LOCAL LLM    |          +────────── 7. tool_call ─────────+                    |
|             |   (Qwen 4B)   |                       (JSON-RPC via                             |
|             +---------------+                        stdio / SSE)                             |
|              5. Returns: "Call Tool X" ──────────────────────────────────┘                    |
|                                                                                               |
|  9. Once response is complete ➔ Session Manager updates turn history in PostgreSQL (10)       |
+-----------------------------------------------------------------------------------------------+
```

---

## 🛠️ Tech Stack & Constraints

* **Language:** Python 3.11+
* **API Framework:** FastAPI + Pydantic v2 + Uvicorn
* **Database & ORM:** PostgreSQL + SQLAlchemy (Async) + Alembic
* **AI Protocol:** Model Context Protocol (Python SDK: `mcp`)
* **Inference Engine:** Local Qwen 4B (OpenAI client pointing to `http://localhost:11434/v1`, model name: `qwen2.5:3b` or `qwen2.5:7b` / `qwen-4b`)
* **Containerization:** Docker & Docker Compose (`docker-compose.yml`)

### ⚠️ Critical Engineering Constraints:
1. **Local Qwen 4B Model Handling:**
   - Qwen 4B is a compact local model. Tool schemas must be concise, explicit, and strongly typed.
   - Limit active tools to a maximum of 3–4 focused tools to avoid confusing the small model.
   - Always validate tool calls with Pydantic before forwarding them to the MCP server.
2. **Session State Isolation:**
   - Every request to `/ask` MUST accept an optional or existing `session_id`.
   - The Session State Manager must load prior history (up to last 10 messages) to maintain conversational context.
   - After tool execution and response generation, the turn must be committed to PostgreSQL.
3. **MCP Decoupling:**
   - The MCP Server must remain completely stateless.
   - MCP Server and MCP Client communicate cleanly over `stdio` (local subprocess) or `sse` (network on port 8001).

---

## 📁 Repository Structure to Implement

```text
ai-assistant-mcp/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── README.md
├── ARCHITECTURE.md
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Pydantic Settings (.env loader)
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # POST /ask and GET /health
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── orchestrator.py        # Agent loop: Context -> Qwen -> MCP -> Synthesis
│   │   └── session_manager.py     # State management logic
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py            # Async engine & sessionmaker
│   │   └── models.py              # Session, Message, ToolAuditLog models
│   └── mcp_client/
│       ├── __init__.py
│       └── client.py              # Stdio/SSE connection to MCP Server
├── mcp_server/
│   ├── __init__.py
│   ├── server.py                  # Custom MCP Server exposing tools
│   └── tools/
│       ├── __init__.py
│       ├── docker_tools.py        # List/Inspect containers via docker-py
│       ├── system_tools.py        # CPU/RAM/Disk stats via psutil
│       └── math_tools.py          # Arithmetic & expression evaluator
└── tests/
    ├── test_mcp_tools.py
    └── test_agent_api.py
```

---

## 📋 Step-by-Step Implementation Roadmap

### Phase 1: Custom MCP Server
1. Create `mcp_server/server.py` using `mcp.server.mcpserver.MCPServer` (or `FastMCP`).
2. Implement 3 practical tools:
   - `get_system_health()`: Returns CPU %, memory %, and disk usage via `psutil`.
   - `list_docker_containers(all: bool)`: Returns container IDs, names, and statuses.
   - `calculate(expression: str)`: Safely evaluates basic mathematical formulas.
3. Test locally in both `stdio` and `sse` modes.

### Phase 2: PostgreSQL Persistence & Session State
1. Define SQLAlchemy models:
   - `Session`: `id` (UUID/str), `created_at`, `title`.
   - `Message`: `id`, `session_id`, `role` (user/assistant/tool), `content`, `created_at`.
   - `ToolAuditLog`: `id`, `session_id`, `tool_name`, `arguments`, `result`, `latency_ms`.
2. Write `session_manager.py` to retrieve the last N turns for a `session_id` and save new turns.

### Phase 3: Agent Orchestrator & Local Qwen 4B Integration
1. Configure `AsyncOpenAI` client pointing to local Ollama (`http://localhost:11434/v1`).
2. In `orchestrator.py`:
   - Fetch MCP tool definitions (`session.list_tools()`) and convert them into OpenAI tool format.
   - Call Qwen 4B with `tools=tools`.
   - If `tool_calls` returned: invoke tool on MCP server, append tool message to history, call Qwen again for final text.
3. Wire into FastAPI `POST /ask` endpoint.

### Phase 4: Containerization & Docker Compose
1. Write `Dockerfile` for the FastAPI backend and MCP server.
2. Write `docker-compose.yml` defining:
   - `postgres`: image `postgres:16-alpine`, healthcheck, volume persistence.
   - `api`: builds local Dockerfile, links to Postgres and mounts `/var/run/docker.sock` for the Docker tool.
3. Ensure the entire stack runs cleanly with:
   ```bash
   docker compose up --build
   ```

---

## ✅ Verification & Acceptance Criteria
* [ ] Running `curl -X POST http://localhost:8000/ask -d '{"prompt": "Calculate 48 * 2.5"}'` calls the math tool and returns `120`.
* [ ] Running `curl -X POST http://localhost:8000/ask -d '{"prompt": "What is the CPU usage on this host?"}'` invokes the system health tool.
* [ ] Running two consecutive questions with the same `session_id` demonstrates memory recall (e.g., "My name is Sweet" -> "What is my name?").
* [ ] Inspecting PostgreSQL shows all messages and tool execution logs recorded with correct timestamps.
```
