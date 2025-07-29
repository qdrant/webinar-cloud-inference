# Multi-stage build for unified application
# Stage 1: Build frontend
FROM node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# Copy frontend package files
COPY frontend-app/package*.json ./

# Install frontend dependencies
RUN npm install

# Copy frontend source code
COPY frontend-app/ ./

# Build the frontend application
RUN npm run build

# Stage 2: Build backend with uv
FROM ghcr.io/astral-sh/uv:python3.11-bookworm AS backend-builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    YOLO_MODEL=yolov11n.pt

# Install system dependencies including OpenGL libraries for OpenCV
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy backend dependency files first
COPY backend-app/pyproject.toml backend-app/uv.lock ./

# Install dependencies first (intermediate layer optimization)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-install-project --no-editable

# Copy backend application code
COPY backend-app/ ./

# Sync the project (non-editable for production)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-editable

# Stage 3: Final production image
FROM python:3.11-slim-bookworm

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    YOLO_MODEL=yolov11n.pt

# Install system dependencies including OpenGL libraries for OpenCV
RUN apt-get update && apt-get install -y \
    curl \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Copy the virtual environment from builder stage
COPY --from=backend-builder --chown=app:app /app/.venv /app/.venv

# Copy backend application files from builder stage
COPY --from=backend-builder --chown=app:app /app/main.py /app/gunicorn.conf.py /app/
COPY --from=backend-builder --chown=app:app /app/api/ /app/api/
COPY --from=backend-builder --chown=app:app /app/common/ /app/common/
COPY --from=backend-builder --chown=app:app /app/models/ /app/models/

# Copy built frontend assets from frontend-builder stage
COPY --from=frontend-builder /app/frontend/dist ./static

# Create a non-root user
RUN useradd --create-home --shell /bin/bash app && \
    mkdir -p /home/app/.cache/ultralytics && \
    chown -R app:app /app && \
    chown -R app:app /home/app/.cache

# Set up the virtual environment path
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"
ENV ULTRAALYTICS_CACHE_DIR="/home/app/.cache/ultralytics"

USER app

# Download YOLO model during build (after dependencies are copied)
RUN python -c "import os; from ultralytics import YOLO; YOLO(os.getenv('YOLO_MODEL', 'yolov11n.pt'))"

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

# Run the application with gunicorn
CMD ["gunicorn", "main:app", "-c", "gunicorn.conf.py"]