# Semantic Enterprise Search Engine

Context-aware search over internal tech documentation (RFCs, HR policies, engineering guides) using vector embeddings, Qdrant, and Redis caching.

## Stack
- **FastAPI** (async REST layer)
- **sentence-transformers** (`all-MiniLM-L6-v2`) for embeddings
- **Qdrant** for vector storage + cosine similarity search
- **Redis** for exact-match query caching
- **Docker Compose** to orchestrate everything

## Quickstart

```bash
# 1. Copy env template (already done if you got this from the assistant — .env exists)
cp .env.example .env

# 2. Build and start all services
docker compose up --build -d

# 3. Confirm all 3 containers are healthy
docker ps

# 4. Run the ingestion pipeline (populates Qdrant from data/raw_docs/*.md)
docker compose exec api python -m app.ingestion.ingest

# 5. Query the API
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "how do I request sick leave", "top_k": 3}'

# 6. Interactive API docs
open http://localhost:8000/docs
```

## Running Tests

Tests mock all external dependencies (Qdrant, Redis, embedding model) via FastAPI's
`dependency_overrides`, so they run fast and don't require the containers to be up.

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Project Structure

```
semantic-search-engine/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── data/raw_docs/          # sample markdown docs (RFC, HR policy, eng guide)
├── app/
│   ├── main.py              # FastAPI entrypoint
│   ├── config.py            # centralized settings
│   ├── core/
│   │   ├── embeddings.py    # embedding model singleton
│   │   ├── vector_store.py  # Qdrant client wrapper
│   │   └── cache.py         # Redis cache wrapper
│   ├── ingestion/
│   │   ├── chunker.py       # markdown chunking logic
│   │   └── ingest.py        # ingestion pipeline entrypoint
│   ├── api/
│   │   ├── routes/search.py # POST /search endpoint
│   │   └── schemas.py       # Pydantic request/response models
│   └── utils/logger.py
└── tests/test_search.py
```

## Sample Queries to Try

| Query | Expected doc_type |
|---|---|
| "how do I request sick leave" | HR_POLICY |
| "what happens during a Sev-1 incident" | ENGINEERING_GUIDE |
| "why did we choose token bucket over leaky bucket" | RFC |
| "can I work remotely full time" | HR_POLICY |

You can also pass `"doc_type": "RFC"` in the request body to scope search to one document category.

## Notes

- `.env` is pre-populated with Docker-internal hostnames (`qdrant`, `redis`) — these only
  resolve correctly *inside* the Docker Compose network. If you run the API outside Docker
  (e.g. `uvicorn app.main:app --reload` on your host machine), change `QDRANT_HOST` and
  `REDIS_HOST` to `localhost` in your local `.env`.
- First request after startup will be slower — the embedding model loads lazily on first
  use via `@lru_cache`. Subsequent requests reuse the loaded model.
