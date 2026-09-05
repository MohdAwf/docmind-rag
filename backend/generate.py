from backend.ingest import tokenize
from backend.store import STORE

REFUSAL = (
    "I don't know — the uploaded documents do not support an answer to that question."
)


def _overlap(a: str, b: str) -> float:
    sa, sb = set(tokenize(a)), set(tokenize(b))
    if not sa:
        return 0.0
    return len(sa & sb) / len(sa)


def answer(question: str, k: int = 4) -> dict:
    hits = STORE.search(question, k=k)
    if not hits or hits[0][1] < 0.02:
        return {"answer": REFUSAL, "sources": [], "mode": "refuse"}
    best, score = hits[0]
    if _overlap(question, best.text) < 0.05 and score < 0.05:
        return {"answer": REFUSAL, "sources": [], "mode": "refuse"}
    sources = [
        {"filename": ch.filename, "page": ch.page, "chunk_id": ch.chunk_id, "score": round(sc, 4)}
        for ch, sc in hits
    ]
    snippet = best.text[:400]
    text = (
        f"(Demo mode — extractive) {snippet}\n\n"
        f"Source: {best.filename}, page {best.page}."
    )
    return {"answer": text, "sources": sources, "mode": "extractive"}
