from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from os import environ
import logging

from api.search import router as search_router
from api.ingest import router as ingest_router
from api.health import router as health_router
from setup import setup_qdrant_collection

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI application.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting up Webinar Cloud Inference API...")

    # Setup Qdrant collection
    logger.info("Setting up Qdrant collection...")
    setup_success = setup_qdrant_collection()

    if setup_success:
        logger.info("Qdrant collection setup completed successfully.")
    else:
        logger.warning(
            "Qdrant collection setup failed. The API will still start, but some functionality may not work."
        )

    logger.info("Startup completed.")

    yield

    # Shutdown
    logger.info("Shutting down Webinar Cloud Inference API...")


# Create FastAPI application
app = FastAPI(
    title="Webinar Cloud Inference API",
    description="FastAPI backend for cloud inference webinar with Qdrant integration",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api/v1", tags=["health"])
app.include_router(search_router, prefix="/api/v1", tags=["search"])
app.include_router(ingest_router, prefix="/api/v1", tags=["ingest"])


@app.get("/")
async def root():
    """Root endpoint with basic API information."""
    return {
        "message": "Webinar Cloud Inference API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
