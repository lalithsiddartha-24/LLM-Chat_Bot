
def text_splitter(text,chunk_size,chunk_overlap):
    if  chunk_size <= chunk_overlap and chunk_overlap >= 0 and chunk_size > 0:
        raise ValueError("chunk_size must be greater than chunk_overlap")
    chunks = []
    start = 0
    while start<len(text):
        end  = start + chunk_size
        chunk = text[start:end]
        if end >=len(text):
            break
        chunks.append(chunk)
        start+= chunk_size -chunk_overlap
    return chunks
