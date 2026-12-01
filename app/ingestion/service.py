import re

from datetime import datetime, timezone
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import models

from app.ingestion.validator import validate_document
from app.ingestion.scanner import scan_document
from app.ingestion.chunker import chunk_document

from app.embeddings.config import (
    MODEL_COLLECTION,
    MODEL_IDENTITY,
    MODEL_DIMENSIONS,
)

from app.embeddings.similarity import validate_vector


IDENTIFIER_PATTERN = re.compile(
    r"[A-Za-z0-9_-]{1,64}"
)

ALLOWED_CLASSIFICATIONS = {
    "public",
    "internal",
    "confidential",
}


class IngestionError(RuntimeError):
    pass


class DocumentIngestionService:

    def __init__(self, embedding_provider, client):

        self.embedding_provider = embedding_provider
        self.client = client

        try:

            if (
                embedding_provider.model_identity
                != MODEL_IDENTITY
            ):
                raise ValueError("Model identity mismatch")

            if (
                embedding_provider.dimensions
                != MODEL_DIMENSIONS
            ):
                raise ValueError("Dimension mismatch")

            info = client.get_collection(MODEL_COLLECTION)
            config = info.config.params.vectors

            if (
                not isinstance(config, models.VectorParams)
                or config.size != MODEL_DIMENSIONS
                or config.distance != models.Distance.COSINE
            ):
                raise ValueError("Collection mismatch")

        except Exception:

            raise IngestionError(
                "Ingestion initialization failed"
            ) from None

    def validate_identifier(self, value):

        if (
            not isinstance(value, str)
            or not IDENTIFIER_PATTERN.fullmatch(value)
        ):
            raise IngestionError("Invalid identifier")

    def ingest(
        self,
        tenant_id,
        document_id,
        filename,
        content,
        classification="internal",
    ):

        self.validate_identifier(tenant_id)
        self.validate_identifier(document_id)

        if (
            not isinstance(classification, str)
            or classification not in ALLOWED_CLASSIFICATIONS
        ):
            raise IngestionError(
                "Invalid classification"
            )

        try:
            document = validate_document(
                filename,
                content,
            )
        except Exception:
            raise IngestionError(
                "Document validation failed"
            ) from None

        try:
            scan = scan_document(document.text)
        except Exception:
            raise IngestionError(
                "Document security scan failed"
            ) from None

        if not scan.allowed:
            raise IngestionError(
                "Document rejected by security scanner"
            )

        try:
            chunks = chunk_document(document.text)
        except Exception:
            raise IngestionError(
                "Document chunking failed"
            ) from None

        if not chunks:
            raise IngestionError("No valid chunks")

        points = []

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        try:

            for chunk in chunks:

                vector = self.embedding_provider.embed(
                    chunk.text
                )

                validate_vector(
                    vector,
                    MODEL_DIMENSIONS,
                )

                point_id = str(
                    uuid5(
                        NAMESPACE_URL,
                        (
                            f"{tenant_id}/"
                            f"{document_id}/"
                            f"{document.sha256}/"
                            f"{chunk.index}/"
                            f"{MODEL_IDENTITY}"
                        ),
                    )
                )

                payload = {
                    "tenant_id": tenant_id,
                    "document_id": document_id,
                    "document_sha256": document.sha256,
                    "filename": document.filename,
                    "chunk_index": chunk.index,
                    "chunk_sha256": chunk.sha256,
                    "start_offset": chunk.start_offset,
                    "end_offset": chunk.end_offset,
                    "classification": classification,
                    "model_identity": MODEL_IDENTITY,
                    "text": chunk.text,
                    "ingested_at": timestamp,
                }

                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload=payload,
                    )
                )

        except Exception:

            raise IngestionError(
                "Document embedding failed"
            ) from None

        try:

            result = self.client.upsert(
                collection_name=MODEL_COLLECTION,
                points=points,
                wait=True,
            )

            if result.status != models.UpdateStatus.COMPLETED:
                raise RuntimeError("Incomplete update")

        except Exception:

            raise IngestionError(
                "Document storage failed"
            ) from None

        return {
            "status": "completed",
            "tenant_id": tenant_id,
            "document_id": document_id,
            "filename": document.filename,
            "document_sha256": document.sha256,
            "size_bytes": document.size_bytes,
            "chunks": len(chunks),
            "classification": classification,
            "model_identity": MODEL_IDENTITY,
            "collection": MODEL_COLLECTION,
        }
