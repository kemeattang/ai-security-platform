import hashlib
import re

from dataclasses import dataclass
from pathlib import PurePath


MAX_FILE_BYTES = 100 * 1024

ALLOWED_EXTENSIONS = {
    ".txt",
    ".md",
}

FILENAME_PATTERN = re.compile(
    r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}"
)


class DocumentValidationError(ValueError):
    pass


@dataclass(frozen=True)
class ValidatedDocument:

    filename: str
    text: str
    size_bytes: int
    sha256: str


def validate_document(
    filename: str,
    content: bytes,
) -> ValidatedDocument:

    if (
        not isinstance(filename, str)
        or not FILENAME_PATTERN.fullmatch(filename)
        or ".." in filename
    ):
        raise DocumentValidationError(
            "Invalid filename"
        )

    extension = PurePath(
        filename
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise DocumentValidationError(
            "Unsupported file type"
        )

    if not isinstance(content, bytes):
        raise DocumentValidationError(
            "Invalid document content"
        )

    if not content:
        raise DocumentValidationError(
            "Document cannot be empty"
        )

    if len(content) > MAX_FILE_BYTES:
        raise DocumentValidationError(
            "Document size limit exceeded"
        )

    try:
        text = content.decode(
            "utf-8",
            errors="strict",
        )

    except UnicodeDecodeError:
        raise DocumentValidationError(
            "Invalid document encoding"
        ) from None

    if any(
        (
            ord(character) < 32
            and character not in "\n\r\t"
        )
        or 127 <= ord(character) <= 159
        for character in text
    ):
        raise DocumentValidationError(
            "Invalid control characters"
        )

    if not text.strip():
        raise DocumentValidationError(
            "Document cannot be empty"
        )

    document_hash = hashlib.sha256(
        content
    ).hexdigest()

    return ValidatedDocument(
        filename=filename,
        text=text,
        size_bytes=len(content),
        sha256=document_hash,
    )
