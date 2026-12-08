# here we are performing the hybrid search
# it has both vector (Semantic) and keyword search (BM25)

import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),  # type: ignore
    check_embedding_ctx_length=False,
)

documents = [
    Document(
        page_content="PostgreSQL uses pgvector with HNSW indexes for fast approximate nearest neighbor vector search.",
        metadata={"topic": "database", "source": "postgres_docs"},
    ),
    Document(
        page_content="BM25 is a lexical keyword ranking algorithm that excels at exact matches like error codes CVE-2024-1234 or SKU-991.",
        metadata={"topic": "search", "source": "ir_notes"},
    ),
    Document(
        page_content="Reciprocal Rank Fusion (RRF) merges ranked results from semantic vector search and BM25 keyword search.",
        metadata={"topic": "rag", "source": "rag_notes"},
    ),
    Document(
        page_content="ChromaDB is an open-source vector store supporting metadata filtering and cosine similarity.",
        metadata={"topic": "database", "source": "chroma_docs"},
    ),
    Document(
        page_content="LM Studio serves local GGUF models on port 1234 with an OpenAI-compatible API, running on an NVIDIA RTX 3050.",
        metadata={"topic": "local_llm", "source": "setup_notes"},
    ),
    Document(
        page_content="order 2242 yet to come.",
        metadata={"topic": "order", "source": "order_notes"},
    ),
]
""" creating a vector store with the documents and embeddings """


def create_vector_store(documents: list[Document], embeddings: OpenAIEmbeddings) -> Chroma:
    """creating a vector store with the documents and embeddings"""
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=20)
    texts = text_splitter.split_documents(documents)
    vector_store = Chroma.from_documents(texts, embeddings)
    return vector_store


def check_vector_store(vector_store: Chroma) -> None:
    """checking the vector store"""
    print(f"Number of documents in the vector store: {vector_store._collection.count()}")


""" creating a vector seach function """


def vector_search(vector_store: Chroma, query: str, k: int = 3) -> list[Document]:
    """performing a vector search"""
    results = vector_store.similarity_search(query, k=k)
    return results


""" creating a keyword search function """


def keyword_search(documents: list[Document], query: str, k: int = 3) -> list[Document]:
    """Perform lexical keyword search by counting matching query words."""
    query_words = set(query.lower().split())
    scored = sorted(
        documents,
        key=lambda doc: sum(1 for word in query_words if word in doc.page_content.lower()),
        reverse=True,
    )
    return scored[:k]


"""basic testing of the vector search and keyword search """
querry = "hi whats the bm25"

results_vector = vector_search(create_vector_store(documents, embeddings), querry)
results_keyword = keyword_search(documents, querry)
print(f"Vector Search Results for '{querry}':")
for result in results_vector:
    print(f"- {result.page_content} (Source: {result.metadata['source']})")


""" testing the vector search and keyword search functions """


def test_search_functions(vector_store: Chroma) -> None:
    """testing the vector search and keyword search functions"""
    query1 = "What is rank?"
    query2 = "What is order ?"
    vector_results = vector_search(vector_store, query1)
    keyword_results = keyword_search(documents, query2)

    print(f"Vector Search Results for '{query1}':")
    for result in vector_results:
        print(f"- {result.page_content} (Source: {result.metadata['source']})")

    print(f"\nKeyword Search Results for '{query2}':")
    for result in keyword_results:
        print(f"- {result.page_content} (Source: {result.metadata['source']})")


"""creating the ensemble search function that combines vector and keyword search results"""


def ensemble_search(vector_store: Chroma, query: str, k: int = 3) -> list[Document]:
    """Combine vector and keyword search results using Reciprocal Rank Fusion (RRF)."""
    vector_results = vector_search(vector_store, query, k)
    keyword_results = keyword_search(documents, query, k)

    scores: dict[str, float] = {}
    docs_by_text: dict[str, Document] = {}
    for results in (vector_results, keyword_results):
        for rank, doc in enumerate(results, start=1):
            docs_by_text[doc.page_content] = doc
            scores[doc.page_content] = scores.get(doc.page_content, 0.0) + 1.0 / (60 + rank)

    ranked = sorted(scores, key=lambda text: scores[text], reverse=True)
    return [docs_by_text[text] for text in ranked[:k]]


""" creating the weighted hybrid search function that combines vector and keyword search results with weights """


def weighted_hybrid_search(
    vector_store: Chroma, query: str, k: int = 3, vector_weight: float = 0.7, keyword_weight: float = 0.3
) -> list[Document]:
    """Combine vector and keyword search results with weights."""
    vector_results = vector_search(vector_store, query, k)
    keyword_results = keyword_search(documents, query, k)

    scores: dict[str, float] = {}
    docs_by_text: dict[str, Document] = {}
    for rank, doc in enumerate(vector_results, start=1):
        docs_by_text[doc.page_content] = doc
        scores[doc.page_content] = scores.get(doc.page_content, 0.0) + vector_weight / (60 + rank)

    for rank, doc in enumerate(keyword_results, start=1):
        docs_by_text[doc.page_content] = doc
        scores[doc.page_content] = scores.get(doc.page_content, 0.0) + keyword_weight / (60 + rank)

    ranked = sorted(scores, key=lambda text: scores[text], reverse=True)
    return [docs_by_text[text] for text in ranked[:k]]


if __name__ == "__main__":
    vector_store = create_vector_store(documents, embeddings)
    test_search_functions(vector_store)
    ensemble_results = ensemble_search(vector_store, "What is BM25?", k=3)
    print(f"\nEnsemble Search Results for 'What is BM25?':")
    for result in ensemble_results:
        print(f"- {result.page_content} (Source: {result.metadata['source']})")
    # test_search_functions(vector_store)
