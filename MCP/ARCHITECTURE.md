# System Architecture: Production AI Assistant with Local LLM & MCP

This document details the complete end-to-end architecture of the **Production AI Assistant Backend**, combining **FastAPI (MCP Host)**, **PostgreSQL (Session State & Persistence)**, **Local Qwen-4B (Inference Engine)**, and a **Custom MCP Server (Tool Provider)** inside a **Docker Compose** environment.

---

## 1. Visual Architecture Diagram (Mermaid)

```mermaid
flowchart TD
    subgraph ClientLayer["🖥️ Client Layer"]
        UI["User / Web App / Postman\n(Sends: session_id + prompt)"]
    end

    subgraph FastAPIService["⚡ FastAPI Backend (MCP Host)"]
        Router["POST /ask Endpoint"]
        
        subgraph StateManagement["🧠 State & Context Management"]
            SessionManager["Session State Manager\n(Tracks conversation history & turns)"]
            ContextBuilder["Context / Prompt Builder\n(Combines: History + Current Prompt + MCP Tool Schemas)"]
        end

        Orchestrator["Agent Execution Loop"]
        MCPClient["MCP Client Session (mcp.ClientSession)"]
    end

    subgraph Database["💾 Persistence Layer"]
        Postgres[("PostgreSQL Database\n- user_sessions (id, created_at)\n- chat_messages (session_id, role, content)\n- tool_audit_logs (tool_name, args, result)")]
    end

    subgraph LocalInference["🦙 Local Inference Engine"]
        Qwen["Qwen 4B\n(Hosted locally via Ollama / vLLM)\nOpenAI-compatible: /v1/chat/completions"]
    end

    subgraph MCPServerProcess["🔌 Custom MCP Server Process"]
        MCPEndpoint["MCP Server Handler (stdio / SSE)"]
        subgraph Tools["🛠️ Registered Tools"]
            T1["Docker Monitor (docker-py)"]
            T2["System Stats (psutil)"]
            T3["Math / Analytics Engine"]
        end
    end

    %% Workflow Connections
    UI -->|"1. POST /ask {session_id, prompt}"| Router
    Router --> SessionManager

    %% Session State Loop
    SessionManager <-->|"2. Load Chat History for session_id"| Postgres
    SessionManager --> ContextBuilder
    
    MCPClient <-->|"3. List Available Tools"| MCPEndpoint
    MCPClient --> ContextBuilder
    
    ContextBuilder -->|"4. Complete Context (History + Tools + Prompt)"| Orchestrator
    Orchestrator <-->|"5. Tool Call Decision Request"| Qwen
    
    Orchestrator <-->|"6. Execute Tool Request"| MCPClient
    MCPClient <-->|"7. JSON-RPC (call_tool)"| MCPEndpoint
    MCPEndpoint --> T1 & T2 & T3
    
    Orchestrator <-->|"8. Tool Output ➔ Final Synthesis"| Qwen
    
    Orchestrator -->|"9. Commit Turn & State"| SessionManager
    SessionManager -->|"10. Persist Messages & Tool Logs"| Postgres
    
    Orchestrator -->|"11. Stream Response (SSE / JSON)"| UI

    classDef state fill:#0369a1,stroke:#38bdf8,stroke-width:2px,color:#fff;
    classDef db fill:#78350f,stroke:#f59e0b,stroke-width:2px,color:#fff;
    classDef llm fill:#4c1d95,stroke:#8b5cf6,stroke-width:2px,color:#fff;
    classDef tool fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#fff;

    class SessionManager,ContextBuilder state;
    class Postgres db;
    class Qwen llm;
    class Tools,MCPEndpoint tool;
```

---

## 2. Terminal / ASCII Block Diagram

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

## 3. Component Deep Dive

### 1. Client Layer
* Sends standard HTTP `POST` requests to `/ask` with a JSON payload:
  ```json
  {
    "session_id": "usr-session-1234",
    "prompt": "Check if our postgres container is healthy and report memory usage."
  }
  ```
* Supports Server-Sent Events (SSE) streaming for real-time token delivery.

### 2. FastAPI (The MCP Host & Agent Orchestrator)
* **Session State Manager**: Inspects the incoming `session_id`. If existing, queries PostgreSQL for prior turns. Maintains sliding-window memory so context does not exceed Qwen 4B's window.
* **Context Builder**: Formats messages into the standard OpenAI-compatible role structure (`system`, `user`, `assistant`, `tool`). Appends registered tool schemas from the MCP client.
* **Agent Loop**:
  1. Sends context to local Qwen 4B.
  2. If Qwen responds with tool calls, parses arguments.
  3. Dispatches calls to the MCP Server.
  4. Returns tool outputs to Qwen for final human synthesis.
  5. Commits the complete interaction turn (user question, tool call, final response) into PostgreSQL.

### 3. Local Qwen 4B Inference Engine
* Runs on host via **Ollama** or **vLLM** (`http://localhost:11434/v1`).
* Uses function-calling prompts tailored for small, high-efficiency models.
* Cost: **$0.00**, completely private and offline.

### 4. Custom MCP Server Process
* Exposes tools over standard MCP protocol (stdio or SSE).
* **Docker Tool**: Queries `/var/run/docker.sock` to inspect container statuses and logs.
* **System Stats Tool**: Uses `psutil` to inspect host CPU, memory, and disk health.
* **Math / Analytics Tool**: Executes safe numerical operations.

### 5. PostgreSQL Database
* Table `sessions`: Session tracking, user metadata, and timestamps.
* Table `messages`: Individual conversation turns (`role`, `content`, `tokens_used`).
* Table `tool_audit_logs`: Tool execution history, parameters passed, execution duration, and results.

---

## 4. Port & Service Mapping

| Service | Port | Protocol | Description |
| :--- | :--- | :--- | :--- |
| **FastAPI Backend** | `8000` | HTTP / SSE | REST endpoints and agent router |
| **MCP Server (SSE Mode)** | `8001` | HTTP / SSE | Tool provider service |
| **PostgreSQL** | `5432` | TCP / Postgres | Persistent state and chat history |
| **Ollama (Qwen 4B)** | `11434` | HTTP / OpenAI | Local inference endpoint |
