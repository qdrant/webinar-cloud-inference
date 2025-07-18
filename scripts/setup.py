from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
from os import environ
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load the Qdrant configuration from .env
load_dotenv()

# Load configuration from environment variables
qdrant_url = environ.get("QDRANT_URL")
qdrant_api_key = environ.get("QDRANT_API_KEY")
qdrant_collection_name = environ.get("QDRANT_COLLECTION_NAME")

# Connect to Qdrant cluster
client = QdrantClient(location=qdrant_url, api_key=qdrant_api_key)
# # TODO: remove below, it keeps recreating the collection!
# client.delete_collection(collection_name=qdrant_collection_name)
try:
    collection_info = client.get_collection(collection_name=qdrant_collection_name)
    logger.info(f"Collection {qdrant_collection_name} already exists.")
    logger.info(f"Collection info: {collection_info}")
except UnexpectedResponse as e:
    operations_status = client.create_collection(
        collection_name=qdrant_collection_name,
        vectors_config={
            "clip-vit-b-32": models.VectorParams(
                size=512,  # Defined by the CLIP model
                distance=models.Distance.COSINE,
            ),
        },
    )
    logger.info(f"Collection created: {operations_status}")

    # Create payload indexes for filtering
    client.create_payload_index(
        collection_name=qdrant_collection_name,
        field_name="url",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=qdrant_collection_name,
        field_name="caption",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )
