# AI Security Platform — Portable Starter (v0.3)


## Setup (macOS/Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m uvicorn app.main:app --reload
```

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -v
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs . No API key required. Never commit real secrets.

---

## Day 7 — Secure Vector Database and Tenant Isolation

### Objective

Implement a secure vector storage layer using Qdrant,
with tenant isolation, vector validation, resource limits,
and fail-closed security enforcement.

### Implementation

- Deployed Qdrant v1.13.6 using Docker Compose.
- Configured API key authentication and persistent storage.
- Restricted database exposure to localhost.
- Created a 384-dimensional vector collection.
- Configured cosine similarity for semantic retrieval.
- Created a tenant_id keyword payload index.
- Indexed four synthetic documents across two tenants.
- Implemented mock and Qdrant vector storage providers.
- Implemented a reusable VectorStoreService.
- Enforced mandatory tenant-scoped retrieval.
- Implemented deterministic tenant-scoped document UUIDs.
- Added input validation and sanitized provider exceptions.
- Implemented fail-closed response validation.

### Architecture

    Future RAG Application
              |
       Embedding Service
              |
       VectorStoreService
              |
       Security Validation
              |
       VectorStoreProvider
          /          \
    Mock Provider   Qdrant Provider
                          |
                    Qdrant Database
                          |
                 Tenant-scoped Results
                          |
                 Response Validation
                          |
                   Authorized Results

### Database Configuration

| Configuration | Value |
|---|---|
| Database | Qdrant v1.13.6 |
| Python client | qdrant-client v1.13.3 |
| Collection | knowledge_base |
| Embedding dimensions | 384 |
| Distance metric | Cosine |
| Tenant index | Keyword |
| Authentication | API key |
| Network binding | 127.0.0.1:6333 |
| Storage | Persistent Docker volume |
| Maximum search results | 10 |
| Maximum document size | 1000 characters |

### Security Controls

| Control | Implementation |
|---|---|
| Tenant isolation | Mandatory tenant_id filtering |
| Document overwrite protection | Tenant-scoped deterministic UUIDs |
| Identifier validation | Strict alphanumeric identifier rules |
| Vector validation | Dimensions, finite values, nonzero magnitude |
| Resource protection | Document size and search limits |
| Response validation | Reject cross-tenant records |
| Error sanitization | Prevent provider exception disclosure |
| Secret management | Local environment file excluded from Git |
| Classification | Public, internal, confidential metadata |

### Verified Tenant Isolation

| Tenant | Expected | Actual | Status |
|---|---:|---:|---|
| tenant-a | 2 | 2 | PASS |
| tenant-b | 2 | 2 | PASS |
| unknown-tenant | 0 | 0 | PASS |

All three scenarios passed against the running Qdrant database.

### Automated Test Results

| Test Suite | Passed |
|---|---:|
| Existing application tests | 78 |
| Vector storage functionality | 9 |
| Adversarial security tests | 32 |
| Qdrant adapter integration | 4 |
| Total | 123 |

Verified results:

- 123 automated tests passed in 2.72 seconds.
- 45 new automated tests introduced.
- All six manual input security scenarios passed.
- All three live tenant retrieval scenarios passed.
- Python dependency validation passed.
- No broken Python requirements detected.

### Project Structure

    app/vectorstore/
        __init__.py
        base.py
        mock.py
        qdrant.py
        service.py

    infrastructure/qdrant/
        compose.yaml
        .env.example

    tests/
        test_vectorstore.py
        test_vectorstore_security.py
        test_qdrant_provider.py

    requirements-day7.txt

### OWASP LLM Security Alignment

| OWASP Risk | Relevant Control |
|---|---|
| LLM02 - Sensitive Information Disclosure | Tenant isolation and sanitized errors |
| LLM04 - Data and Model Poisoning | Initial input and vector validation |
| LLM08 - Vector and Embedding Weaknesses | Tenant-scoped retrieval |
| LLM10 - Unbounded Consumption | Document size and search limits |

These controls provide partial mitigation, not complete
protection against the listed risks.

### Production Security Considerations

- Implement TLS encryption for Qdrant connections.
- Derive tenant identity from authenticated server-side context.
- Enforce document-level and classification-based authorization.
- Implement cloud-backed secrets management and rotation.
- Enforce embedding model and collection compatibility.
- Implement database backup and recovery.
- Add dependency and container vulnerability scanning.
- Implement security monitoring and audit logging.
- Introduce document poisoning defenses.
- Implement rate limiting and resource quotas.

The current implementation is intended for local development
and is not yet production-ready.

### Key Security Takeaway

Vector similarity is not authorization.

Semantic relevance must never determine whether a user is
authorized to access a document. Access control must be enforced
independently of the embedding model and vector search ranking.

### Next Milestone

Day 8 - Secure Document Ingestion:

- Document validation.
- Secure document chunking.
- Metadata and provenance enforcement.
- Embedding model compatibility.
- Document poisoning prevention.
- Secure ingestion into Qdrant.


## Day 8 - Secure Document Ingestion

### Objective

Implement a security-focused document ingestion pipeline
for a multi-tenant Retrieval-Augmented Generation platform.

### Architecture

Document Upload
    -> Document Validation
    -> Security Scanner
    -> Secure Chunking
    -> Embedding Token Guard
    -> Pinned Local Embedding Model
    -> Vector Validation
    -> Qdrant Batch Storage

### Implemented Security Controls

- TXT and Markdown document allowlist.
- Maximum document size of 100 KiB.
- Filename and path traversal validation.
- Strict UTF-8 decoding and control character rejection.
- Heuristic indirect prompt injection detection.
- Unicode normalization during security scanning.
- Bounded document chunking with overlap.
- SHA-256 document and chunk fingerprints.
- Model-specific embedding token enforcement.
- Immutable Hugging Face model revision.
- Offline model loading.
- Safetensors weight loading.
- Remote model code disabled.
- Embedding dimension and finite-value validation.
- Dedicated model-specific Qdrant collection.
- Tenant-scoped deterministic point identifiers.
- Document version tracking.
- Pre-write embedding validation.
- Sanitized application errors.
- Source filename and character-offset provenance.

### Embedding Model Configuration

- Model: sentence-transformers/all-MiniLM-L6-v2
- Revision: 1110a243fdf4706b3f48f1d95db1a4f5529b4d41
- Dimensions: 384
- Maximum sequence length: 256 tokens
- Normalized embeddings: enabled
- Remote code: disabled
- Local-only loading: enabled

### Vector Database

Collection: knowledge_base_minilm_1110a243_v1

Payload indexes:

- tenant_id
- document_id
- document_sha256
- chunk_sha256
- classification
- model_identity
- chunk_index

The original knowledge_base collection is preserved.

### Verified Test Results

- Secure chunker: 21 automated tests.
- Document scanner: 27 automated tests.
- Embedding guard: 26 automated tests.
- Secure embedding provider: 10 automated tests.
- Ingestion integration: 34 automated tests.
- New automated tests: 118.
- Total regression tests: 241 passed.
- Regression execution time: 3.49 seconds.
- Live adversarial ingestion scenarios: 11 passed.
- Real-model token boundary scenarios: 5 passed.
- Tenant-scoped retrieval scenarios: 3 passed.
- Dependency compatibility: no broken requirements.

Two synthetic documents were successfully ingested
into three vector points across two tenants.

All three stored chunk hashes were verified.

Rejected adversarial documents did not increase
the database point count.

### OWASP Top 10 for LLM Applications (2025)

This implementation contributes to mitigating:

- LLM01: Prompt Injection.
- LLM03: Supply Chain.
- LLM04: Data and Model Poisoning.
- LLM08: Vector and Embedding Weaknesses.
- LLM10: Unbounded Consumption.

These controls provide partial mitigation and do not
constitute complete OWASP compliance.

### Known Limitations

- Prompt injection scanning is heuristic.
- Tenant identity is not yet authenticated.
- Classification-based authorization is not implemented.
- Batch storage is not guaranteed to be transactional.
- Old document versions remain stored.
- Duplicate ingestion can overwrite metadata.
- Model artifacts are not independently authenticated.
- Dependency vulnerability assessment remains pending.
- Qdrant uses localhost HTTP for development.
- Production deployment requires TLS and stronger access controls.

### Running Tests

    python -m pytest -q
    python -m pip check

### Next Milestone

Day 9 - Secure Retrieval-Augmented Generation (RAG).
