# RAG & Production AI — Topics Covered & Course Notes

Bullet-point reference combining **your implemented scripts** (`/home/sweet/Desktop/pythonai/rag/`) and the **course reference repo** (`pdichone/production-course-main-code`).

---

## Part 1: What You Built & Tested (`/home/sweet/Desktop/pythonai/rag/`)

### 1. Vector Databases & Similarity Search (`test_chromadb.py`, `app.py`)
- **Persistent storage:** `chromadb.PersistentClient(path="./chroma_db")` saves vectors to disk across runs.
- **Adding & upserting:** `collection.add(...)` / `collection.upsert(...)` store text + unique `ids` to prevent duplicate inserts.
- **Querying & scoring:** `collection.query(query_texts=[...], n_results=2)` returns matched texts + distances (`1 / (1 + dist)` converts distance to similarity score).

### 2. Metadata Filtering (`meta.py`)
- **Structured tags:** Attached `metadata={"topic": ..., "year": ..., "source": ...}` to `Document` objects.
- **Deterministic pre-filtering:** `filter={"topic": "database"}` restricts search to matching records before scoring.
- **Idempotent writes:** Explicit `ids=[...]` in `Chroma.from_documents(...)` prevent duplicate rows on re-runs.

### 3. Embeddings & Cosine Math (`embedding.py`)
- **Local OpenAI-compatible client:** Configured `OpenAIEmbeddings` with `BASE_URL`, `OPEN_AI_API_KEY`, `EMBEDDING_MODEL`, and `check_embedding_ctx_length=False` for LM Studio.
- **Batch embedding:** `embed_documents(sample_texts)` embeds multiple chunks in one HTTP call.
- **Manual cosine similarity:** Implemented `np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))` and sorted top-`k` results.

### 4. Text Splitting & Chunking (`text-spiltter.py`, `chucking/semantic-chuck.py`)
- **Recursive splitting:** `RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20, separators=["\n\n", "\n", " ", ""])`.
- **`split_text` vs `split_documents`:** `split_text(str)` → `list[str]`; `split_documents([Document])` → `list[Document]`.
- **Semantic vs Recursive:** Compared `SemanticChunker` (splits at embedding distance jumps) vs `RecursiveCharacterTextSplitter`, then passed retrieved chunks to `ChatOpenAI.invoke(...)`.

### 5. LangGraph Basic RAG (`basic-rag.py`)
- **Stateful workflow:** 2-node `StateGraph` (`START -> retrieve -> generate -> END`) over typed `RAGState` (`question`, `context`, `answer`).
- **Grounded prompting:** Instructed the LLM to answer *only* from retrieved context and say "I don't know" if missing.

### 6. Hybrid Search & RRF (`hybrid-search/hybrid-sample.py`)
- **Vector + Keyword retrieval:** Paired semantic `similarity_search()` with lexical keyword matching (`keyword_search()`).
- **Reciprocal Rank Fusion (RRF):** Combined rankings using `1.0 / (60 + rank)` (or weighted `weight / (60 + rank)`) and returned top-`k` unique documents.

### 7. Token Budgeting (`hybrid-search/cost-optimization.py`)
- **`token_budget` class:** Estimates input + reserved output tokens against a `4096` limit before invoking `ChatOpenAI`.
- **Purpose:** Prevents context-overflow crashes and controls latency/cost.

### 8. Observability (`langsmith-setup.py`)
- **Tracing:** `@traceable` + LangSmith env vars (`LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`) log inputs, outputs, latency, and errors.
- **Modern LLM call:** Uses `llm.invoke(...)` instead of legacy `llm(...)`.

---

## Part 2: Chunking Methods & Smart Chunking Reference

- **Fixed-Size (`CharacterTextSplitter`):** Cuts strictly at `chunk_size` with a single separator (`"\n\n"`); fast, naive, can exceed size if no separator appears.
- **Token-Based (`TokenTextSplitter`):** Splits by exact LLM token count rather than character count so chunks strictly fit model limits.
- **Internal Recursive Fallback (`RecursiveCharacterTextSplitter`):**
  - Tries an ordered list of separators (`["\n\n", "\n", " ", ""]`) from largest to smallest.
  - Only falls back to the next smaller separator (`\n` → space → character) on pieces that still exceed `chunk_size`, keeping paragraphs and sentences intact.
- **Chunk Overlap (`chunk_overlap`):** Repeats the last `N` chars/tokens at the start of the next chunk (~10–20% of `chunk_size`) so facts at boundaries aren't cut in half.
- **Smart / Structure-Aware Chunking:**
  - **Markdown Header Splitting (`MarkdownHeaderTextSplitter`):** Splits on `#`, `##`, `###` and preserves header hierarchy inside `chunk.metadata`.
  - **Language / Code Splitting (`RecursiveCharacterTextSplitter.from_language(Language.PYTHON)`):** Splits cleanly around classes and functions instead of mid-function.
  - **Semantic Chunking (`SemanticChunker`):** Embeds sentences and cuts when cosine distance between adjacent sentences exceeds a threshold (e.g. `percentile=90`). Higher cost; best paired with a max-size recursive fallback.
  - **Parent-Document / Small-to-Big Retrieval (`advanced_rag.py`):** Embeds **small child chunks** (e.g. 400 chars) for sharp vector matching, then fetches the **large parent chunk** (e.g. 2000 chars) for full LLM context.

---

## Part 3: Remaining Course Topics (`pdichone/production-course-main-code`)

- **Document Loaders (`document_loaders.py`):** `TextLoader`, `WebBaseLoader`, `PyPDFLoader`, and `lazy_load()` for memory-efficient streaming of large files.
- **Embeddings Deep Dive (`embeddings_deep.py`):** `embed_query()` vs `embed_documents()` batching, and embedding caching (`LocalFileStore` / `CacheBackedEmbeddings`) to avoid re-paying for identical text.
- **RAG Pipeline Patterns (`rag_pipeline.py`):**
  - RAG with source citations (`demo_rag_with_sources`)
  - Confidence/evidence fallback (`demo_rag_with_fallback`)
  - Structured JSON/Pydantic outputs (`demo_structured_rag`)
- **Advanced Retrieval (`advanced_rag.py`):**
  - **Multi-Query Retriever:** Rewrites one user query into multiple phrasing variants to boost recall.
  - **Contextual Compression:** Filters/compresses retrieved chunks before sending them to the LLM.
  - **Ensemble Hybrid Search:** Combines `BM25Retriever` + vector retriever with weights.
  - **Parent Document Retriever:** Small chunks for search, large chunks for generation.
- **Cost Optimization (`cost_optimization.py`):** `ModelRouter` (cheap model for easy queries, strong model for hard ones), `SemanticCache`, and `TokenBudget`.
- **Monitoring & Testing (`monitoring.py`, `testing_patterns.py`):** JSON structured logging, `MetricsCollector`, mocked unit tests, integration tests, LLM-as-judge evaluators (`correctness`, `helpfulness`), and regression datasets.
