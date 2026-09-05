# DocMind

Upload PDFs, ask questions, get answers grounded in the file with a visible citation (filename + page). If the retrieved chunks do not support the question, the system refuses instead of guessing.

LangChain was skipped on purpose: the differentiator is the evaluation harness, not another wrapper. Chunking, TF-IDF retrieval, and extractive generation are small enough to read in one sitting. Swap the store for Chroma + `all-MiniLM-L6-v2` when you want denser embeddings (better paraphrase recall, extra download + RAM).

Sample PDFs are generated from known text (not scraped books) so the eval set can name gold pages honestly.

## Architecture

```mermaid
flowchart LR
  PDF[PDF upload] --> Parse[pypdf + page numbers]
  Parse --> Chunk[recursive 800 / 150]
  Chunk --> Embed[TF-IDF store]
  Embed --> Retrieve[top-k]
  Retrieve --> Gen[extractive or LLM]
  Gen --> Cite[filename + page]
```

Chunk size 800 / overlap 150 keeps a policy sentence intact without stuffing a whole manual into one vector.

## Eval

From `python -m eval.run_eval` on the 15-question set (see `eval/results.md`):

| Metric | Value |
|---|---|
| n | 15 |
| recall@4 / precision@4 (gold page in top-4) | 0.9333 |
| avg token-F1 vs expected | 0.2452 |

Token-F1 is low because demo answers are extractive quotes, not short gold strings — retrieval is the number that matters here. There is no LLM-as-judge until a key is set.

Running the 15-question set with local TF-IDF costs $0. With OpenAI embeddings + judge later, budget a few cents.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m backend.build_samples
python -m eval.run_eval
uvicorn backend.app:app --reload --port 8100
streamlit run frontend/app.py
```

## Known limitations

- No reranker, single collection, no multi-tenant auth
- TF-IDF misses paraphrases that MiniLM would catch
- Sample PDFs are authored for the harness, not third-party papers
