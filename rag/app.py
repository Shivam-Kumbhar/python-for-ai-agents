import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="documents")

collection.upsert(
    ids=["doc1", "doc2", "doc3"],
    documents=[
        "ChromaDB stores and searches document embeddings.",
        "Python is a programming language.",
        "Similarity search finds text related to a query.",
    ],
)

query = input("Search: ")
score = collection.query(query_texts=[query], n_results=2)
