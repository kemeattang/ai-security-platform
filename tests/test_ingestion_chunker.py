import hashlib

import pytest

from app.ingestion.chunker import (
    chunk_document,
    ChunkingError,
)


@pytest.mark.parametrize(
    "text,size,overlap",
    [
        ("", 400, 80),
        ("   ", 400, 80),
        (None, 400, 80),
        ("test", 0, 0),
        ("test", -100, 0),
        ("test", 1000, 80),
        ("test", 400, -1),
        ("test", 400, 300),
        ("test", True, 0),
        ("test", 400, True),
        ("x" * 102401, 400, 80),
        ("x" * 100000, 100, 50),
        ("\ud800", 400, 80),
        ("🚀" * 30000, 400, 80),
    ],
)
def test_invalid_chunking_inputs(
    text, size, overlap
):
    with pytest.raises(ChunkingError):
        chunk_document(
            text,
            chunk_size=size,
            overlap=overlap,
        )


def test_chunk_size():
    chunks = chunk_document("x" * 2720)

    assert len(chunks) == 9
    assert all(
        len(chunk.text) <= 400
        for chunk in chunks
    )


def test_chunk_overlap():
    text = "0123456789" * 200
    chunks = chunk_document(text)

    for previous, current in zip(
        chunks, chunks[1:]
    ):
        assert (
            previous.end_offset
            - current.start_offset
        ) == 80

        assert (
            previous.text[-80:]
            == current.text[:80]
        )


def test_source_offsets():
    text = "Kubernetes security. " * 100

    for chunk in chunk_document(text):
        assert chunk.text == text[
            chunk.start_offset:chunk.end_offset
        ]


def test_chunk_hash():
    chunks = chunk_document(
        "Secure AI document ingestion."
    )

    for chunk in chunks:
        expected = hashlib.sha256(
            chunk.text.encode("utf-8")
        ).hexdigest()

        assert chunk.sha256 == expected


def test_deterministic_chunking():
    text = "AWS cloud security. " * 100

    assert (
        chunk_document(text)
        == chunk_document(text)
    )


def test_short_document():
    chunks = chunk_document(
        "Kubernetes security."
    )

    assert len(chunks) == 1
    assert chunks[0].start_offset == 0
    assert chunks[0].text == "Kubernetes security."


def test_complete_coverage():
    text = "x" * 2720
    chunks = chunk_document(text)

    reconstructed = chunks[0].text

    for chunk in chunks[1:]:
        reconstructed += chunk.text[80:]

    assert reconstructed == text
