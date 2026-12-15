"""Private CPU embeddings, loaded only from an operator-attested local snapshot."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from hashlib import sha256
from threading import Lock

from fastapi import FastAPI, HTTPException

from semantic_artifacts import load_attestation
from semantic_embeddings import (
    EmbeddingBatch, EmbeddingEvidence, EmbeddingRequest, embedding_identity,
    request_digest, validate_vectors, vectors_digest,
)


@asynccontextmanager
async def lifespan(app):
    attestation = load_attestation()
    from sentence_transformers import SentenceTransformer

    version, manifest, revision = embedding_identity()
    model = SentenceTransformer(str(attestation.root), device="cpu", truncate_dim=256,
                                local_files_only=True, trust_remote_code=False,
                                model_kwargs={"use_safetensors": True})
    model.eval()
    if model.max_seq_length != attestation.manifest.max_sequence_tokens:
        raise RuntimeError("Loaded semantic context differs from the approved artifact")
    if any(model.prompts.get(kind) != prompt for kind, prompt in attestation.prompts.items()):
        raise RuntimeError("Loaded semantic prompts differ from the approved artifact")
    attestation.assert_unchanged()
    app.state.model = model
    app.state.attestation = attestation
    app.state.identity = (version, manifest, revision)
    app.state.lock = Lock()
    yield
    del app.state.model


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health():
    try:
        app.state.attestation.assert_unchanged()
    except Exception:
        raise HTTPException(503, "Embedding artifact unavailable") from None
    return {"status": "ready"}


@app.post("/embed", response_model=EmbeddingBatch)
def embeddings(body: EmbeddingRequest):
    if (body.version, body.manifest_sha256, body.model_revision) != app.state.identity:
        raise HTTPException(400, "Invalid embedding artifact binding")
    if not app.state.lock.acquire(blocking=False):
        raise HTTPException(503, "Embedding capacity exhausted")
    try:
        attestation = app.state.attestation
        attestation.assert_unchanged()
        # The approved graph has no Router or custom modules. Use its reviewed
        # query/document prefix explicitly, then disable encode's implicit
        # default prompt so the tokenizer and encoder receive the same text.
        prepared = [(attestation.prompts[body.kind] + text).strip() for text in body.texts]
        tokenized = app.state.model.tokenizer(prepared, add_special_tokens=True,
                                             truncation=False, padding=False,
                                             return_attention_mask=False)
        input_tokens = [len(ids) for ids in tokenized["input_ids"]]
        if (len(input_tokens) != len(prepared)
                or any(not 1 <= count <= attestation.manifest.max_sequence_tokens for count in input_tokens)):
            raise ValueError("Embedding input exceeds the loaded tokenizer context")
        result = app.state.model.encode(prepared, prompt="", batch_size=8,
                                        normalize_embeddings=True, convert_to_numpy=True,
                                        show_progress_bar=False).tolist()
        vectors = validate_vectors([[round(float(x), 8) for x in row] for row in result], len(body.texts))
        attestation.assert_unchanged()
        evidence = EmbeddingEvidence.model_validate({
            "schema": "thinkframe.semantic-evidence.v2", "version": body.version,
            "manifest_sha256": body.manifest_sha256, "model_revision": body.model_revision,
            "dimensions": 256, "kind": body.kind, "scope": body.scope,
            "request_digest": request_digest(body),
            "text_digests": [sha256(text.encode("utf-8")).hexdigest() for text in body.texts],
            "vectors_digest": vectors_digest(vectors), "input_tokens": input_tokens,
            "created_at": datetime.now(timezone.utc),
        })
        return EmbeddingBatch(evidence=evidence, vectors=vectors)
    except Exception:
        raise HTTPException(503, "Embedding unavailable") from None
    finally:
        app.state.lock.release()

