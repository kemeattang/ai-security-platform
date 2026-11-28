import re

from app.embeddings.similarity import validate_vector

from app.vectorstore.base import VectorStoreError


MAX_SEARCH_LIMIT = 10
MAX_DOCUMENT_CHARS = 1000
VECTOR_DIMENSIONS = 384

ALLOWED_CLASSIFICATIONS = {
    "public",
    "internal",
    "confidential",
}

IDENTIFIER_PATTERN = re.compile(
    r"[A-Za-z0-9_-]{1,64}"
)


class VectorStoreService:

    def __init__(self, provider):
        self.provider = provider

    def validate_identifier(self, value):

        if not isinstance(value, str):
            raise ValueError("Invalid identifier")

        if not IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError("Invalid identifier")

    def upsert(
        self,
        tenant_id,
        document_id,
        vector,
        text,
        classification="internal",
    ):

        self.validate_identifier(tenant_id)
        self.validate_identifier(document_id)

        validate_vector(
            vector,
            VECTOR_DIMENSIONS,
        )

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Document cannot be empty")

        if len(text) > MAX_DOCUMENT_CHARS:
            raise ValueError("Document size limit exceeded")

        if (
            not isinstance(classification, str)
            or classification not in ALLOWED_CLASSIFICATIONS
        ):
            raise ValueError("Invalid classification")

        try:
            return self.provider.upsert(
                tenant_id=tenant_id,
                document_id=document_id,
                vector=vector,
                text=text,
                classification=classification,
            )

        except Exception:
            raise VectorStoreError(
                "Document storage failed"
            ) from None

    def search(
        self,
        tenant_id,
        vector,
        limit=5,
    ):

        self.validate_identifier(tenant_id)

        validate_vector(
            vector,
            VECTOR_DIMENSIONS,
        )

        if (
            type(limit) is not int
            or not 1 <= limit <= MAX_SEARCH_LIMIT
        ):
            raise ValueError("Invalid search limit")

        try:
            results = self.provider.search(
                tenant_id=tenant_id,
                vector=vector,
                limit=limit,
            )

        except Exception:
            raise VectorStoreError(
                "Document retrieval failed"
            ) from None

        if not isinstance(results, list):
            raise VectorStoreError(
                "Invalid retrieval response"
            )

        if len(results) > limit:
            raise VectorStoreError(
                "Retrieval limit violation"
            )

        for result in results:

            if (
                not isinstance(result, dict)
                or result.get("tenant_id") != tenant_id
            ):
                raise VectorStoreError(
                    "Tenant isolation violation"
                )

        return results
