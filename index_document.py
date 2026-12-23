from chunking import text_splitter
from embedding import get_embedding
def index_document(document, chunk_size=100, chunk_overlap=20):
    chunks = text_splitter(document, chunk_size, chunk_overlap)
    embedding = [get_embedding(chunk) for chunk in chunks]
    return chunks, embedding

chunks, embedding = index_document("Artificial intelligence is a branch of computer science that aims to create machines that can perform tasks that typically require human intelligence. It encompasses various subfields, including machine learning, natural language processing, computer vision, and robotics. AI has the potential to revolutionize industries, improve efficiency, and enhance decision-making processes. However, it also raises ethical concerns regarding privacy, job displacement, and the potential for biased algorithms. As AI continues to advance, it is crucial to ensure responsible development and deployment to maximize its benefits while minimizing potential risks.", chunk_size=500, chunk_overlap=20)
for i, chunk in enumerate(chunks):
    print(f"Chunk {i+1}: {chunk}")
    print(f"Embedding {i+1}: {embedding[i]}\n")