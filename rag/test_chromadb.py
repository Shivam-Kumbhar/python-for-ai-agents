import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("my_collection")

collection.add(
    ids=["id1", "id2", "id3"],
    documents=["hi i see u love mme", "hi this is shivam here ", "i hope u are doing well  "],
)


qurrrey = input("ask ur queston: ")

result = collection.query(query_texts=[qurrrey], n_results=2)
for doc, dist in zip(result["documents"][0], result["distances"][0]):
    print(f"Document: {doc}, Distance: {dist}")
