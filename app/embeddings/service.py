import os

from app.embeddings.base import EmbeddingProvider
from app.embeddings.mock import MockEmbeddingProvider
from app.embeddings.similarity import validate_vector


MAX_EMBEDDING_CHARS = 1000
MAX_BATCH_SIZE = 16


class EmbeddingService:

    def __init__(self, provider: EmbeddingProvider):
        self.provider = provider

    def validate_text(self, text: str) -> None:

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text cannot be empty")

        if len(text) > MAX_EMBEDDING_CHARS:
            raise ValueError("Embedding input limit exceeded")

    def embed(self, text: str) -> dict:

        self.validate_text(text)

        vector = self.provider.embed(text)

        validate_vector(
            vector,
            self.provider.dimensions,
        )

        return {
            "provider": type(self.provider).__name__,
            "dimensions": self.provider.dimensions,
            "embedding": vector,
        }

    def embed_batch(self, texts: list[str]) -> list[dict]:

        if not isinstance(texts, list) or not texts:
            raise ValueError("Invalid embedding batch")

        if len(texts) > MAX_BATCH_SIZE:
            raise ValueError("Embedding batch limit exceeded")

        for text in texts:
            self.validate_text(text)

        return [self.embed(text) for text in texts]


def create_embedding_service() -> EmbeddingService:

    provider_name = os.getenv(
        "EMBEDDING_PROVIDER", "mock"
    ).lower().strip()

    if provider_name == "mock":
        provider = MockEmbeddingProvider()

    elif provider_name == "local":
        from app.embeddings.local import (
            LocalEmbeddingProvider,
        )

        provider = LocalEmbeddingProvider()

    else:
        raise ValueError("Unsupported embedding provider")

    return EmbeddingService(provider)
