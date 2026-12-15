"""Fenced deterministic embeddings on the shared worker. No external effects."""
import json
from hashlib import sha256
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from durable_worker import JobCommitted, JobFailure, WorkerUnavailable
from knowledge_ingestion import offline_embedding
from semantic_embeddings import EmbeddingScope, embed_attested, semantic_enabled


class StoredChunk(BaseModel):
    model_config=ConfigDict(extra="forbid")
    ordinal: int=Field(ge=0,le=63)
    content: str=Field(min_length=1,max_length=1024,repr=False)


class IngestContext(BaseModel):
    model_config=ConfigDict(extra="forbid")
    document_id: UUID
    revision: str=Field(pattern=r"^[0-9a-f]{64}$")
    chunks: list[StoredChunk]=Field(min_length=1,max_length=64,repr=False)


def make_knowledge_handler(rpc,store,worker_id,*,semantic=False):
    async def ingest(job):
        binding=store.binding(job,worker_id)
        context=IngestContext.model_validate_json(await rpc("read_knowledge_ingest",binding))
        if context.document_id!=job.resource_id or [c.ordinal for c in context.chunks]!=list(range(len(context.chunks))):
            raise JobFailure("INVALID_INGEST_CONTEXT")
        if sha256("".join(chunk.content for chunk in context.chunks).encode("utf-8")).hexdigest() != context.revision:
            raise JobFailure("KNOWLEDGE_SOURCE_REVISION_CHANGED")
        if semantic:
            if not semantic_enabled():
                raise JobFailure("SEMANTIC_EMBEDDING_DISABLED")
            try:
                batch=await embed_attested([c.content for c in context.chunks],query=False,
                    scope=EmbeddingScope(job_id=job.id,workspace_id=job.workspace_id,actor_id=job.actor_id,
                        document_id=context.document_id,source_revision=context.revision,
                        worker_id=worker_id,fence=binding["p_fence"]))
                vectors=batch.vectors
            except Exception:
                raise JobFailure("SEMANTIC_EMBEDDING_UNAVAILABLE",retryable=True) from None
            name="finish_attested_knowledge_ingest"
            extra={"p_evidence":batch.evidence.model_dump(mode="json",by_alias=True)}
        else:
            vectors=[offline_embedding(c.content) for c in context.chunks]
            name="finish_knowledge_ingest"
            extra={}
        code=json.loads(await rpc(name,{**binding,"p_revision":context.revision,"p_vectors":vectors,**extra}))
        if code!="SUCCEEDED":
            raise WorkerUnavailable("Knowledge commit outcome unknown")
        # SQL committed vectors and terminal job state atomically.
        raise JobCommitted()
    return ingest
