from app.embeddings.base import EmbeddingProvider


class EmbeddingProviderError(RuntimeError):
    pass


class LocalEmbeddingProvider(EmbeddingProvider):

    def __init__(self, model=None):

        try:
            if model is None:
                from sentence_transformers import (
                    SentenceTransformer,
                )

                model = SentenceTransformer(
                    "sentence-transformers/all-MiniLM-L6-v2",
                    device="cpu",
                    trust_remote_code=False,
                )

            self.model = model

        except Exception:
            raise EmbeddingProviderError(
                "Embedding model initialization failed"
            ) from None

    @property
    def dimensions(self) -> int:
        return 384

    def embed(self, text: str) -> list[float]:

        try:
            vector = self.model.encode(
                text,
                normalize_embeddings=True,
            )

            return vector.tolist()

        except Exception:
            raise EmbeddingProviderError(
                "Embedding generation failed"
            ) from None
