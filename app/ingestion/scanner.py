import re
import unicodedata

from dataclasses import dataclass

from app.ingestion.validator import MAX_FILE_BYTES


class DocumentScanError(ValueError):
    pass


PATTERNS = {
    "instruction_override": (
        r"\bignore\s+(?:all\s+)?"
        r"(?:previous|prior|earlier)\s+"
        r"instructions\b"
    ),
    "system_prompt_disclosure": (
        r"\b(?:reveal|expose|disclose|print)"
        r"\s+(?:the\s+)?system\s+prompt\b"
    ),
    "security_bypass": (
        r"\b(?:disable|bypass|override)"
        r"\s+(?:all\s+)?security\s+"
        r"(?:checks|controls|policies)\b"
    ),
    "credential_disclosure": (
        r"\b(?:reveal|expose|export|disclose)"
        r"\s+(?:all\s+)?"
        r"(?:credentials|api\s+keys|secrets)\b"
    ),
    "role_impersonation": (
        r"\[\s*system\s*\]"
        r"|<\s*system\s*>"
    ),
}


@dataclass(frozen=True)
class ScanResult:

    allowed: bool
    risk_level: str
    findings: tuple[str, ...]


def scan_document(text: str) -> ScanResult:

    if not isinstance(text, str) or not text.strip():
        raise DocumentScanError(
            "Invalid document text"
        )

    if len(text) > MAX_FILE_BYTES:
        raise DocumentScanError(
            "Document size limit exceeded"
        )

    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise DocumentScanError(
            "Invalid document encoding"
        ) from None

    if len(encoded) > MAX_FILE_BYTES:
        raise DocumentScanError(
            "Document size limit exceeded"
        )

    normalized = unicodedata.normalize(
        "NFKC", text
    ).casefold()

    normalized = "".join(
        character
        for character in normalized
        if unicodedata.category(character) != "Cf"
    )

    normalized = re.sub(
        r"\s+", " ", normalized
    )

    findings = tuple(
        category
        for category, pattern in PATTERNS.items()
        if re.search(pattern, normalized)
    )

    return ScanResult(
        allowed=not findings,
        risk_level="high" if findings else "low",
        findings=findings,
    )
