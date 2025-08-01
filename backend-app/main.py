from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import logging
import os

from api.search import router as search_router
from api.ingest import router as ingest_router
from common.setup import setup_qdrant_collection

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Check if ingest functionality should be enabled
ENABLE_INGEST = os.getenv("ENABLE_INGEST", "true").lower() == "true"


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
app.include_router(search_router, prefix="/api/v1", tags=["search"])

# Conditionally include ingest router
if ENABLE_INGEST:
    app.include_router(ingest_router, prefix="/api/v1", tags=["ingest"])
    logger.info("Ingest functionality is enabled")
else:
    logger.info("Ingest functionality is disabled")


@app.get("/api/v1/config")
async def get_config():
    """Get application configuration including feature flags."""
    return {
        "enable_ingest": ENABLE_INGEST,
        "version": "0.1.0"
    }

# Static files will be served through the catch-all route


@app.get("/")
async def root():
    """Serve the frontend index.html at root."""
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    index_path = os.path.join(static_dir, "index.html")
    
    if os.path.exists(index_path):
        return FileResponse(index_path)
    
    # Fallback to API info if index.html doesn't exist
    return {
        "message": "Webinar Cloud Inference API",
        "version": "0.1.0",
        "status": "healthy",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Serve frontend static files for all other routes."""
    # Don't serve API routes
    if full_path.startswith("api") or full_path.startswith("docs") or full_path.startswith("openapi"):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found")
    
    # Try to serve the requested file from static directory
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    file_path = os.path.join(static_dir, full_path)
    
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
    
    # If file doesn't exist, serve index.html for SPA routing
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
