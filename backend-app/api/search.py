from fastapi import APIRouter, HTTPException, Query
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import UnexpectedResponse
from dotenv import load_dotenv
from os import environ
import logging
from typing import Optional

from models.schemas import SearchRequest, SearchResponse, SearchResult

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()

def get_qdrant_client():
    """Get Qdrant client instance."""
    qdrant_url = environ.get("QDRANT_URL")
    qdrant_api_key = environ.get("QDRANT_API_KEY")
    
    if not qdrant_url or not qdrant_api_key:
        raise HTTPException(
            status_code=500, 
            detail="Qdrant configuration missing. Check QDRANT_URL and QDRANT_API_KEY environment variables."
        )
    
    return QdrantClient(
        location=qdrant_url,
        api_key=qdrant_api_key,
        cloud_inference=True,
    )

@router.post("/search", response_model=SearchResponse)
async def search_images(request: SearchRequest):
    """Search for images using text query."""
    try:
        # Get Qdrant client and collection name
        client = get_qdrant_client()
        collection_name = environ.get("QDRANT_COLLECTION_NAME")
        
        if not collection_name:
            raise HTTPException(status_code=500, detail="QDRANT_COLLECTION_NAME not configured")
        
        # Check if collection exists
        if not client.collection_exists(collection_name=collection_name):
            raise HTTPException(status_code=404, detail=f"Collection {collection_name} does not exist")
        
        # Build filter conditions
        filter_conditions = []
        if request.filter_by_class:
            filter_conditions.append(
                models.FieldCondition(
                    key="class_name", 
                    match=models.MatchValue(value=request.filter_by_class)
                )
            )
        
        # Create filter object
        search_filter = None
        if filter_conditions:
            search_filter = models.Filter(must=filter_conditions)
        
        # Perform search
        search_results = client.search(
            collection_name=collection_name,
            query_text=request.query,
            query_filter=search_filter,
            limit=request.limit,
            score_threshold=request.score_threshold,
        )
        
        # Format results
        results = [
            SearchResult(
                id=str(result.id),
                score=result.score,
                payload=result.payload or {}
            )
            for result in search_results
        ]
        
        return SearchResponse(
            results=results,
            total=len(results),
            query=request.query
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/search", response_model=SearchResponse)
async def search_images_get(
    query: str = Query(..., description="Search query text"),
    limit: Optional[int] = Query(10, description="Maximum number of results"),
    score_threshold: Optional[float] = Query(0.0, description="Minimum score threshold"),
    filter_by_class: Optional[str] = Query(None, description="Filter by object class name")
):
    """Search for images using GET request with query parameters."""
    request = SearchRequest(
        query=query,
        limit=limit,
        score_threshold=score_threshold,
        filter_by_class=filter_by_class
    )
    return await search_images(request)
