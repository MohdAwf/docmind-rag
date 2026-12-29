from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.ingest import chunk_pages, parse_pdf
from backend.generate import answer
from backend.store import STORE

ROOT = Path(__file__).resolve().parents[1]
MAX = 10 * 1024 * 1024


@asynccontextmanager
async def lifespan(_: FastAPI):
    load_sample_docs()  # so the first question works without an upload
    yield


app = FastAPI(title="DocMind", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class AskBody(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)


@app.get("/health")
def health():
    return {"ok": True, "chunks": len(STORE.chunks)}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "PDF only")
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(400, "PDF only")
    data = await file.read()
    if len(data) > MAX:
        raise HTTPException(400, "File exceeds 10MB cap")
    name = Path((file.filename or "").replace("\\", "/")).name  # never a path from the client
    tmp = ROOT / "chroma" / name
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_bytes(data)
    pages = parse_pdf(tmp)
    chunks = chunk_pages(name, pages)
    STORE.add(chunks)
    return {"filename": name, "pages": len(pages), "chunks": len(chunks)}


@app.post("/ask")
def ask(body: AskBody):
    return answer(body.question)


def load_sample_docs() -> int:
    docs = ROOT / "sample_docs"
    n = 0
    if docs.exists():
        STORE.reset()
        for pdf in sorted(docs.glob("*.pdf")):
            STORE.add(chunk_pages(pdf.name, parse_pdf(pdf)))
            n += 1
    return n
