"""
FastAPI dependencies for the webinar cloud inference application.
"""

from os import environ
from fastapi import HTTPException
from qdrant_client import QdrantClient


async def get_qdrant_client() -> QdrantClient:
    """
    FastAPI dependency to get Qdrant client instance.

    Returns:
        QdrantClient: Configured Qdrant client instance

    Raises:
        HTTPException: If Qdrant configuration is missing
    """
    qdrant_url = environ.get("QDRANT_URL")
    qdrant_api_key = environ.get("QDRANT_API_KEY")

    if not qdrant_url or not qdrant_api_key:
        raise HTTPException(
            status_code=500,
            detail="Qdrant configuration missing. Check QDRANT_URL and QDRANT_API_KEY environment variables.",
        )

    return QdrantClient(
        location=qdrant_url,
        api_key=qdrant_api_key,
        cloud_inference=True,
    )


async def get_collection_name() -> str:
    """
    FastAPI dependency to get Qdrant collection name.

    Returns:
        str: Collection name from environment variables

    Raises:
        HTTPException: If collection name is not configured
    """
    collection_name = environ.get("QDRANT_COLLECTION_NAME")

    if not collection_name:
        raise HTTPException(
            status_code=500, detail="QDRANT_COLLECTION_NAME not configured"
        )

    return collection_name


async def get_collection_name_optional() -> str | None:
    """
    FastAPI dependency to get Qdrant collection name (optional for health checks).

    Returns:
        str | None: Collection name from environment variables or None if not configured
    """
    return environ.get("QDRANT_COLLECTION_NAME")
