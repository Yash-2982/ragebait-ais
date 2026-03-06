# Ragebait AIs ⚡ (Clean Agreessive arena)

Two LLM debaters (PRO vs CON) battle it out. A Judge Bot scores each round with a strict rubric and returns **validated JSON**.

## Stack
- Backend: Python 3.11+, FastAPI, Pydantic, Uvicorn
- LLM: OpenRouter (OpenAI-compatible API)
- Frontend: React + Vite (cyberpunk arena UI)
- Storage: In-memory (MVP)

---

## 1) Setup

### Backend
```bash
cd backend
python -m venv .venv
# Windows:
# .venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt