#!/bin/bash

# Build and run the unified webinar application

echo "Building unified webinar application..."

# Build the Docker image
docker build -t webinar-app .

if [ $? -eq 0 ]; then
    echo "Build successful!"
    echo ""
    echo "To run the application:"
    echo "  docker run -p 8000:8000 --env-file .env webinar-app"
    echo ""
    echo "Or with inline environment variables:"
    echo "  docker run -p 8000:8000 -e QDRANT_URL=your_url -e QDRANT_API_KEY=your_key -e QDRANT_COLLECTION_NAME=your_collection webinar-app"
    echo ""
    echo "The application will be available at: http://localhost:8000"
else
    echo "Build failed!"
    exit 1
fi 