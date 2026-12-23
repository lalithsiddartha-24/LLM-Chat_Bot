from document_loader import load_pdfs_from_directory
from chunking import text_splitter
from embedding import get_embedding
import chromadb

loaded_documents = load_pdfs_from_directory("data")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="documents")
for doc in loaded_documents:
    text = doc["text"]
    if not text.strip():
        continue
    chunks = text_splitter(text, chunk_size=1000, chunk_overlap=200)
    if not chunks:
        continue
    embedding = [get_embedding(chunk).tolist() for chunk in chunks]
    metadata = [{"page_number": doc["page_number"], "file_path": doc["file_path"], "chunk_index": i} for i in range(len(chunks))]
    ids = [f"doc_{doc['file_path']}_{doc['page_number']}_chunk_{i}" for i in range(len(chunks))]
    collection.upsert(documents=chunks, embeddings=embedding, metadatas=metadata, ids=ids)

query = "What is the best way to learn Python?"
query_embedding = get_embedding(query).tolist()
results = collection.query(query_embeddings=[query_embedding], n_results=3, include=["documents","metadatas","distances"])
document = results["documents"][0]
distance = results["distances"][0]
metadata = results["metadatas"][0]
print(f"Query: {query}")
print(f"Top 3 results:")
for i in range(len(document)):
    print(f"{i+1}. Document: {document[i]}")
    print(f"   Metadata: {metadata[i]}")
    print(f"   Distance: {distance[i]}\n")
