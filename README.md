# RAG-Based Study Assistant for Parallel and Distributed Computing

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env      # then add your Groq API key to .env
```

## Run

1. Put course slides, chapters and notes (PDF, PPTX, DOCX, TXT, MD) in `data/`.
2. `.venv\Scripts\python ingest.py`
3. `.venv\Scripts\python -m streamlit run app.py`

## Evaluate

`.venv\Scripts\python evaluate.py` (add `--answers` to compare with and without RAG).

## Files

| File | Purpose |
|---|---|
| `config.py` | Settings to tune |
| `ingest.py` | Read, chunk and embed documents |
| `rag.py` | Retrieve passages and generate answers |
| `app.py` | Chat interface |
| `evaluate.py`, `questions.csv`, `hard_questions.csv` | Testing |
| `tune.py` | Tuning experiments |

Scanned PDFs contain no extractable text and need OCR first.
