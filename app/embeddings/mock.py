import hashlib
import math

from app.embeddings.base import EmbeddingProvider


class MockEmbeddingProvider(EmbeddingProvider):

    @property
    def dimensions(self) -> int:
        return 384

    def embed(self, text: str) -> list[float]:

        digest = hashlib.shake_256(
            text.encode("utf-8")
        ).digest(self.dimensions)

        vector = [
            (value / 127.5) - 1.0
            for value in digest
        ]

        norm = math.sqrt(
            sum(value * value for value in vector)
        )

        return [value / norm for value in vector]
