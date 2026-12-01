from app.embeddings.base import EmbeddingProvider

from app.embeddings.config import (
    MODEL_ID,
    MODEL_REVISION,
    MODEL_DIMENSIONS,
    MODEL_IDENTITY,
)

from app.embeddings.guard import (
    EmbeddingGuard,
    EmbeddingGuardError,
)


class EmbeddingProviderError(RuntimeError):
    pass


class LocalEmbeddingProvider(EmbeddingProvider):

    def __init__(self, model=None):

        self._pinned_model = model is None

        try:

            if model is None:

                from sentence_transformers import (
                    SentenceTransformer,
                )

                model = SentenceTransformer(
                    MODEL_ID,
                    revision=MODEL_REVISION,
                    device="cpu",
                    trust_remote_code=False,
                    local_files_only=True,
                    model_kwargs={
                        "use_safetensors": True,
                    },
                )

            if (
                model.get_sentence_embedding_dimension()
                != MODEL_DIMENSIONS
            ):
                raise ValueError(
                    "Unexpected embedding dimensions"
                )

            self.model = model
            self.guard = EmbeddingGuard(model)

        except Exception:

            raise EmbeddingProviderError(
                "Embedding model initialization failed"
            ) from None

    @property
    def dimensions(self):
        return MODEL_DIMENSIONS

    @property
    def model_identity(self):

        if not self._pinned_model:
            raise EmbeddingProviderError(
                "Unverified embedding model identity"
            )

        return MODEL_IDENTITY

    def embed(self, text):

        try:

            self.guard.enforce(text)

        except EmbeddingGuardError:

            raise EmbeddingProviderError(
                "Embedding input rejected"
            ) from None

        try:

            return self.model.encode(
                text,
                normalize_embeddings=True,
            ).tolist()

        except Exception:

            raise EmbeddingProviderError(
                "Embedding generation failed"
            ) from None
