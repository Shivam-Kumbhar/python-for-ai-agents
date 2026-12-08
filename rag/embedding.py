# generating the embedding using langchain and openai api

import os
from dotenv import load_dotenv
from httpx2 import query
from langchain_openai import OpenAIEmbeddings
import numpy as np

load_dotenv()

embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "text-embedding-nomic-embed-text-v1.5"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),  # type: ignore
    check_embedding_ctx_length=False,
)


def batch_embed():
    sample_texts = [
        "Artificial intelligence is transforming the way humans interact with technology.",
        "Machine learning is a subset of artificial intelligence.",
        "Deep learning is a type of machine learning that uses neural networks.",
    ]
    batch_embedding_vectors = embeddings.embed_documents(sample_texts)
    for i, embedding_vector in enumerate(batch_embedding_vectors):
        embedding_vector_length = len(embedding_vector)
        print(f"Text: {sample_texts[i]}")
        print(f"Length of the embedding vector: {embedding_vector_length}")
        print(f"vector normalized: {np.array(embedding_vector) / embedding_vector_length}")
        print(f"vector norm length: {np.linalg.norm(embedding_vector)}")
        print()

    # print(f"Embedding vector for the sample text: {embedding_vector}")

    embedding_vector_length = len(embedding_vector)
    print(f"Length of the embedding vector: {embedding_vector_length}")
    print(f"vector normalized: {np.array(embedding_vector) / embedding_vector_length}")
    print(f"vector norm length: {np.linalg.norm(embedding_vector)}")


# sample_text = "Artificial intelligence is transforming the way humans interact with technology."
# embedding_vector = embeddings.embed_query(sample_text)
# print(f"Embedding vector for the sample text: {embedding_vector}")

# embedding_vector_length = len(embedding_vector)
# print(f"Length of the embedding vector: {embedding_vector_length}")
# print(f"vector normalized: {embedding_vector / embedding_vector_length}")


# if __name__ == "__main__":
#     batch_embed()


def similarity_search(query: str, documents: list[str], top_k: int = 3) -> list[tuple[str, float]]:
    query_embedding = embeddings.embed_query(query)
    document_embeddings = embeddings.embed_documents(documents)

    # Calculate cosine similarity between the query and each document
    similarities = []
    for doc, doc_embedding in zip(documents, document_embeddings):
        similarity = np.dot(query_embedding, doc_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
        )
        similarities.append((doc, similarity))

    # Sort the documents by similarity in descending order and return the top_k results
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_k]


if __name__ == "__main__":
    # batch_embed()
    similarity_search(
        "What is the role of machine learning in artificial intelligence?",
        [
            "Artificial intelligence is transforming the way humans interact with technology.",
            "Machine learning is a subset of artificial intelligence.",
            "Deep learning is a type of machine learning that uses neural networks.",
        ],
    )
