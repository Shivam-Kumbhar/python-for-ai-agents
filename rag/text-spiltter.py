#
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

sample_text = """
Artificial intelligence is transforming the way humans interact with technology.
Machine learning enables computers to learn from data without being explicitly
programmed. Deep learning uses neural networks to solve complex problems such
as image recognition and natural language processing.

Python is a popular programming language for artificial intelligence because
of its simplicity and extensive library ecosystem. Frameworks such as PyTorch
and TensorFlow help developers build and train machine learning models.

Vector databases store numerical representations of text called embeddings.
ChromaDB is a vector database that supports similarity search and metadata
filtering.

Retrieval-Augmented Generation, commonly known as RAG, combines information
retrieval with large language models to generate context-aware responses.
It retrieves relevant documents before generating an answer.

LangChain is a framework for developing applications powered by language models.
LangGraph extends these capabilities by enabling stateful agent workflows,
conditional execution, and memory management.

LM Studio allows developers to run large language models locally without
depending on cloud-based APIs. FastAPI can be used to expose these AI
applications through REST API endpoints.
"""


def split():
    splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20, separators=["\n\n", "\n", " "])
    # documents = Document(page_content=sample_text)
    chunks = splitter.split_text(sample_text)
    print(chunks)
    print(f"total characters: {len(sample_text)}")
    print(f"total chunks: {len(chunks)}")
    print(f"total characters in chunks: {sum(len(chunk) for chunk in chunks)}")


if __name__ == "__main__":
    split()
