from backend.generate import REFUSAL, answer
from backend.ingest import chunk_pages
from backend.store import STORE


def test_chunk_keeps_page():
    chunks = chunk_pages("a.pdf", [(3, "alpha " * 40)], size=40, overlap=5)
    assert chunks
    assert all(c.page == 3 for c in chunks)


def test_citation_fields():
    STORE.reset()
    STORE.add(chunk_pages("manual.pdf", [(4, "The emergency valve is painted red and labeled EV-4.")]))
    out = answer("What color is the emergency valve?")
    assert out["sources"]
    assert out["sources"][0]["filename"] == "manual.pdf"
    assert out["sources"][0]["page"] == 4


def test_refusal_out_of_scope():
    STORE.reset()
    STORE.add(chunk_pages("manual.pdf", [(1, "Harbor radios use channel 16 at night.")]))
    out = answer("Who won the 1998 world cup?")
    assert "don't know" in out["answer"].lower() or out["answer"] == REFUSAL
