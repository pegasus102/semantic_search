# app/api/routes/search.py
from fastapi import APIRouter, Depends
from qdrant_client.models import Filter, FieldCondition, MatchValue

from app.api.schemas import SearchRequest, SearchResponse, SearchResultItem
from app.core.embeddings import get_embedding_model, EmbeddingModel
from app.core.vector_store import get_vector_store, VectorStore

router = APIRouter(prefix="/search", tags=["search"])


def build_qdrant_filter(doc_type: str | None) -> Filter | None:
    if not doc_type:
        return None
    return Filter(
        must=[FieldCondition(key="doc_type", match=MatchValue(value=doc_type))]
    )


@router.post("", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    embedder: EmbeddingModel = Depends(get_embedding_model),
    store: VectorStore = Depends(get_vector_store),
):
    query_vector = embedder.encode_single(request.query)
    qdrant_filter = build_qdrant_filter(request.doc_type)

    hits = store.search(
        query_vector=query_vector,
        top_k=request.top_k,
        filters=qdrant_filter,
    )

    results = [
        SearchResultItem(
            text=hit.payload["text"],
            source_file=hit.payload["source_file"],
            doc_type=hit.payload["doc_type"],
            score=hit.score,
        )
        for hit in hits
    ]

    return SearchResponse(query=request.query, results=results, cache_hit=False)