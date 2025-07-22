import base64
import tempfile
import uuid

import requests
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
from os import environ
from ultralytics import YOLO
from supervision.utils.image import crop_image
from pathlib import Path
import supervision as sv
import cv2
from typer import Typer

# Load the Qdrant configuration from .env
load_dotenv()

# Create a typer CLI application that will ingest images from their URLs
app = Typer(name="image-ingest")


@app.command()
def ingest(url: str):
    # Load the configuration from environment variables
    qdrant_url = environ.get("QDRANT_URL")
    qdrant_api_key = environ.get("QDRANT_API_KEY")
    qdrant_collection_name = environ.get("QDRANT_COLLECTION_NAME")

    # Connect to Qdrant and check if the collection exists
    qdrant_client = QdrantClient(
        location=qdrant_url,
        api_key=qdrant_api_key,
        cloud_inference=True,  # Make sure to enable cloud inference
    )
    if not qdrant_client.collection_exists(collection_name=qdrant_collection_name):
        raise ValueError(f"Collection {qdrant_collection_name} does not exist")

    # Create a helper array for keeping all the points, so
    # we can store them in batches later on
    points: list[models.PointStruct] = []

    # Download the image and process it
    with tempfile.TemporaryDirectory() as tmpdir:
        # Check the content type
        content_type = requests.head(url).headers["Content-Type"]
        if not content_type.startswith("image/"):
            raise ValueError(
                f"File {url} is not an image. Content type: {content_type}"
            )

        # Download the file
        image_path = Path(tmpdir) / Path(url).name
        image_path.write_bytes(requests.get(url).content)

        # Load the entire image and add it as a point
        image = cv2.imread(str(image_path))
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
                    "caption": None,
                },
            )
        )

        # Load the model
        model = YOLO("yolov8n.pt")

        # Detect objects on the image
        results = model(image, conf=0.5)
        detections = sv.Detections.from_ultralytics(results[0])
        for i, (xyxy, _, confidence, class_id, _, data) in enumerate(
            detections, start=1
        ):
            # Crop the selected bounding box of an object, convert to base64
            # and add it as another point with a reference to the original image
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
                        "caption": None,
                        "class_name": class_name,
                        "confidence": confidence.item(),
                        "xyxy": xyxy.round().astype(int).tolist(),
                    },
                )
            )

        # Remove all the points from that URL, so we don't have duplicates
        qdrant_client.delete(
            collection_name=qdrant_collection_name,
            points_selector=models.Filter(
                must=[
                    models.FieldCondition(key="url", match=models.MatchValue(value=url))
                ]
            ),
        )

        # Finally, ingest all the points to Qdrant
        qdrant_client.upload_points(
            collection_name=qdrant_collection_name,
            points=points,
            batch_size=20,
        )


if __name__ == "__main__":
    app()
