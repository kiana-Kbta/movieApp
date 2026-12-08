# Watch Companion

A TV-show companion app. Keep a watchlist of the shows you're watching, and ask questions about a show
("who did X in season 1?") that are answered **only from episode summaries**, with
the episodes it used cited.

## Features

- **Accounts**: register and log in with JWT authentication
- **Watchlist**: add shows with your score, last season/episode watched, and a comment
- **Q&A about a show (RAG)**:
  - Episode summaries are pulled from Wikipedia season pages the first time you ask about a show
  - Hybrid search: BM25 keyword search + sentence embeddings, combined with Reciprocal Rank Fusion
  - Answers come from a local LLM (Ollama, `llama3.2`), which says "I don't know" when the summaries don't contain the answer
  - A small eval set: hybrid search raised the score from 15/20 to 18/20
- **React frontend**: log in, view your watchlist, add shows

## Tech stack

| Part | Tools |
|---|---|
| Backend | FastAPI, SQLAlchemy, PostgreSQL (Docker), JWT auth |
| Retrieval | ChromaDB, sentence-transformers (`all-MiniLM-L6-v2`), rank-bm25 |
| LLM | Ollama, runs locally and is free |
| Frontend | React + TypeScript + Vite |

## Running it locally

You need Python, Node.js, Docker and [Ollama](https://ollama.com).

**1. Settings.** Copy `.env.example` to `.env` and fill in your own values.
`DATABASE_URL` must use the same user and password as `POSTGRES_USER` and `POSTGRES_PASSWORD`:

```
DATABASE_URL=postgresql://<POSTGRES_USER>:<POSTGRES_PASSWORD>@localhost:5432/watch_companion
```

**2. Database.**

```bash
docker compose up -d
```

**3. LLM.**

```bash
ollama pull llama3.2
```

**4. Backend.**

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at http://localhost:8000, and you can try it at http://localhost:8000/docs.
The first start is slow because the embedding model loads.

**5. Frontend.**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## API overview

| Method | Path | What it does |
|---|---|---|
| POST | `/register` | Create an account |
| POST | `/login` | Get a JWT token |
| GET / PATCH / DELETE | `/profile` | View, update or delete your account |
| GET | `/watchlist` | Your shows with progress and score |
| POST | `/series` | Add a show, or update it if it's already on your list |
| POST | `/ask` | Ask a question about a show |

## Status

Work in progress.
