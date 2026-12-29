# DocMind

Ask questions about your PDFs. Every answer names its file and page, and the app says so when the documents do not contain the answer.

![DocMind answering a question with the source file and page](docs/screenshot.png)

## How it works

```mermaid
flowchart LR
  P[PDF] --> X[Text with page numbers] --> C[Chunks of 800, overlap 150]
  C --> S[(TF-IDF index)]
  Q[Question] --> S --> K[Top 4 chunks] --> E{Contains half of the question's key words?}
  E -- yes --> A[Answer with file and page]
  E -- no --> N[I don't know]
```

## Results

`python -m eval.run_eval` runs 15 questions: 14 the sample documents answer, and 1 they do not.

| Metric | Value |
|---|---|
| Correct page in the top 4 | 14 of 14 |
| Says it does not know | 1 of 1 |
| Word overlap with the expected answer (token F1) | 0.31 |

This is a small set written for these documents, so read it as a working check, not a benchmark. The tests add five more questions the documents cannot answer.

Token F1 is low because demo answers are quoted sentences, while the expected answers are a few words. The page score is the one that measures retrieval.

There is no LangChain here on purpose. Chunking, search and scoring are short enough to read in one sitting.

## Run it

```bash
git clone https://github.com/MohdAwf/docmind-rag.git
cd docmind-rag
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m backend.build_samples
pytest
uvicorn backend.app:app --port 8100          # then, in a second terminal:
streamlit run frontend/app.py
```

## Limits

- Search is by words, so it misses questions phrased very differently from the text.
- An off-topic question that shares half its key words with a page would still get an answer.
- The three sample PDFs were written for this test set. They load when the API starts.
- One collection, no accounts.

**Built with:** Python, FastAPI, Streamlit, pypdf, pytest, Docker

## Contact

The code is mine and all rights are reserved ([LICENSE](LICENSE)). Want to use it, or have something like it to build? Open to discuss: mohamedawfofficial@gmail.com

By [Mohamed Awf Bobber](https://mohdawf.github.io)
