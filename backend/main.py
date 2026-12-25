import json
import uuid
import logging
logger = logging.getLogger("uvicorn.error")
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import DOCS_DIR, MAX_UPLOAD_MB
from services.pdf_loader import load_pdf
from services.text_splitter import split_pages
from services.vector_store import build_index, delete_index
from services.rag_pipeline import answer

app = FastAPI(title="DocuMind")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Msg(BaseModel):
    role: str
    content: str

class AskRequest(BaseModel):
    document_id: str
    question: str
    history: list[Msg] = []

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")
    data = file.file.read()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File larger than {MAX_UPLOAD_MB} MB")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "File is not a valid PDF")

    doc_id = uuid.uuid4().hex   # never trust user filenames for storage paths
    pdf_path = DOCS_DIR / f"{doc_id}.pdf"
    pdf_path.write_bytes(data)
    try:
        pages = load_pdf(str(pdf_path))
        chunks = split_pages(pages, doc_id)
        if not chunks:
            raise HTTPException(422, "No extractable text. Scanned PDFs are not supported yet.")
        build_index(doc_id, chunks)
    except HTTPException:
        pdf_path.unlink(missing_ok=True)
        raise
    except Exception:
        pdf_path.unlink(missing_ok=True)
        raise HTTPException(400, "Could not read this PDF")

    meta = {"id": doc_id, "name": file.filename, "pages": len(pages), "chunks": len(chunks)}
    (DOCS_DIR / f"{doc_id}.json").write_text(json.dumps(meta), encoding="utf-8")
    return meta

@app.get("/documents")
def documents():
    return [json.loads(p.read_text(encoding="utf-8")) for p in DOCS_DIR.glob("*.json")]

@app.post("/ask")
def ask(req: AskRequest):
    if not req.question.strip():
        raise HTTPException(400, "Question is empty")
    try:
        return answer(req.document_id, req.question, [m.model_dump() for m in req.history])
    except ValueError as e:
        raise HTTPException(404, str(e))
    except Exception:
        logger.exception("ask failed")
        raise HTTPException(502, "The language model request failed")

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    if not doc_id.isalnum():   # blocks path tricks like ../
        raise HTTPException(400, "Bad id")
    delete_index(doc_id)
    for ext in (".pdf", ".json"):
        (DOCS_DIR / f"{doc_id}{ext}").unlink(missing_ok=True)
    return {"deleted": doc_id}