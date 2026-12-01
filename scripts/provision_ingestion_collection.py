import os

from qdrant_client import QdrantClient, models

from app.embeddings.config import (
    MODEL_COLLECTION,
    MODEL_DIMENSIONS,
)


INDEXES = {
    "tenant_id": models.PayloadSchemaType.KEYWORD,
    "document_id": models.PayloadSchemaType.KEYWORD,
    "document_sha256": models.PayloadSchemaType.KEYWORD,
    "chunk_sha256": models.PayloadSchemaType.KEYWORD,
    "classification": models.PayloadSchemaType.KEYWORD,
    "model_identity": models.PayloadSchemaType.KEYWORD,
    "chunk_index": models.PayloadSchemaType.INTEGER,
}


def provision_collection(client):

    if not client.collection_exists(MODEL_COLLECTION):

        client.create_collection(
            collection_name=MODEL_COLLECTION,
            vectors_config=models.VectorParams(
                size=MODEL_DIMENSIONS,
                distance=models.Distance.COSINE,
            ),
        )

        print("Created collection:", MODEL_COLLECTION)

    else:

        print("Collection already exists:", MODEL_COLLECTION)

    info = client.get_collection(MODEL_COLLECTION)

    config = info.config.params.vectors

    if (
        not isinstance(config, models.VectorParams)
        or config.size != MODEL_DIMENSIONS
        or config.distance != models.Distance.COSINE
    ):
        raise RuntimeError(
            "Incompatible collection configuration"
        )

    for field, schema in INDEXES.items():

        existing = info.payload_schema.get(field)

        if existing is not None:

            if existing.data_type.value != schema.value:
                raise RuntimeError(
                    f"Incompatible index: {field}"
                )

            print("Index already exists:", field)
            continue

        client.create_payload_index(
            collection_name=MODEL_COLLECTION,
            field_name=field,
            field_schema=schema,
            wait=True,
        )

        print("Created index:", field)

    info = client.get_collection(MODEL_COLLECTION)

    for field, schema in INDEXES.items():

        index = info.payload_schema.get(field)

        if (
            index is None
            or index.data_type.value != schema.value
        ):
            raise RuntimeError(
                f"Index verification failed: {field}"
            )

    print("\nCollection:", MODEL_COLLECTION)
    print("Status:", info.status)
    print("Dimensions:", config.size)
    print("Distance:", config.distance)
    print("Points:", info.points_count)
    print("Verified indexes:", len(INDEXES))

    print("\nPASS: Secure ingestion collection provisioned")


if __name__ == "__main__":

    client = QdrantClient(
        url=os.environ["QDRANT_URL"],
        api_key=os.environ["QDRANT_API_KEY"],
    )

    try:
        provision_collection(client)
    finally:
        client.close()
