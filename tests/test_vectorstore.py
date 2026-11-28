import pytest

from app.vectorstore.mock import (
    MockVectorStoreProvider,
)

from app.vectorstore.service import (
    VectorStoreService,
)


VECTOR = [1.0] + [0.0] * 383

SECOND_VECTOR = [0.0, 1.0] + [0.0] * 382


@pytest.fixture
def service():
    return VectorStoreService(
        MockVectorStoreProvider()
    )


def test_document_upsert(service):

    point_id = service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Kubernetes security",
    )

    assert isinstance(point_id, str)
    assert point_id


def test_document_retrieval(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Kubernetes security",
    )

    results = service.search(
        "tenant-a",
        VECTOR,
    )

    assert len(results) == 1
    assert results[0]["document_id"] == "doc-001"


def test_tenant_isolation(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Tenant A document",
    )

    service.upsert(
        "tenant-b",
        "doc-002",
        VECTOR,
        "Tenant B document",
    )

    results = service.search(
        "tenant-a",
        VECTOR,
    )

    assert len(results) == 1
    assert results[0]["tenant_id"] == "tenant-a"


def test_unknown_tenant(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Private document",
    )

    assert service.search(
        "unknown-tenant",
        VECTOR,
    ) == []


def test_same_document_id_different_tenants(service):

    first = service.upsert(
        "tenant-a",
        "shared-id",
        VECTOR,
        "Tenant A content",
    )

    second = service.upsert(
        "tenant-b",
        "shared-id",
        VECTOR,
        "Tenant B content",
    )

    assert first != second

    assert service.search(
        "tenant-a", VECTOR
    )[0]["text"] == "Tenant A content"

    assert service.search(
        "tenant-b", VECTOR
    )[0]["text"] == "Tenant B content"


def test_idempotent_upsert(service):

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


def test_similarity_ranking(service):

    service.upsert(
        "tenant-a",
        "relevant",
        VECTOR,
        "Relevant document",
    )

    service.upsert(
        "tenant-a",
        "unrelated",
        SECOND_VECTOR,
        "Unrelated document",
    )

    results = service.search(
        "tenant-a", VECTOR
    )

    assert results[0]["document_id"] == "relevant"
    assert results[0]["score"] > results[1]["score"]


def test_search_limit(service):

    for index in range(5):

        service.upsert(
            "tenant-a",
            f"doc-{index}",
            VECTOR,
            "Test document",
        )

    results = service.search(
        "tenant-a",
        VECTOR,
        limit=2,
    )

    assert len(results) == 2


def test_classification_metadata(service):

    service.upsert(
        "tenant-a",
        "doc-001",
        VECTOR,
        "Sensitive document",
        classification="confidential",
    )

    results = service.search(
        "tenant-a", VECTOR
    )

    assert results[0]["classification"] == "confidential"
