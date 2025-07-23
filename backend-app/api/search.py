from fastapi import APIRouter, HTTPException, Query, Depends
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
import logging
from typing import Optional

from models.schemas import SearchResponse, SearchResult
from common.dependencies import get_qdrant_client, get_collection_name

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search_images(
    query: str = Query(..., description="Search query text"),
    limit: Optional[int] = Query(10, description="Maximum number of results"),
    min_confidence: Optional[float] = Query(
        0.0, description="Minimum confidence of the object detector"
    ),
    filter_by_class: Optional[str] = Query(
        None, description="Filter by object class name"
    ),
    client: QdrantClient = Depends(get_qdrant_client),
    collection_name: str = Depends(get_collection_name),
):
    """Search for images using text query."""
    try:
        # Check if collection exists
        if not client.collection_exists(collection_name=collection_name):
            raise HTTPException(
                status_code=404, detail=f"Collection {collection_name} does not exist"
            )

        # Build filter conditions
        filter_conditions = []
        if filter_by_class:
            filter_conditions.append(
                models.FieldCondition(
                    key="class_name",
                    match=models.MatchValue(value=filter_by_class),
                )
            )

        # Create filter object
        search_filter = None
        if filter_conditions:
            search_filter = models.Filter(must=filter_conditions)

        # Perform search
        search_results = client.query_points(
            collection_name=collection_name,
            query=models.Document(
                text=query,
                model="qdrant/clip-vit-b-32-text",
            ),
            using="clip-vit-b-32",
            query_filter=search_filter,
            with_payload=True,
            limit=limit,
        )

        # Format results
        results = [
            SearchResult(
                id=str(result.id), score=result.score, payload=result.payload or {}
            )
            for result in search_results.points
        ]

        return SearchResponse(results=results, total=len(results), query=query)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
