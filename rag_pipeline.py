from pathlib import Path

import chromadb

from chunking import text_splitter
from config import SYSTEM_PROMPT
from document_loader import load_pdfs_from_directory
from embedding import get_embedding
from llm import get_reply

NO_DOCUMENTS_RESPONSE = "The answer is not available in the provided documents."


def _get_collection():
    database_path = Path(__file__).resolve().parent / "chroma_db"
    client = chromadb.PersistentClient(path=str(database_path))
    return client.get_or_create_collection(name="documents")


def index_document(directory_path, chunk_size=1000, chunk_overlap=200):
    loaded_documents = load_pdfs_from_directory(directory_path)
    collection = _get_collection()

    for doc in loaded_documents:
        text = doc["text"]
        if not text.strip():
            continue

        chunks = text_splitter(text, chunk_size, chunk_overlap)
        if not chunks:
            continue

        embeddings = [get_embedding(chunk).tolist() for chunk in chunks]
        metadatas = [
            {
                "page_number": doc["page_number"],
                "file_path": doc["file_path"],
                "chunk_index": chunk_index,
            }
            for chunk_index in range(len(chunks))
        ]
        ids = [
            f"doc_{doc['file_path']}_{doc['page_number']}_chunk_{chunk_index}"
            for chunk_index in range(len(chunks))
        ]
        collection.upsert(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )


def query_documents(query, n_results=3):
    if not query.strip():
        raise ValueError("query cannot be empty")
    if n_results <= 0:
        raise ValueError("n_results must be greater than zero")

    collection = _get_collection()
    query_embedding = get_embedding(query).tolist()
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas"],
    )


def generate_response(query, n_results=3):
    results = query_documents(query, n_results)
    document_groups = results.get("documents")
    metadata_groups = results.get("metadatas")
    if not document_groups or not metadata_groups or not document_groups[0]:
        return NO_DOCUMENTS_RESPONSE

    documents = document_groups[0]
    metadatas = metadata_groups[0]

    # Chroma ranks L2 results from closest to farthest; avoid reversing that order with a cutoff.
    context = "\n\n".join(
        f"[Source {source_number}]\n{document}\nSource details: {metadata}"
        for source_number, (document, metadata) in enumerate(
            zip(documents, metadatas), start=1
        )
    )
    prompt = f"Context:\n{context}\n\nUser Query: {query}\n\nResponse:"
    return get_reply([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ])


if __name__ == "__main__":
    data_directory = Path(__file__).resolve().parent / "data"
    index_document(data_directory)
    print(generate_response("Why it is very popular"))
