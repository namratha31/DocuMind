# DocuMind

Ask questions about a PDF and get answers grounded in it, with page citations.

## How it works
PDF → text per page → overlapping chunks → embeddings (all-MiniLM-L6-v2) → FAISS index
Question → embedding → top-k similar chunks → LLM (Groq) with an "answer only from context" prompt → answer + pages

## Stack
Python, FastAPI, pypdf, Sentence Transformers, FAISS, Groq API, React (Vite)

## Run locally
```bash
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
# create .env with GROQ_API_KEY=... and LLM_MODEL=openai/gpt-oss-20b
cd backend && uvicorn main:app
# in another terminal
cd frontend && npm install && npm run dev
```

## Design decisions
- One FAISS index per document, so answers never leak across PDFs
- Similarity threshold refuses early when nothing relevant is found
- Prompt forbids answers outside the context and ignores instructions inside the document
- Limitations: text PDFs only (no OCR), chat history is kept in the browser

  <img width="1200" height="685" alt="Screenshot (757)" src="https://github.com/user-attachments/assets/fc4b7723-0e82-452c-b044-4619c4700bfb" />
