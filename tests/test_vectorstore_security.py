import pytest

from unittest.mock import Mock

from app.vectorstore.base import (
    VectorStoreError,
)

from app.vectorstore.service import (
    VectorStoreService,
)


VECTOR = [1.0] + [0.0] * 383


@pytest.fixture
def provider():
    return Mock()


@pytest.fixture
def service(provider):
    return VectorStoreService(provider)


@pytest.mark.parametrize("tenant", [
    "",
    None,
    "tenant/a",
    "../tenant-b",
    "tenant a",
    "a" * 65,
])
def test_invalid_tenant(service, provider, tenant):

    with pytest.raises(ValueError):
        service.search(tenant, VECTOR)

    provider.search.assert_not_called()


@pytest.mark.parametrize("limit", [
    0,
    -1,
    11,
    True,
    1.5,
    "5",
])
def test_invalid_limit(service, provider, limit):

    with pytest.raises(ValueError):
        service.search(
            "tenant-a",
            VECTOR,
            limit=limit,
        )

    provider.search.assert_not_called()


@pytest.mark.parametrize("vector", [
    [],
    [1.0],
    [0.0] * 384,
    [float("nan")] + [0.0] * 383,
    [float("inf")] + [0.0] * 383,
    [True] + [0.0] * 383,
])
def test_invalid_vector(service, provider, vector):

    with pytest.raises(ValueError):
        service.search(
            "tenant-a",
            vector,
        )

    provider.search.assert_not_called()


@pytest.mark.parametrize("text", [
    "",
    "   ",
    None,
    "x" * 1001,
])
def test_invalid_document(service, provider, text):

    with pytest.raises(ValueError):
        service.upsert(
            "tenant-a",
            "doc-001",
            VECTOR,
            text,
        )

    provider.upsert.assert_not_called()


def test_invalid_classification(service, provider):

    with pytest.raises(ValueError):
        service.upsert(
            "tenant-a",
            "doc-001",
            VECTOR,
            "Document",
            classification="unknown",
        )

    provider.upsert.assert_not_called()


def test_invalid_document_identifier(service, provider):

    with pytest.raises(ValueError):
        service.upsert(
            "tenant-a",
            "../doc-001",
            VECTOR,
            "Document",
        )

    provider.upsert.assert_not_called()


def test_cross_tenant_backend_response(service, provider):

    provider.search.return_value = [
        {
            "tenant_id": "tenant-a",
            "text": "Authorized document",
        },
        {
            "tenant_id": "tenant-b",
            "text": "Unauthorized confidential document",
        },
    ]

    with pytest.raises(
        VectorStoreError,
        match="Tenant isolation violation",
    ):
        service.search(
            "tenant-a",
            VECTOR,
        )


def test_missing_tenant_metadata(service, provider):

    provider.search.return_value = [
        {"text": "Document without tenant metadata"}
    ]

    with pytest.raises(
        VectorStoreError,
        match="Tenant isolation violation",
    ):
        service.search("tenant-a", VECTOR)


def test_malformed_backend_response(service, provider):

    provider.search.return_value = {
        "tenant_id": "tenant-a"
    }

    with pytest.raises(
        VectorStoreError,
        match="Invalid retrieval response",
    ):
        service.search("tenant-a", VECTOR)


def test_malformed_backend_record(service, provider):

    provider.search.return_value = [
        "invalid-record"
    ]

    with pytest.raises(VectorStoreError):
        service.search("tenant-a", VECTOR)


def test_backend_limit_violation(service, provider):

    provider.search.return_value = [
        {"tenant_id": "tenant-a"},
        {"tenant_id": "tenant-a"},
    ]

    with pytest.raises(
        VectorStoreError,
        match="Retrieval limit violation",
    ):
        service.search(
            "tenant-a",
            VECTOR,
            limit=1,
        )


def test_search_error_sanitization(service, provider):

    provider.search.side_effect = RuntimeError(
        "Database failed: synthetic-secret-123"
    )

    with pytest.raises(VectorStoreError) as error:
        service.search("tenant-a", VECTOR)

    assert "synthetic-secret-123" not in str(error.value)
    assert str(error.value) == "Document retrieval failed"


def test_upsert_error_sanitization(service, provider):

    provider.upsert.side_effect = RuntimeError(
        "Connection failed: synthetic-secret-123"
    )

    with pytest.raises(VectorStoreError) as error:
        service.upsert(
            "tenant-a",
            "doc-001",
            VECTOR,
            "Test document",
        )

    assert "synthetic-secret-123" not in str(error.value)
    assert str(error.value) == "Document storage failed"


def test_tenant_forwarded_to_provider(service, provider):

    provider.search.return_value = []

    service.search(
        "tenant-a",
        VECTOR,
        limit=3,
    )

    provider.search.assert_called_once_with(
        tenant_id="tenant-a",
        vector=VECTOR,
        limit=3,
    )
