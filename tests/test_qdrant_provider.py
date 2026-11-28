import pytest

from qdrant_client import QdrantClient, models

from app.vectorstore.qdrant import (
    QdrantVectorStoreProvider,
)

from app.vectorstore.service import (
    VectorStoreService,
)


VECTOR = [1.0] + [0.0] * 383


@pytest.fixture
def service():

    client = QdrantClient(":memory:")

    client.create_collection(
        collection_name="test_collection",
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE,
        ),
    )

    provider = QdrantVectorStoreProvider(
        client,
        collection_name="test_collection",
    )

    yield VectorStoreService(provider)

    client.close()


def test_qdrant_upsert_and_search(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Kubernetes document",
    )

    results = service.search(
        "tenant-a", VECTOR
    )

    assert len(results) == 1
    assert results[0]["document_id"] == "doc-001"


def test_qdrant_tenant_isolation(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Tenant A document",
    )

    service.upsert(
        "tenant-b",
        "doc-001",
        VECTOR,
        "Tenant B document",
    )

    for tenant in ["tenant-a", "tenant-b"]:

        results = service.search(
            tenant,
            VECTOR,
        )

        assert len(results) == 1
        assert results[0]["tenant_id"] == tenant


def test_qdrant_unknown_tenant(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Private document",
    )

    assert service.search(
        "unknown-tenant", VECTOR
    ) == []


def test_qdrant_idempotent_upsert(service):

    first = service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Original content",
    )

    second = service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Updated content",
    )

    assert first == second

    results = service.search(
        "tenant-a", VECTOR
    )

    assert len(results) == 1
    assert results[0]["text"] == "Updated content"
