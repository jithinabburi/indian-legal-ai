# Indian Legal AI

A local AI assistant for Indian law — BNS 2023, BNSS 2023, BSA 2023, Constitution.
Powered by LLaMA 3.2 3B running locally via Ollama.

---

## STEP 1 — Install Python libraries

Open terminal in VS Code (Ctrl + `) and run:

```
pip install -r requirements.txt
```

---

## STEP 2 — Start Ollama (open a separate terminal)

```
ollama run llama3.2:3b
```

Keep this terminal open and running.

---

## STEP 3 — Start the app (in VS Code terminal)

```
uvicorn app:app --reload
```

---

## STEP 4 — Open in browser

Go to:  http://127.0.0.1:8000

That's it! Start asking legal questions.

---

## Project structure

```
indian-legal-ai/
├── app.py               ← Main FastAPI backend
├── requirements.txt     ← Python libraries needed
├── templates/
│   └── index.html       ← Chat UI (frontend)
├── static/
│   ├── style.css        ← Styling
│   └── main.js          ← Chat logic
├── data/
│   └── raw/             ← Put your legal PDFs here later
├── rag/                 ← RAG pipeline (coming soon)
└── ingest/              ← PDF processing scripts (coming soon)
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `pip not found` | Use `pip3` instead |
| Port 8000 busy | Run `uvicorn app:app --reload --port 8001` |
| Ollama not connecting | Make sure `ollama run llama3.2:3b` is running |
| Slow responses | Normal — LLaMA takes 10-30 seconds on CPU |
