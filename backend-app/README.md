# Webinar Cloud Inference Backend

FastAPI backend application for the cloud inference webinar with Qdrant integration.

## Features

- **FastAPI REST API** with automatic OpenAPI documentation
- **Qdrant Integration** for vector search and storage
- **Image Ingestion** with object detection using YOLO
- **Text-based Search** using CLIP embeddings
- **Health Checks** for monitoring system status

## API Endpoints

### Health Check
- `GET /api/v1/health` - Check system health and Qdrant connection

### Search
- `POST /api/v1/search` - Search images using text query (JSON body)
- `GET /api/v1/search` - Search images using text query (query parameters)

### Ingestion
- `POST /api/v1/ingest` - Ingest image from URL with object detection

## Setup

1. **Environment Variables**
   Create a `.env` file in the backend-app directory:
   ```
   QDRANT_URL=your_qdrant_cluster_url
   QDRANT_API_KEY=your_qdrant_api_key
   QDRANT_COLLECTION_NAME=your_collection_name
   ```

2. **Install Dependencies**
   ```bash
   cd backend-app
   uv sync
   ```

3. **Setup Qdrant Collection**
   ```bash
   uv run python setup.py
   ```

## Running the Application

### Development Server
```bash
cd backend-app
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Server
```bash
cd backend-app
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

### CLI Tools

**Ingest Image**
```bash
cd backend-app
uv run python ingest.py ingest "https://example.com/image.jpg"
```

**Setup Collection**
```bash
cd backend-app
uv run python setup.py
```

## API Documentation

Once the server is running, visit:
- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Project Structure

```
backend-app/
├── main.py              # FastAPI application entry point
├── api/                 # API route modules
│   ├── __init__.py
│   ├── health.py        # Health check endpoints
│   ├── search.py        # Search endpoints
│   └── ingest.py        # Image ingestion endpoints
├── models/              # Pydantic data models
│   ├── __init__.py
│   └── schemas.py       # Request/response schemas
├── ingest.py            # CLI tool for image ingestion
├── setup.py             # Qdrant collection setup
├── pyproject.toml       # Project configuration
└── README.md            # This file
```
