import chromadb
from embedding import get_embedding
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="documents")
embedding = [get_embedding(doc).tolist() for doc in documents]
metadata = [{"document": doc} for doc in documents]
ids = [f"doc_{i}" for i in range(len(documents))]
collection.add(documents=documents, embeddings=embedding, metadatas=metadata,ids=ids)
query = "What is the best way to learn Python?"
query_embedding = get_embedding(query).tolist()
results = collection.query(query_embeddings = [query_embedding],n_results = 3,include = ["documents","metadatas","distances"])
document = results["documents"][0]
distance = results["distances"][0]
metadata = results["metadatas"][0]
print(f"Query: {query}")
print(f"Top 3 results:")
for i in range(len(document)):
    print(f"{i+1}. Document: {document[i]}")
    print(f"   Metadata: {metadata[i]}")
    print(f"   Distance: {distance[i]}\n")





