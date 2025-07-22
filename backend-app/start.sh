#!/bin/bash

# Start the FastAPI backend server
echo "Starting Webinar Cloud Inference Backend..."
echo "API Documentation will be available at: http://localhost:8000/docs"
echo "Press Ctrl+C to stop the server"
echo ""

uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
