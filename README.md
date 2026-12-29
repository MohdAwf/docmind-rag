# DocMind

Ask questions about your PDFs. Every answer names its file and page, and the app says so when the documents do not contain the answer.

![DocMind answering a question with the source file and page](docs/screenshot.png)

## How it works

```mermaid
flowchart LR
  P[PDF] --> X[Text with page numbers] --> C[Chunks of 800, overlap 150]
  C --> S[(TF-IDF index)]
  Q[Question] --> S --> K[Top 4 chunks] --> E{Do they support an answer?}
  E -- yes --> A[Answer with file and page]
  E -- no --> N[I don't know]
```

## Results

`python -m eval.run_eval` runs 15 questions with a known correct page.

| Metric | Value |
|---|---|
| Correct page found in the top 4 | 0.93 |
| Word overlap with the expected answer (token F1) | 0.25 |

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
- The three sample PDFs were written for this test set.
- One collection, no accounts.

**Built with:** Python, FastAPI, Streamlit, pypdf, pytest, Docker

By [Mohamed Awf Bobber](https://github.com/MohdAwf)
