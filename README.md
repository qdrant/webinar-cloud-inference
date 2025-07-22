---
title: Webinar Cloud Inference
emoji: 👁
colorFrom: gray
colorTo: yellow
sdk: docker
pinned: false
license: apache-2.0
---

# webinar-cloud-inference

This repository contains materials from the hands-on webinar "How to Build a Multimodal Search Stack with One API".
The aim of the project is to build a personal image catalog that can be searched by image or text, with additional
object detection.

## Project Structure

```
webinar-cloud-inference/
├── backend-app/          # FastAPI backend application
│   ├── main.py          # FastAPI app entry point
│   ├── api/             # API route modules
│   ├── models/          # Pydantic data models
│   ├── ingest.py        # CLI tool for image ingestion
│   ├── setup.py         # Qdrant collection setup
│   ├── start.sh         # Development server startup script
│   └── README.md        # Backend documentation
├── frontend-app/         # Frontend application (Vite + Vanilla JS)
│   ├── src/             # Source files
│   ├── public/          # Static assets
│   └── package.json     # Frontend dependencies
└── specs/               # Project specifications
```

## Software Stack

### Backend
- **FastAPI** - Modern Python web framework for building APIs
- **Qdrant** - Vector database for storing image embeddings
- **YOLO** - Object detection model
- **CLIP** - Vision-language model for embeddings
- **uv** - Fast Python package manager

### Frontend
- **Vite** - Fast build tool and development server
- **Vanilla JavaScript** - No framework, pure JS
- **Tailwind CSS** - Utility-first CSS framework
- **DaisyUI** - Component library for Tailwind CSS

The application relies on **Qdrant Cloud Inference** that allows creating vectors from raw data by sending it directly to the Qdrant cloud instance.

## Quick Start

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend-app
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Configure environment variables**
   Create a `.env` file in the `backend-app` directory:
   ```
   QDRANT_URL=your_qdrant_cluster_url
   QDRANT_API_KEY=your_qdrant_api_key
   QDRANT_COLLECTION_NAME=your_collection_name
   ```

4. **Setup Qdrant collection**
   ```bash
   uv run python setup.py
   ```

5. **Start the backend server**
   ```bash
   ./start.sh
   # Or manually: uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend-app
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm run dev
   ```

## API Documentation

Once the backend is running, visit:
- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc

## Usage

### Ingesting Images

**Via API:**
```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com/image.jpg"}'
```

**Via CLI:**
```bash
cd backend-app
uv run python ingest.py ingest "https://example.com/image.jpg"
```

### Searching Images

**Via API:**
```bash
curl "http://localhost:8000/api/v1/search?query=cat%20sitting%20on%20a%20chair&limit=5"
```

**Via Frontend:**
Open http://localhost:5173 (or the port shown by Vite) and use the web interface.