# RAG-Based Study Assistant for Parallel and Distributed Computing

**Live app:** https://pdcproject.streamlit.app/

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
| `pdf_export.py`, `fonts/` | PDF download of the chat |
| `evaluate.py`, `questions.csv`, `hard_questions.csv` | Testing |
| `tune.py` | Tuning experiments |

Scanned PDFs contain no extractable text and need OCR first.

## Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io with GitHub and choose **Create app**.
2. Select this repository, branch `main`, main file `app.py`.
3. Under **Advanced settings**, add the secret `GROQ_API_KEY = "your key"`.
4. The repository (or the server) must contain the course files in `data/`.
