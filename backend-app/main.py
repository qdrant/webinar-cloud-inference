from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from os import environ
import logging

from api.search import router as search_router
from api.ingest import router as ingest_router
from api.health import router as health_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Create FastAPI application
app = FastAPI(
    title="Webinar Cloud Inference API",
    description="FastAPI backend for cloud inference webinar with Qdrant integration",
    version="0.1.0",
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
        "health": "/api/v1/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
