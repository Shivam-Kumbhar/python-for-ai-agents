# ============semantic chucking =========

import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import OpenAIEmbeddings, embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()


embedding_model = os.getenv("EMBEDDING_MODEL")


sample_text = """
PostgreSQL is a relational database .that supports vector similarity search through the pgvector extension.
It allows developers to store high-dimensional embeddings alongside structured metadata columns.
Using HNSW indexes, pgvector can perform fast approximate nearest neighbor queries over millions of rows.

Retrieval-Augmented Generation (RAG) improves LLM accuracy by fetching relevant context before answering.
Instead of relying solely on pre-trained weights, the model grounds its response in retrieved documents.
Hybrid search combines semantic vector similarity with BM25 lexical matching using Reciprocal Rank Fusion.

Hyprland is a dynamic tiling Wayland compositor built for Linux power users.
Configuration is managed through text files and Lua scripts, allowing custom keybindings and window rules.
Running lightweight Wayland terminals like foot keeps system memory usage low on laptops.

LM Studio lets developers run quantized GGUF language models locally on consumer GPUs.
By exposing an OpenAI-compatible HTTP endpoint on localhost, existing Python SDKs can connect without cloud API keys.
Batching embedding requests reduces HTTP overhead when indexing thousands of document chunks.
"""


# ========lets chunk the text into semantic chunks ========
recursive_splitter = RecursiveCharacterTextSplitter(
    chunk_size=400, chunk_overlap=100, length_function=len, separators=["\n\n", "\n", ".", ","]
)
recursive_chunks = recursive_splitter.split_text(sample_text)
for i, chunk in enumerate(recursive_chunks):
    print(f"Recursive Chunk {i + 1}:\n{chunk}\n{'-' * 40}")


# ========= doing the semantic chucking using the semantic chunker ==========
semantic_chunker = SemanticChunker(
    embeddings=OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("OPEN_AI_API_KEY"),
        check_embedding_ctx_length=False,
    ),
)  # type: ignore
semantic_chunker = SemanticChunker(
    embeddings=OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("OPEN_AI_API_KEY"),
        check_embedding_ctx_length=False,
    ),
    breakpoint_threshold_type="percentile",
    breakpoint_threshold_amount=90,  # Split at 90th percentile dissimilarity
)



semantic_chunks = semantic_chunker.split_text(sample_text)
for i, chunk in enumerate(semantic_chunks):
    print(f"Semantic Chunk {i + 1}:\n{chunk}\n{'-' * 40}")

# NOTE: SemanticChunker needs an OpenAIEmbeddings object (not a model-name string).
# On structured text, RecursiveCharacterTextSplitter is faster, free, and often cleaner.
embeddings_forus=OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("OPEN_AI_API_KEY"),
        check_embedding_ctx_length=False,
    )

semantic_chunker = SemanticChunker(
    embeddings=embeddings_forus,
    breakpoint_threshold_type="percentile",
    # breakpoint_threshold_amount=90,  # Split at 90th percentile dissimilarity
)