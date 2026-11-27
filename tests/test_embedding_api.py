import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.embeddings import get_embedding_service
from app.embeddings.mock import MockEmbeddingProvider
from app.embeddings.service import EmbeddingService


@pytest.fixture
def client():
    app.dependency_overrides[get_embedding_service] = (
        lambda: EmbeddingService(MockEmbeddingProvider())
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(
        get_embedding_service, None
    )


def test_single_embedding(client):
    response = client.post(
        "/v1/embeddings",
        json={"text": "Kubernetes security"},
    )

    assert response.status_code == 200

    result = response.json()["result"]

    assert result["dimensions"] == 384
    assert len(result["embedding"]) == 384


def test_batch_embeddings(client):
    response = client.post(
        "/v1/embeddings/batch",
        json={"texts": ["AWS", "Kubernetes"]},
    )

    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_empty_input(client):
    response = client.post(
        "/v1/embeddings",
        json={"text": ""},
    )

    assert response.status_code == 422


def test_whitespace_input(client):
    response = client.post(
        "/v1/embeddings",
        json={"text": "   "},
    )

    assert response.status_code == 400


def test_excessive_input(client):
    response = client.post(
        "/v1/embeddings",
        json={"text": "a" * 1001},
    )

    assert response.status_code == 422


def test_excessive_batch(client):
    response = client.post(
        "/v1/embeddings/batch",
        json={"texts": ["AWS"] * 17},
    )

    assert response.status_code == 422


def test_empty_batch(client):
    response = client.post(
        "/v1/embeddings/batch",
        json={"texts": []},
    )

    assert response.status_code == 422


def test_invalid_batch_item(client):
    response = client.post(
        "/v1/embeddings/batch",
        json={"texts": ["AWS", ""]},
    )

    assert response.status_code == 400
