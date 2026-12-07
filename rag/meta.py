from langchain_chroma import Chroma
from langchain_core.documents import Document

docs = [
    Document(
        page_content="PostgreSQL supports pgvector for storing and querying vector embeddings.",
        metadata={"topic": "database", "year": 2024, "source": "postgres_docs"},
    ),
    Document(
        page_content="ChromaDB is a lightweight vector database built for AI applications.",
        metadata={"topic": "database", "year": 2025, "source": "chroma_docs"},
    ),
    Document(
        page_content="FastAPI is a high-performance Python web framework with automatic OpenAPI docs.",
        metadata={"topic": "backend", "year": 2024, "source": "fastapi_docs"},
    ),
    Document(
        page_content="Hyprland is a dynamic tiling Wayland compositor for Arch Linux.",
        metadata={"topic": "linux", "year": 2025, "source": "arch_wiki"},
    ),
    Document(
        page_content="Reciprocal Rank Fusion combines vector search and keyword search results.",
        metadata={"topic": "rag", "year": 2025, "source": "rag_notes"},
    ),
]

vectorstore = Chroma.from_documents(
    documents=docs,
    ids=["doc1", "doc2", "doc3", "doc4", "doc5"],
    persist_directory="./chroma_meta_db",
)

# query = input("Ask a question: ")

# print("\n--- Without filter ---")
# for doc, dist in vectorstore.similarity_search_with_score(query, k=3):
#     print(f"[{1 / (1 + dist):.4f}] ({doc.metadata['topic']}) {doc.page_content}")

# print("\n--- With filter: topic == 'database' ---")
# for doc, dist in vectorstore.similarity_search_with_score(query, k=3, filter={"topic": "database"}):
#     print(f"[{1 / (1 + dist):.4f}] ({doc.metadata['topic']}) {doc.page_content}")


query = input("Ask a question: ")
result = vectorstore.similarity_search_with_score(query, k=3, filter={"topic": "database"})
for doc, dist in result:
    print(f"[{1 / (1 + dist):.4f}] ({doc.metadata['topic']}) {doc.page_content}")
