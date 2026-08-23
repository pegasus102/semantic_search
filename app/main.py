# app/main.py
from fastapi import FastAPI
from app.api.routes import search

app = FastAPI(
    title="Semantic Enterprise Search Engine",
    description="Context-aware search over internal docs using vector embeddings.",
    version="1.0.0",
)

app.include_router(search.router)


@app.get("/health")
async def health():
    return {"status": "ok"}