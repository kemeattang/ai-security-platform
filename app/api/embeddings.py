from functools import lru_cache

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.embeddings.service import (
    EmbeddingService,
    create_embedding_service,
    MAX_EMBEDDING_CHARS,
    MAX_BATCH_SIZE,
)
from app.embeddings.local import EmbeddingProviderError

router = APIRouter(
    prefix="/v1/embeddings",
    tags=["Embeddings"],
)


class EmbeddingRequest(BaseModel):
    text: str = Field(
        min_length=1,
        max_length=MAX_EMBEDDING_CHARS,
    )


class BatchEmbeddingRequest(BaseModel):
    texts: list[str] = Field(
        min_length=1,
        max_length=MAX_BATCH_SIZE,
    )


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    try:
        return create_embedding_service()
    except (EmbeddingProviderError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Embedding service unavailable",
        ) from None


@router.post("")
def generate_embedding(
    request: EmbeddingRequest,
    service: EmbeddingService = Depends(
        get_embedding_service
    ),
):
    try:
        return {
            "status": "completed",
            "result": service.embed(request.text),
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid embedding request or vector",
        ) from None

    except EmbeddingProviderError:
        raise HTTPException(
            status_code=502,
            detail="Embedding provider failed",
        ) from None


@router.post("/batch")
def generate_batch_embeddings(
    request: BatchEmbeddingRequest,
    service: EmbeddingService = Depends(
        get_embedding_service
    ),
):
    try:
        results = service.embed_batch(request.texts)

        return {
            "status": "completed",
            "count": len(results),
            "results": results,
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid embedding batch or vector",
        ) from None

    except EmbeddingProviderError:
        raise HTTPException(
            status_code=502,
            detail="Embedding provider failed",
        ) from None
