# Docker Setup Guide

This guide explains how to run the Webinar Cloud Inference application using Docker and docker-compose.

## Architecture

The application consists of three main services:

1. **Backend** (FastAPI) - Runs on port 8000 internally
2. **Frontend** (Vite + Nginx) - Runs on port 80 internally  
3. **Nginx Reverse Proxy** - Exposed on port 80, routes traffic

### Routing Rules

- `/api/*` → Backend service
- `/docs` → Backend service (API documentation)
- `/redoc` → Backend service (Alternative API docs)
- `/openapi.json` → Backend service
- All other routes → Frontend service

## Prerequisites

- Docker and Docker Compose installed
- Qdrant Cloud account with cluster credentials

## Quick Start

1. **Clone and navigate to the project**
   ```bash
   git clone <repository-url>
   cd webinar-cloud-inference
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your Qdrant credentials
   ```

3. **Build and start all services**
   ```bash
   docker compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost
   - API Documentation: http://localhost/docs
   - Health Check: http://localhost/api/v1/health

## Environment Variables

Create a `.env` file in the project root with:

```env
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION_NAME=your_collection_name
```

## Docker Commands

### Development

```bash
# Build and start all services
docker compose up --build

# Start in background
docker compose up -d

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Rebuild specific service
docker compose build backend
docker compose up backend
```

### Production

For production, comment out the volume mount in docker-compose.yml:

```yaml
# volumes:
#   - ./backend-app:/app
```

### Individual Services

```bash
# Build backend only
docker build -t webinar-backend ./backend-app

# Build frontend only
docker build -t webinar-frontend ./frontend-app

# Build nginx only
docker build -t webinar-nginx ./nginx
```

## Health Checks

All services include health checks:

- **Backend**: `GET /` (root endpoint)
- **Frontend**: `GET /health`
- **Nginx**: `GET /nginx-health`

## Troubleshooting

### Common Issues

1. **Port 80 already in use**
   ```bash
   # Change the port mapping in docker-compose.yml
   ports:
     - "8080:80"  # Use port 8080 instead
   ```

2. **Backend fails to start**
   - Check Qdrant credentials in `.env`
   - Verify Qdrant cluster is accessible
   - Check logs: `docker compose logs backend`

3. **Frontend build fails**
   - Ensure Node.js dependencies are correct
   - Check logs: `docker compose logs frontend`

### Debugging

```bash
# Enter running container
docker compose exec backend bash
docker compose exec frontend sh

# Check container status
docker compose ps

# View detailed logs
docker compose logs --tail=100 backend
```

## File Structure

```
webinar-cloud-inference/
├── backend-app/
│   ├── Dockerfile
│   ├── .dockerignore
│   └── ... (backend code)
├── frontend-app/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── nginx.conf
│   └── ... (frontend code)
├── nginx/
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── DOCKER.md
```
