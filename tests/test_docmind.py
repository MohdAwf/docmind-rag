import pytest
from fastapi.testclient import TestClient

from backend.app import ROOT, app, load_sample_docs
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


@pytest.fixture()
def samples():
    assert load_sample_docs() == 3


@pytest.mark.parametrize(
    "question",
    ["What is the capital of Mars?", "Who won the 1998 world cup?", "What is the CEO salary?", "What is the price of gold?", "How do I bake bread?"],
)
def test_says_it_does_not_know(samples, question):
    out = answer(question)
    assert out["mode"] == "refuse"
    assert out["sources"] == []


def test_answers_what_the_documents_say(samples):
    out = answer("What must deck crew wear in zone A?")
    assert out["mode"] == "extractive"
    assert out["sources"][0] | {"filename": "harbor_safety_manual.pdf", "page": 1} == out["sources"][0]


def test_upload_name_cannot_leave_the_folder():
    pdf = next((ROOT / "sample_docs").glob("*.pdf")).read_bytes()
    with TestClient(app) as client:
        res = client.post("/ingest", files={"file": ("../../escape.pdf", pdf, "application/pdf")})
    assert res.json()["filename"] == "escape.pdf"
    assert not (ROOT.parent / "escape.pdf").exists()
