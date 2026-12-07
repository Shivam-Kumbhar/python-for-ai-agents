# generating the embedding using langchain and openai api

import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
import numpy as np

load_dotenv()

embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL", "text-embedding-nomic-embed-text-v1.5"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPEN_AI_API_KEY"),
    check_embedding_ctx_length=False,
)


def embed():
    sample_text = "Artificial intelligence is transforming the way humans interact with technology."
    embedding_vector = embeddings.embed_query(sample_text)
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




def batch():

if __name__ == "__main__":
    embed()
