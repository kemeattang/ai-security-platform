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
