import os
from typing import TypedDict
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langgraph.graph import END, START, StateGraph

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

documents = [
    Document(page_content="ChromaDB is a vector database for storing embeddings."),
    Document(page_content="LangGraph builds stateful AI workflows with nodes and edges."),
    Document(page_content="RAG combines vector retrieval with LLM generation."),
    Document(page_content="LangChain is a framework for building applications with LLMs."),
]
splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)
chunks = splitter.split_documents(documents)

vectorstore = Chroma.from_documents(
    documents=chunks,
    ids=[f"chunk_{i}" for i in range(len(chunks))],
    embedding=embeddings_model,
    persist_directory="./chroma_rag_db",
)


class RAGState(TypedDict):
    question: str
    context: list[str]
    answer: str


def retrieve(state: RAGState) -> dict[str, list[str]]:
    retrieved_documents = vectorstore.similarity_search(state["question"], k=3)
    return {"context": [document.page_content for document in retrieved_documents]}


def generate(state: RAGState) -> dict[str, str]:
    context = "\n".join(state["context"])
    prompt = (
        "Answer using only this context. If it does not contain the answer, then tell i dont have the answer and  sorry for ur incomvinece"
        f"say you do not know.\n\nContext:\n{context}\n\nQuestion: {state['question']}"
    )
    response = llm.invoke(prompt)
    if not isinstance(response.content, str):
        raise TypeError("Expected the language model to return text.")
    return {"answer": response.content}


builder = StateGraph(RAGState)
builder.add_node("retrieve", retrieve)
builder.add_node("generate", generate)
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "generate")
builder.add_edge("generate", END)

rag_graph = builder.compile()


if __name__ == "__main__":
    question = input("Ask a question: ")
    result = rag_graph.invoke({"question": question})  # type: ignore
    print(f"\nAnswer: {result['answer']}")
