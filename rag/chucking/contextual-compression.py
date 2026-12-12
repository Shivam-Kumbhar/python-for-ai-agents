# -======= performing the contextual compression =======-

import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()
load_dotenv()

embeddings_model = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),  # type: ignore
    check_embedding_ctx_length=False,
)

llm = ChatOpenAI(
    model=os.getenv("MODEL", "local-model"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),  # type: ignore
)

# Noisy documents: 1 useful fact buried inside unrelated filler sentences
noisy_docs = [
    Document(
        page_content=(
            "The office kitchen was repainted blue last Tuesday and the coffee machine was upgraded. "
            "PostgreSQL supports vector similarity search using the pgvector extension and HNSW indexes. "
            "Parking on the third floor is closed every Friday evening for maintenance."
        ),
        metadata={"source": "mixed_notes_1.txt"},
    ),
    Document(
        page_content=(
            "Remember to submit travel receipts before the end of the quarter. "
            "In pgvector, the <=> operator computes cosine distance between two embedding vectors. "
            "The annual company picnic is scheduled for next month near the lake."
        ),
        metadata={"source": "mixed_notes_2.txt"},
    ),
    Document(
        page_content=(
            "Monday standup moved to 10:30 AM due to the building fire drill. "
            "Lunch vouchers expire on Friday and cannot be rolled over to next month. "
            "Always lock your workstation before leaving your desk."
        ),
        metadata={"source": "mixed_notes_3.txt"},
    ),
]


# =========== creting the contextual compression retriever ===========


# ==== creting the chroma vector store retriever for the noisy documents ====

"""invoke the embedding model to create a vector store retriever for the noisy documents"""
embedding_retriever = Chroma.from_documents(
    documents=noisy_docs,
    ids=[f"noisy_{i}" for i in range(len(noisy_docs))],
    embedding=embeddings_model,
    persist_directory=os.getenv("PERSIST_DIRECTORY", "chroma_noisy_db"),
    collection_name="noisy_docs",
).as_retriever(search_kwargs={"k": 2})


# ========== compressing retrieved context with LLM ========
def compress_docs(query: str, docs: list[Document]) -> tuple[str, str]:
    """Extract only sentences relevant to the query from retrieved documents."""
    raw = "\n\n".join(doc.page_content for doc in docs)
    prompt = (
        "Extract ONLY the exact sentences from the text below that help answer the question. "
        "Ignore all unrelated sentences.\n\n"
        f"Question: {query}\n\nText:\n{raw}"
    )
    compressed = str(llm.invoke(prompt).content)
    return raw, compressed


if __name__ == "__main__":
    query = "How does pgvector compute cosine distance?"
    docs = embedding_retriever.invoke(query)
    raw, compressed = compress_docs(query, docs)
    print(f"Raw length: {len(raw)} chars")
    print(f"Compressed length: {len(compressed)} chars\n")
    print(f"Compressed Context:\n{compressed}")
