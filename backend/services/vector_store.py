import json
import faiss
from config import INDEX_DIR
from services.embeddings import embed

def build_index(doc_id, chunks):
    vecs = embed([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vecs.shape[1])   # exact search, inner product
    index.add(vecs)
    faiss.write_index(index, str(INDEX_DIR / f"{doc_id}.faiss"))
    (INDEX_DIR / f"{doc_id}.json").write_text(json.dumps(chunks), encoding="utf-8")

def search(doc_id, question, k):
    path = INDEX_DIR / f"{doc_id}.faiss"
    if not path.exists():
        return None
    index = faiss.read_index(str(path))
    chunks = json.loads((INDEX_DIR / f"{doc_id}.json").read_text(encoding="utf-8"))
    scores, ids = index.search(embed([question]), min(k, len(chunks)))
    return [{**chunks[i], "score": float(s)} for s, i in zip(scores[0], ids[0]) if i != -1]

def delete_index(doc_id):
    for ext in (".faiss", ".json"):
        (INDEX_DIR / f"{doc_id}{ext}").unlink(missing_ok=True)