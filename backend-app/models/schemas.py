from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict, Any, Literal
from uuid import UUID


ResultType = Literal["entire", "object"]

class Dimensionality(BaseModel):
    width: int
    height: int


class SearchResult(BaseModel):
    """Individual search result, compatible with frontend."""

    id: str
    score: float
    url: HttpUrl
    type: ResultType
    confidence: Optional[float]
    object_type: Optional[str]
    dimensions: Dimensionality


class SearchRequest(BaseModel):
    """Request model for search endpoint."""

    query: str
    limit: Optional[int] = 10
    min_confidence: Optional[float] = None
    filter_by_class: Optional[list[str]] = None


class SearchResponse(BaseModel):
    """Response model for search endpoint."""

    results: List[SearchResult]
    total: int
    query: str


class IngestRequest(BaseModel):
    """Request model for image ingestion."""

    url: HttpUrl


class IngestResponse(BaseModel):
    """Response model for image ingestion."""

    success: bool
    message: str
    points_added: int
    url: str


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None
