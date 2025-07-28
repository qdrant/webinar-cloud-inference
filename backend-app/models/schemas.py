from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Literal


ResultType = Literal["entire", "object"]

class Dimensionality(BaseModel):
    width: int
    height: int


class BoundingBox(BaseModel):
    """Bounding box coordinates in xyxy format (x1, y1, x2, y2)."""
    x1: int
    y1: int
    x2: int
    y2: int


class SearchResult(BaseModel):
    """Individual search result, compatible with frontend."""

    id: str
    score: float
    url: HttpUrl
    type: ResultType
    confidence: Optional[float]
    object_type: Optional[str]
    dimensions: Dimensionality
    bounding_box: Optional[BoundingBox] = None


class SearchRequest(BaseModel):
    """Request model for search endpoint."""

    query: Optional[str] = None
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


class FacetValue(BaseModel):
    """Individual facet value with count."""

    value: str
    count: int


class FacetResponse(BaseModel):
    """Response model for facet endpoint."""

    field: str
    values: List[FacetValue]
    total_values: int


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None
