# app/api/schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=512)
    top_k: int = Field(default=5, ge=1, le=20)
    doc_type: Optional[str] = Field(default=None, description="Filter: RFC, HR_POLICY, ENGINEERING_GUIDE")


class SearchResultItem(BaseModel):
    text: str
    source_file: str
    doc_type: str
    score: float


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]
    cache_hit: bool = False