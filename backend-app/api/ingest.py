from fastapi import APIRouter, HTTPException
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
from os import environ
import logging
import base64
import tempfile
import uuid
import requests
import cv2
from pathlib import Path
from ultralytics import YOLO
from supervision.utils.image import crop_image
import supervision as sv

from models.schemas import IngestRequest, IngestResponse

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()


def get_qdrant_client():
    """Get Qdrant client instance."""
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


@router.post("/ingest", response_model=IngestResponse)
async def ingest_image(request: IngestRequest):
    """Ingest an image from URL, detect objects, and store in Qdrant."""
    try:
        # Get Qdrant client and collection name
        client = get_qdrant_client()
        collection_name = environ.get("QDRANT_COLLECTION_NAME")

        if not collection_name:
            raise HTTPException(
                status_code=500, detail="QDRANT_COLLECTION_NAME not configured"
            )

        # Check if collection exists
        if not client.collection_exists(collection_name=collection_name):
            raise HTTPException(
                status_code=404, detail=f"Collection {collection_name} does not exist"
            )

        # Convert URL to string for processing
        url = str(request.url)

        # Create a helper array for keeping all the points
        points: list[models.PointStruct] = []

        # Download the image and process it
        with tempfile.TemporaryDirectory() as tmpdir:
            # Check the content type
            try:
                head_response = requests.head(url, timeout=10)
                content_type = head_response.headers.get("Content-Type", "")
                if not content_type.startswith("image/"):
                    raise HTTPException(
                        status_code=400,
                        detail=f"File {url} is not an image. Content type: {content_type}",
                    )
            except requests.RequestException as e:
                raise HTTPException(
                    status_code=400, detail=f"Failed to access URL: {str(e)}"
                )

            # Download the file
            try:
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                image_path = Path(tmpdir) / Path(url).name
                image_path.write_bytes(response.content)
            except requests.RequestException as e:
                raise HTTPException(
                    status_code=400, detail=f"Failed to download image: {str(e)}"
                )

            # Load the entire image and add it as a point
            image = cv2.imread(str(image_path))
            if image is None:
                raise HTTPException(status_code=400, detail="Failed to load image")

            points.append(
                models.PointStruct(
                    id=uuid.uuid4().hex,
                    vector={
                        "clip-vit-b-32": models.Image(
                            image=url, model="qdrant/clip-vit-b-32-vision"
                        ),
                    },
                    payload={
                        "url": url,
                        "shape": {
                            "width": image.shape[1],
                            "height": image.shape[0],
                        },
                        "caption": request.caption,
                    },
                )
            )

            # Load the YOLO model and detect objects
            model = YOLO("yolov8n.pt")
            results = model(image, conf=0.5)
            detections = sv.Detections.from_ultralytics(results[0])

            for i, (xyxy, _, confidence, class_id, _, data) in enumerate(
                detections, start=1
            ):
                # Crop the selected bounding box of an object, convert to base64
                cropped_image = crop_image(image, xyxy)
                _, buffer = cv2.imencode(
                    ".png", cropped_image, [int(cv2.IMWRITE_PNG_COMPRESSION), 9]
                )
                base64_image = base64.b64encode(buffer).decode("utf-8")
                class_name = data.get("class_name", "unknown")

                points.append(
                    models.PointStruct(
                        id=uuid.uuid4().hex,
                        vector={
                            "clip-vit-b-32": models.Image(
                                image=base64_image, model="qdrant/clip-vit-b-32-vision"
                            )
                        },
                        payload={
                            "url": url,
                            "shape": {
                                "width": image.shape[1],
                                "height": image.shape[0],
                            },
                            "caption": request.caption,
                            "class_name": class_name,
                            "confidence": confidence.item(),
                            "xyxy": xyxy.round().astype(int).tolist(),
                        },
                    )
                )

            # Remove all existing points from that URL to avoid duplicates
            client.delete(
                collection_name=collection_name,
                points_selector=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="url", match=models.MatchValue(value=url)
                        )
                    ]
                ),
            )

            # Upload all points to Qdrant
            client.upload_points(
                collection_name=collection_name,
                points=points,
                batch_size=20,
            )

            return IngestResponse(
                success=True,
                message=f"Successfully ingested image with {len(points)} points",
                points_added=len(points),
                url=url,
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
