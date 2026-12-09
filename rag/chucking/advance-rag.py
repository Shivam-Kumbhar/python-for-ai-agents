# ========advance   rag system========


# ======== implementing the parent child relationship for the semantic chunks ========

import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

embeddings_model = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),
    check_embedding_ctx_length=False,
)

llm = ChatOpenAI(
    model=os.getenv("MODEL", "local-model"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),
)

sample_docs = [
    Document(
        page_content="""
PostgreSQL is an advanced open-source relational database that supports vector similarity search through the pgvector extension.
By adding a vector column alongside standard relational columns like user_id, document_id, and fiscal_year, engineers can run hybrid queries that combine strict SQL metadata filtering with high-dimensional semantic search.

For large datasets, pgvector supports Hierarchical Navigable Small World (HNSW) and IVFFlat indexes.
HNSW builds a multi-layer proximity graph in memory, allowing approximate nearest neighbor queries in milliseconds even across millions of document chunks.
Unlike pure in-memory vector stores, PostgreSQL provides ACID transactions, row-level security, and foreign key constraints out of the box.

In addition to dense vector cosine distance (<=>), PostgreSQL includes built-in full-text search using tsvector and GIN indexes.
Pairing pgvector cosine similarity with tsvector lexical ranking via Reciprocal Rank Fusion (RRF) fixes the biggest weakness of pure semantic search: exact matches on acronyms, error codes, and financial identifiers.
""".strip(),
        metadata={"source": "postgres_guide.md", "topic": "database"},
    ),
    Document(
        page_content="""
Retrieval-Augmented Generation (RAG) grounds large language model responses in external, verifiable documents rather than relying solely on pre-trained model weights.
A basic RAG pipeline splits documents into chunks, converts each chunk into an embedding vector, stores them in a vector database, and retrieves the top-k most similar chunks for a user question.

However, basic RAG suffers from the chunk-size dilemma: small chunks (200-400 characters) produce sharp, focused embeddings that match specific questions accurately, but they often lack enough surrounding context for the LLM to reason properly.
Large chunks (1500-2000 characters) give the LLM rich context, but their embeddings average too many unrelated ideas together, degrading retrieval precision.

Parent-child chunking (also called small-to-big retrieval) solves this trade-off directly.
During indexing, each large parent chunk is assigned a unique parent_id and split into smaller child chunks that reference that parent_id.
Only the small child chunks are embedded and searched; when a child chunk matches a query, the retriever looks up and returns the full parent chunk to the LLM.
""".strip(),
        metadata={"source": "rag_architecture.md", "topic": "rag"},
    ),
    Document(
        page_content="""
Running AI systems in production requires strict attention to latency, token budgeting, and observability.
Every LLM request consumes tokens across four buckets: system instructions, conversation history, retrieved context chunks, and generated output.
If retrieved chunks exceed the model's context window or budget, the application must stop adding lower-ranked chunks or truncate them before calling the LLM.

Observability tools such as Langfuse and LangSmith record end-to-end traces for every request, capturing the original user query, retrieved chunk IDs, similarity scores, prompt template, latency in milliseconds, and token usage.
Automated evaluation pipelines (such as LLM-as-a-judge or RAGAS) run benchmark questions periodically to measure faithfulness, answer relevance, and retrieval recall, catching regressions before they reach production users.
""".strip(),
        metadata={"source": "production_ai.md", "topic": "observability"},
    ),
]


# ====== creting the parent chunck ===============
def create_parent_chunks(documents, chunk_size=1500, chunk_overlap=100):
    parent_chunks = []
    for doc in documents:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", ","],
        )
        chunks = text_splitter.split_text(doc.page_content)
        for i, chunk in enumerate(chunks):
            parent_chunk = Document(
                page_content=chunk,
                metadata={
                    **doc.metadata,
                    "parent_id": f"{doc.metadata.get('source')}_parent_{i + 1}",
                    "chunk_index": i + 1,
                },
            )
            parent_chunks.append(parent_chunk)
    return parent_chunks


# ============= creting a child chunk ==============
def create_child_chunks(parent_chunks, chunk_size=400, chunk_overlap=100):
    child_chunks = []
    for parent_chunk in parent_chunks:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", ","],
        )
        chunks = text_splitter.split_text(parent_chunk.page_content)
        for i, chunk in enumerate(chunks):
            child_chunk = Document(
                page_content=chunk,
                metadata={
                    **parent_chunk.metadata,
                    "child_id": f"{parent_chunk.metadata.get('parent_id')}_child_{i + 1}",
                    "chunk_index": i + 1,
                },
            )
            child_chunks.append(child_chunk)
    return child_chunks


def retrieve_parent_chunk(child_chunk, parent_chunks):
    parent_id = child_chunk.metadata.get("parent_id")
    for parent_chunk in parent_chunks:
        if parent_chunk.metadata.get("parent_id") == parent_id:
            return parent_chunk
    return None


def retrieve_child_chunks(parent_chunk, child_chunks):
    parent_id = parent_chunk.metadata.get("parent_id")
    return [child_chunk for child_chunk in child_chunks if child_chunk.metadata.get("parent_id") == parent_id]


if __name__ == "__main__":
    parent_chunks = create_parent_chunks(sample_docs)
    for parent_chunk in parent_chunks:
        print(f"Parent Chunk ID: {parent_chunk.metadata['parent_id']}")
        print(f"Chunk Index: {parent_chunk.metadata['chunk_index']}")
        print(f"Content:\n{parent_chunk.page_content}\n{'-' * 40}")

    print("\nCreating child chunks...\n")
    child_chunks = create_child_chunks(parent_chunks)
    for child_chunk in child_chunks:
        print(f"Child Chunk ID: {child_chunk.metadata['child_id']}")
        print(f"Parent Chunk ID: {child_chunk.metadata['parent_id']}")
        print(f"Chunk Index: {child_chunk.metadata['chunk_index']}")
        print(f"Content:\n{child_chunk.page_content}\n{'-' * 40}")

    # === === testing the retririval here  ===
    child_vector_store = Chroma.from_documents(
        documents=child_chunks,
        embedding=embeddings_model,
        collection_name="parent_child_children",
    )

    question = input("Ask a question: ")
    matched_child_chunks = child_vector_store.similarity_search(question, k=3)

    retrieved_parent_chunks = []
    retrieved_parent_ids = set()
    for child_chunk in matched_child_chunks:
        parent_chunk = retrieve_parent_chunk(child_chunk, parent_chunks)
        if parent_chunk is None:
            continue

        parent_id = parent_chunk.metadata["parent_id"]
        if parent_id not in retrieved_parent_ids:
            retrieved_parent_ids.add(parent_id)
            retrieved_parent_chunks.append(parent_chunk)

    if not retrieved_parent_chunks:
        raise ValueError("No matching parent chunks were found for the retrieved children.")

    context = "\n\n".join(chunk.page_content for chunk in retrieved_parent_chunks)
    prompt = (
        "Answer the question using only the context below. "
        "If the context does not contain the answer, say you do not know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    response = llm.invoke(prompt)
    if not isinstance(response.content, str):
        raise TypeError("Expected the language model to return text.")

    print("\nRetrieved parent chunks:")
    for parent_chunk in retrieved_parent_chunks:
        print(f"- {parent_chunk.metadata['parent_id']}")
    print(f"\nAnswer: {response.content}")
