from embedding import get_embedding
from sentence_transformers.util import cos_sim
from similarity import similarity_score
documents = [
    "I am learning Python",
    "I built a chatbot using Groq",
    "I enjoy playing cricket",
    "Artificial intelligence is interesting",
    "I am preparing for coding interviews"
]
document_embeddings  = [get_embedding(doc) for doc in documents]
def sematic_search(query,docuements,document_embeddings,k =3):
    query_embedding = get_embedding(query)
    scores = [cos_sim(query_embedding, doc_embedding).item() for doc_embedding in document_embeddings]
    sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    sorted_documents = [documents[i] for i in sorted_indices]
    return sorted_documents[:k]
while True:
    query  = input("\nEnter your query (or type 'exit' to quit): ")
    if query.lower() == 'exit':
        break
    top_k_results = sematic_search(query,documents,document_embeddings,k=3)
    print("\nTop 3 results:")
    for i,result in enumerate(top_k_results, start=1):
        print(f"{i}. {result}")
    
