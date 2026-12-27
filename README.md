# Watch Companion

A TV-show companion app. Keep a watchlist, see what other people are watching, and ask
questions about a show. Answers are based on episode summaries, and the app lists the
episodes it searched.

## Features

- **Accounts**: register and log in with JWT authentication, edit your profile
- **Watchlist**: search for a show, pick it, and save your score, progress and a comment
- **Find people**: search users by username and view their watchlist. Watchlists are private unless you make yours public
- **Q&A about a show (RAG)**: ask a question in plain language and get an answer with its source episodes

## How the Q&A works

1. The first time you ask about a show, its episode summaries are downloaded from Wikipedia
2. The summaries are split into small overlapping chunks and stored in ChromaDB with their embeddings
3. Each question runs two searches: BM25 for matching words, embeddings for similar meaning
4. Reciprocal Rank Fusion combines both rankings and keeps the best 3 chunks
5. A local LLM (`llama3.2`) answers from those chunks, and is told to say "I don't know" if the answer isn't there

## Evaluation

I test the Q&A with 20 questions about two shows, including 3 that the summaries can't answer.

| Search | Score |
|---|---|
| Embeddings only | 15/20 |
| Embeddings + BM25 | 18/20 |

Of the 2 failures, one is a search problem (the right episode wasn't found) and one is
an LLM problem (the episode was found, but the model still said "I don't know").

Run it with `python -m pipeline.eval`.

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

Open http://localhost:3000.

## API overview

| Method | Path | What it does |
|---|---|---|
| POST | `/register` | Create an account |
| POST | `/login` | Get a JWT token |
| GET / PATCH / DELETE | `/profile` | View, update or delete your account |
| GET | `/watchlist` | Your shows with progress and score |
| POST | `/series` | Add a show, or update it if it's already on your list |
| DELETE | `/watchlist/{series_id}` | Remove a show from your list |
| GET | `/users?search=` | Find users with a public watchlist |
| GET | `/users/{user_id}/watchlist` | View a public watchlist |
| POST | `/ask` | Ask a question about a show |

## What I'd improve

- Hide spoilers by only searching episodes the user has already watched
- Store the TVmaze ID, so two shows with the same name aren't mixed up
- Use a larger eval set with more shows
