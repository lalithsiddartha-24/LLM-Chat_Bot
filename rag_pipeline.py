from document_loader import load_pdfs_from_directory
from chunking import text_splitter
from embedding import get_embedding
from config import SYSTEM_PROMPT
from llm import get_reply
import chromadb
def index_document(directory_path, chunk_size=1000, chunk_overlap=200):
    loaded_documents = load_pdfs_from_directory(directory_path)
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name="documents")
    for doc in loaded_documents:
        text = doc["text"]
        if not text.strip():
            continue
        chunks = text_splitter(text, chunk_size, chunk_overlap)
        if not chunks:
            continue
        embedding = [get_embedding(chunk).tolist() for chunk in chunks]
        metadata = [{"page_number": doc["page_number"], "file_path": doc["file_path"], "chunk_index": i} for i in range(len(chunks))]
        ids = [f"doc_{doc['file_path']}_{doc['page_number']}_chunk_{i}" for i in range(len(chunks))]
        collection.upsert(documents=chunks, embeddings=embedding, metadatas=metadata, ids=ids)
def query_documents(query, n_results=3):
    client  = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name="documents")
    query_embedding = get_embedding(query).tolist()
    results = collection.query(query_embeddings=[query_embedding], n_results=n_results, include=["documents", "metadatas", "distances"])
    return results
def  generate_response(query,n_results=3):
    results = query_documents(query,n_results)
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]
    filtered_documents = []
    filtered_metadatas = []

    for doc,dis,metadata in zip(documents,distances,metadatas):
        if dis>0.5:
            filtered_documents.append(doc)
            filtered_metadatas.append(metadata)
    if  filtered_documents == []:
        return "there is no Proper infomation about it so i can provide"
    context = "\n".join([f"Document: {doc}\nMetadata: {meta}" for doc, meta in zip(filtered_documents,filtered_metadatas)])
    prompt = f"Context:\n{context}\n\nUser Query: {query}\n\nResponse:"
    response = get_reply([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ])
    return response


if __name__ == "__main__":
    index_document("data")
    print(generate_response("what is python"))

