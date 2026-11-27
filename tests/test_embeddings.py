import math
from unittest.mock import Mock

import pytest

from app.embeddings.mock import MockEmbeddingProvider
from app.embeddings.service import (
    EmbeddingService,
    create_embedding_service,
)
from app.embeddings.similarity import (
    cosine_similarity,
    validate_vector,
)


@pytest.fixture
def service():
    return EmbeddingService(MockEmbeddingProvider())


def test_embedding_dimensions(service):
    result = service.embed("Kubernetes")
    assert result["dimensions"] == 384
    assert len(result["embedding"]) == 384


def test_embedding_deterministic(service):
    assert service.embed("AWS") == service.embed("AWS")


def test_embedding_normalized(service):
    vector = service.embed("Terraform")["embedding"]
    assert math.hypot(*vector) == pytest.approx(1.0)


@pytest.mark.parametrize("text", ["", " ", None, 123])
def test_invalid_input(service, text):
    with pytest.raises(ValueError):
        service.embed(text)


def test_input_limit(service):
    with pytest.raises(ValueError):
        service.embed("a" * 1001)


def test_batch_limit(service):
    with pytest.raises(ValueError):
        service.embed_batch(["AWS"] * 17)


def test_valid_batch(service):
    results = service.embed_batch(["AWS", "Kubernetes"])
    assert len(results) == 2


def test_empty_batch(service):
    with pytest.raises(ValueError):
        service.embed_batch([])


def test_invalid_batch_type(service):
    with pytest.raises(ValueError):
        service.embed_batch("AWS")


def test_identical_vectors():
    assert cosine_similarity(
        [1.0, 0.0], [1.0, 0.0]
    ) == pytest.approx(1.0)


def test_orthogonal_vectors():
    assert cosine_similarity(
        [1.0, 0.0], [0.0, 1.0]
    ) == pytest.approx(0.0)


def test_opposite_vectors():
    assert cosine_similarity(
        [1.0, 0.0], [-1.0, 0.0]
    ) == pytest.approx(-1.0)


@pytest.mark.parametrize("vector", [
    [float("nan"), 1.0],
    [float("inf"), 1.0],
    [0.0, 0.0],
    ["invalid", 1.0],
    [True, 1.0],
])
def test_invalid_vectors(vector):
    with pytest.raises(ValueError):
        validate_vector(vector, 2)


def test_dimension_mismatch():
    with pytest.raises(ValueError):
        validate_vector([1.0], 384)


def test_blocked_input_never_calls_provider():
    provider = Mock()
    service = EmbeddingService(provider)

    with pytest.raises(ValueError):
        service.embed("a" * 1001)

    provider.embed.assert_not_called()


def test_invalid_batch_never_calls_provider():
    provider = Mock()
    service = EmbeddingService(provider)

    with pytest.raises(ValueError):
        service.embed_batch(["valid", ""])

    provider.embed.assert_not_called()


def test_invalid_provider_output():
    provider = Mock()
    provider.dimensions = 384
    provider.embed.return_value = [1.0]

    service = EmbeddingService(provider)

    with pytest.raises(ValueError):
        service.embed("AWS")


def test_default_provider(monkeypatch):
    monkeypatch.delenv("EMBEDDING_PROVIDER", raising=False)

    service = create_embedding_service()

    assert isinstance(
        service.provider, MockEmbeddingProvider
    )


def test_unsupported_provider(monkeypatch):
    monkeypatch.setenv("EMBEDDING_PROVIDER", "invalid")

    with pytest.raises(ValueError):
        create_embedding_service()
