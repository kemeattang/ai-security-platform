import hashlib

from dataclasses import dataclass

from app.ingestion.validator import MAX_FILE_BYTES


DEFAULT_CHUNK_SIZE = 400
DEFAULT_OVERLAP = 80

MIN_CHUNK_SIZE = 100
MAX_CHUNK_SIZE = 800
MAX_CHUNKS = 512


class ChunkingError(ValueError):
    pass


@dataclass(frozen=True)
class DocumentChunk:

    index: int
    text: str
    start_offset: int
    end_offset: int
    sha256: str


def chunk_document(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> list[DocumentChunk]:

    if not isinstance(text, str) or not text.strip():
        raise ChunkingError(
            "Invalid document text"
        )

    if len(text) > MAX_FILE_BYTES:
        raise ChunkingError(
            "Document size limit exceeded"
        )

    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise ChunkingError(
            "Invalid document encoding"
        ) from None

    if len(encoded) > MAX_FILE_BYTES:
        raise ChunkingError(
            "Document size limit exceeded"
        )

    if (
        type(chunk_size) is not int
        or not MIN_CHUNK_SIZE
        <= chunk_size
        <= MAX_CHUNK_SIZE
    ):
        raise ChunkingError(
            "Invalid chunk size"
        )

    if (
        type(overlap) is not int
        or overlap < 0
        or overlap > chunk_size // 2
    ):
        raise ChunkingError(
            "Invalid chunk overlap"
        )

    chunks = []
    start = 0
    stride = chunk_size - overlap

    while start < len(text):

        end = min(
            start + chunk_size,
            len(text),
        )

        chunk_text = text[start:end]

        if chunk_text.strip():

            if len(chunks) >= MAX_CHUNKS:
                raise ChunkingError(
                    "Maximum chunk count exceeded"
                )

            chunk_hash = hashlib.sha256(
                chunk_text.encode("utf-8")
            ).hexdigest()

            chunks.append(
                DocumentChunk(
                    index=len(chunks),
                    text=chunk_text,
                    start_offset=start,
                    end_offset=end,
                    sha256=chunk_hash,
                )
            )

        if end == len(text):
            break

        start += stride

    return chunks
