from backend.ingest import tokenize
from backend.store import STORE

REFUSAL = (
    "I don't know — the uploaded documents do not support an answer to that question."
)


# Words that appear in any question or document say nothing about whether they match.
COMMON = set(
    "a about all an and any are as at be been but by can could did do does during each every for from had has have how "
    "i if in into is it its many may much must need no not of on or our per shall should so than that the their them "
    "then there these they this to use used uses using was we were what when where which who whom whose why will with "
    "would you your".split()
)
MIN_COVERAGE = 0.5


def _stem(word: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[: -len(end)]
    return word


def _key_words(text: str) -> set[str]:
    return {_stem(w) for w in tokenize(text) if w not in COMMON}


def coverage(question: str, passage: str) -> float:
    """Share of the question's own words that the passage contains."""
    wanted = _key_words(question)
    return len(wanted & _key_words(passage)) / len(wanted) if wanted else 0.0


def answer(question: str, k: int = 4) -> dict:
    hits = STORE.search(question, k=k)
    supported = [(ch, sc) for ch, sc in hits if coverage(question, ch.text) >= MIN_COVERAGE]
    if not supported:
        return {"answer": REFUSAL, "sources": [], "mode": "refuse"}
    best = supported[0][0]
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
