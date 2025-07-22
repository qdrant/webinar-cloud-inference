from fastapi import APIRouter, HTTPException
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from dotenv import load_dotenv
from os import environ
import logging

from models.schemas import HealthResponse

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

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint that verifies Qdrant connection and collection status."""
    try:
        # Get Qdrant client
        client = get_qdrant_client()
        
        # Get collection name
        collection_name = environ.get("QDRANT_COLLECTION_NAME")
        if not collection_name:
            return HealthResponse(
                status="error",
                qdrant_connected=True,
                collection_exists=False,
                collection_name=None,
                points_count=None
            )
        
        # Check if collection exists and get info
        try:
            collection_info = client.get_collection(collection_name=collection_name)
            points_count = collection_info.points_count
            
            return HealthResponse(
                status="healthy",
                qdrant_connected=True,
                collection_exists=True,
                collection_name=collection_name,
                points_count=points_count
            )
        except UnexpectedResponse:
            return HealthResponse(
                status="warning",
                qdrant_connected=True,
                collection_exists=False,
                collection_name=collection_name,
                points_count=None
            )
            
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthResponse(
            status="error",
            qdrant_connected=False,
            collection_exists=False,
            collection_name=environ.get("QDRANT_COLLECTION_NAME"),
            points_count=None
        )
