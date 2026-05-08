# Nyaya Setu — Legal AI Assistant

Private, offline AI assistant for Indian legal work.
Two portals: Vakeel (lawyers) and Nagarik (citizens).
Zero internet. Zero data leak. Runs on your laptop.

---

## Setup — First Time Only

### Step 1 — Install Python
Download Python 3.11 from https://python.org
✔ Check "Add Python to PATH" during install.

### Step 2 — Install Ollama
Download from https://ollama.com and install it.
After installing, open a terminal and run:
```
ollama serve
```
Leave this terminal open. Ollama must be running for the app to work.

### Step 3 — Pull an AI model
In a new terminal, run ONE of these (phi3 is smaller and faster):
```
ollama pull phi3
```
Or if you have more RAM (8 GB+):
```
ollama pull llama3
```
To check what you have: `ollama list`

### Step 4 — Install Python packages
Open a terminal in your Nyaya Setu project folder, then run:
```
pip install -r requirements.txt
```

### Step 5 — Ingest Indian laws (one time only, 15-25 minutes)
Put Indian law PDFs in the `indian_laws_pdf/` folder, then run:
```
python ingest_laws.py
```
You only need to do this once.

---

## Running the App

### Option A — As a website (easiest)
```
streamlit run app.py
```
Then open your browser at: http://localhost:8501

### Option B — As a desktop app (Electron)
Make sure you have Node.js installed (https://nodejs.org), then:
```
npm install
npm start
```
This opens Nyaya Setu as a standalone desktop window.

---

## Changing the AI Model

If you pulled `llama3` instead of `phi3`, set this before running:

**Windows (Command Prompt):**
```
set NYAYA_MODEL=llama3
streamlit run app.py
```

**Mac / Linux:**
```
NYAYA_MODEL=llama3 streamlit run app.py
```

Or just open `llm_engine.py` and change the `MODEL_NAME` line at the top.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: langchain_text_splitters` | Run `pip install -r requirements.txt` again |
| `Connection refused` / model not responding | Make sure `ollama serve` is running in a terminal |
| `model not found` error | Run `ollama pull phi3` or check `ollama list` |
| Electron app shows blank/error screen | Make sure Python is in PATH; run `npm start` from the project folder |
| Nagarik portal says "database not loaded" | Run `python ingest_laws.py` first |

---

## Tech Stack
- Ollama + Phi3 or Llama3 (local LLM, runs on your CPU/GPU)
- ChromaDB (local vector database, stored in `chroma_db/` folder)
- LangChain (RAG pipeline)
- Streamlit (web UI)
- Electron (optional desktop wrapper)

## Disclaimer
For educational purposes only. Not a substitute for a registered advocate.
