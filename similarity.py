from embedding import get_embedding
from sentence_transformers.util import cos_sim
def similarity_score(text1,text2):
    embedding1 = get_embedding(text1)
    embedding2  = get_embedding(text2)
    score  = cos_sim(embedding1, embedding2)
    return score.item()
