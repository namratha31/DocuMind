from config import CHUNK_SIZE, CHUNK_OVERLAP

def split_pages(pages, doc_id):
    chunks = []
    step = CHUNK_SIZE - CHUNK_OVERLAP
    for p in pages:
        text = " ".join(p["text"].split())  # collapse messy whitespace
        for start in range(0, len(text), step):
            piece = text[start:start + CHUNK_SIZE].strip()
            if len(piece) > 50:
                chunks.append({"text": piece, "page": p["page"], "document_id": doc_id})
    return chunks