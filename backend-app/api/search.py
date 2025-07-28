from fastapi import APIRouter, HTTPException, Depends
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
import logging

from models.schemas import SearchResponse, SearchResult, SearchRequest, Dimensionality, BoundingBox, FacetResponse, FacetValue
from common.dependencies import get_qdrant_client, get_collection_name

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_images(
    search_request: SearchRequest,
    client: QdrantClient = Depends(get_qdrant_client),
    collection_name: str = Depends(get_collection_name),
):
    """Search for images using a text query."""
    try:
        # Check if the collection exists
        if not client.collection_exists(collection_name=collection_name):
            raise HTTPException(
                status_code=404, detail=f"Collection {collection_name} does not exist"
            )

        # Build filter conditions
        filter_conditions = []

        if search_request.min_confidence:
            # Objects have confidence, entire images do not, so we have an alternative condition
            filter_conditions.append(
                models.Filter(
                    should=[
                        models.FieldCondition(
                            key="confidence",
                            range=models.Range(gte=search_request.min_confidence),
                        ),
                        models.FieldCondition(
                            key="confidence",
                            is_null=True,
                        ),
                        models.FieldCondition(
                            key="confidence",
                            is_empty=True,
                        ),
                    ]
                )
            )

        if search_request.filter_by_class:
            filter_conditions.append(
                models.FieldCondition(
                    key="class_name",
                    match=models.MatchAny(any=search_request.filter_by_class),
                )
            )

        # Create filter object
        search_filter = None
        if filter_conditions:
            search_filter = models.Filter(must=filter_conditions)

        # Perform search
        if search_request.query:
            search_results = client.query_points(
                collection_name=collection_name,
                query=models.Document(
                    text=search_request.query,
                    model="qdrant/clip-vit-b-32-text",
                ),
                using="clip-vit-b-32",
                query_filter=search_filter,
                with_payload=True,
                limit=search_request.limit,
            )
        else:
            # If no query is provided, return random images
            search_results = client.query_points(
                collection_name=collection_name,
                query_filter=search_filter,
                with_payload=True,
                limit=search_request.limit,
            )

        # Format results
        results = []
        for point in search_results.points:
            payload = point.payload or {}
            result_type = "object" if payload.get("class_name", None) else "entire"
            confidence = payload.get("confidence", 1.0)
            object_type = payload.get("class_name", None)
            dimensions = payload.get("shape", {"width": 300, "height": 200})
            
            # Extract bounding box if available
            bounding_box = None
            if payload.get("xyxy"):
                xyxy = payload["xyxy"]
                bounding_box = BoundingBox(
                    x1=xyxy[0],
                    y1=xyxy[1],
                    x2=xyxy[2],
                    y2=xyxy[3]
                )

            results.append(
                SearchResult(
                    id=str(point.id),
                    score=point.score,
                    url=payload.get("url", ""),  # noqa
                    type=result_type,  # noqa
                    confidence=confidence,
                    object_type=object_type,
                    dimensions=Dimensionality(**dimensions),
                    bounding_box=bounding_box,
                )
            )

        return SearchResponse(results=results, total=len(results), query=search_request.query)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/search/object_types", response_model=FacetResponse)
async def get_object_types(
    client: QdrantClient = Depends(get_qdrant_client),
    collection_name: str = Depends(get_collection_name),
):
    """Get facet counts for the class_name field."""
    try:
        # Check if the collection exists
        if not client.collection_exists(collection_name=collection_name):
            raise HTTPException(
                status_code=404, detail=f"Collection {collection_name} does not exist"
            )

        # Get facet counts for the class_name field
        facet_result = client.facet(
            collection_name=collection_name,
            key="class_name",
            limit=1000,  # Very high value to capture all at once
        )

        # Format the facet results
        facet_values = []
        for facet_value in facet_result.hits:
            facet_values.append(
                FacetValue(
                    value=str(facet_value.value),
                    count=facet_value.count
                )
            )

        return FacetResponse(
            field="class_name",
            values=facet_values,
            total_values=len(facet_values)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Facet retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Facet retrieval failed: {str(e)}")
