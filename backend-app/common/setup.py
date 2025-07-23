from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv
from os import environ
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def setup_qdrant_collection():
    """
    Set up Qdrant collection with proper configuration.

    This function:
    1. Loads environment variables
    2. Connects to Qdrant cluster
    3. Checks if the collection exists, creates it if not
    4. Creates payload indexes for filtering

    Returns:
        bool: True if setup was successful, False otherwise
    """
    try:
        # Load the Qdrant configuration from .env
        load_dotenv()

        # Load configuration from environment variables
        qdrant_url = environ.get("QDRANT_URL")
        qdrant_api_key = environ.get("QDRANT_API_KEY")
        qdrant_collection_name = environ.get("QDRANT_COLLECTION_NAME")

        if not all([qdrant_url, qdrant_api_key, qdrant_collection_name]):
            logger.error(
                "Missing required environment variables: QDRANT_URL, QDRANT_API_KEY, or QDRANT_COLLECTION_NAME"
            )
            return False

        # Connect to Qdrant cluster
        client = QdrantClient(location=qdrant_url, api_key=qdrant_api_key)

        # Check if the collection exists
        try:
            collection_info = client.get_collection(
                collection_name=qdrant_collection_name
            )
            logger.info(f"Collection {qdrant_collection_name} already exists.")
            logger.info(f"Collection info: {collection_info}")
            return True
        except UnexpectedResponse as e:
            logger.info(
                f"Collection {qdrant_collection_name} does not exist. Creating..."
            )

            # Create collection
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
                field_name="class_name",
                field_schema=models.PayloadSchemaType.KEYWORD,
            )
            client.create_payload_index(
                collection_name=qdrant_collection_name,
                field_name="confidence",
                field_schema=models.PayloadSchemaType.FLOAT,
            )
            logger.info("Payload indexes created successfully.")
            return True

    except Exception as e:
        logger.error(f"Failed to setup Qdrant collection: {str(e)}")
        return False


if __name__ == "__main__":
    # When run as a script, execute the setup
    success = setup_qdrant_collection()
    if success:
        logger.info("Qdrant collection setup completed successfully.")
    else:
        logger.error("Qdrant collection setup failed.")
        exit(1)
