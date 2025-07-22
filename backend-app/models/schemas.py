from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict, Any
from uuid import UUID


class SearchRequest(BaseModel):
    """Request model for search endpoint."""

    query: str
    limit: Optional[int] = 10
    score_threshold: Optional[float] = 0.0
    filter_by_class: Optional[str] = None


class SearchResult(BaseModel):
    """Individual search result."""

    id: str
    score: float
    payload: Dict[str, Any]


class SearchResponse(BaseModel):
    """Response model for search endpoint."""

    results: List[SearchResult]
    total: int
    query: str


class IngestRequest(BaseModel):
    """Request model for image ingestion."""

    url: HttpUrl
    caption: Optional[str] = None


class IngestResponse(BaseModel):
    """Response model for image ingestion."""

    success: bool
    message: str
    points_added: int
    url: str


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str
    qdrant_connected: bool
    collection_exists: bool
    collection_name: Optional[str] = None
    points_count: Optional[int] = None


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None
