# Graph operation integration continuation

## Baseline and boundaries

PR #90 remains the open delivery target on `feat/thinkframe-autonomous-integration` against `Develop`. The latest remote head was reconciled before these source updates; see the newest resume checkpoint in `INTEGRATION_IMPLEMENTATION.md`. PR #92 migration-repair work is merged and preserved.

PostgreSQL remains the execution authority. Existing route roots, route legs, route decisions, durable jobs, workflow progress, neural media jobs, and quota/token reservations remain authoritative. No second scheduler queue, tool runtime, knowledge store, media queue, or authorization ledger was introduced.

## Source implemented

The existing bounded reviewed DAG now supports multiple independent roots, multiple predecessors, intermediate joins, conditional branches, terminal fan-in, explicit skipped/blocked/failed/released states, and bounded partial synthesis. The server enforces a 15-node graph and per-node predecessor ceilings. Exact dependency receipts are re-read and fenced at submission/dispatch. The projection distinguishes pending and uncertain ancestors; uncertain reservations and unresolved effects cannot silently become partial-success inputs.

Pure Rust tool and bound knowledge nodes reuse the existing durable workflow queue, checkpoint, worker fence, Rust tool registry and knowledge document/chunk store. Knowledge retrieval executes under the active workflow worker/fence and actor/workspace visibility. Rust tool execution is gated independently from knowledge retrieval: the workflow worker can serve knowledge-only graph jobs when the Rust tool service is disabled, while a disabled pure tool fails closed without retrying.

Registered neural media graph nodes reuse the existing private neural-media job and artifact infrastructure. The reviewed media request binds the graph revision, node definition, released sources, registered model/device route, exact private source and optional caption source, generation settings, delay and deadline. The dispatch guard rechecks the immutable review and source receipts under the worker fence.

The graph operation admission and dispatch migrations are:

- `20261215000200_graph_operation_admission.sql`
- `20261215000300_graph_dispatch_projection.sql`

The source migration collision remains target-specific and history-aware. The connected hosted project has no recorded 66000 entry; its safe staging map is documented in `MIGRATION_66000_RECONCILIATION.md`. The two original 66000 SQL files remain byte-for-byte preserved in the source tree because local and other database histories have not been established. No migration was applied.

The graph operation review and approval interface is now integrated across all five application surfaces:

- Next.js: exact registered media deployment, private source and optional caption selection, re-preview with the same objective/node identity, and explicit final approval.
- Python-rendered web: equivalent private media selection and exact payload-bound approval forms.
- Tauri: native select controls and confirmation for exact media route/source/caption.
- SwiftUI: native deployment/source/caption pickers and stable request identity across selection preview.
- Jetpack Compose: native deployment/source/caption selection and exact approval.

All clients also display the current graph's conditions, dependency states, skipped/blocked/uncertain information where returned, and exact tool/knowledge review. Clients remain presentation-only; the backend and SQL contracts are authoritative.

Node and specialist-branch cancellation now use the existing actor/workspace-scoped `cancel_durable_job` RPC. Branch cancellation walks the reviewed graph's descendants in reverse topological order, cancels active jobs idempotently, and preserves the final `finish` synthesis node when cancelling a specialist branch so it can still use released partial evidence. Cancelling the final node itself remains explicit. Running work receives a durable cancellation request; in-flight effects may still settle or enter reconciliation and are never replayed automatically. Root cancellation continues to use the existing `stop_route_tree` contract. All five clients now expose node/branch cancellation with explicit confirmation.

The graph operation capability gates were separated so neural media and knowledge execution do not accidentally depend on the Rust tool feature flag. The durable workflow worker starts under the workflow feature flag; pure Rust tool nodes check their own availability immediately before execution.

## Remaining source work

This increment does not complete the entire autonomous scheduler or adaptive platform.

1. Immutable graph plan revisions and a revision history that preserve completed released evidence are still incomplete. The current bound plan is immutable; a model cannot silently revise it.
2. Ready nodes still require their exact per-node review and authorization. Independent authorized jobs can be queued and the existing durable workers execute them, but the existing controller automatically advances separately authorized pure-tool and knowledge nodes, but does not yet advance all operation types.
3. Failure classification, alternative plan proposals, specialist reassignment, budget-aware replanning and resource-aware replanning need broader integration.
4. Node, specialist-branch and root cancellation are now integrated through existing durable-job and route-tree controls. Cross-engine uncertain-effect reconciliation, replacement-worker recovery and complete graph-level settlement still need broader integration.
5. Shared root accounting still needs complete non-token resource attribution for tool, knowledge, media, CPU/GPU occupancy and specialist overhead. Existing local tokenizer reservations and Gemini count/quota evidence remain authoritative.
6. Media still needs long-form bounded chunking, caption editing/revision history, source-timeline provenance, long-form aggregation and complete private artifact lifecycle.
7. Runtime parity and the remaining Phase 04–21, AAI-01–09 and technology-stack requirements remain open in the broader implementation record.

## Source and acceptance status

Source updates are committed to the existing PR #90 branch. This work was implementation-only: no tests, builds, formatting, lint, type checks, browser validation, database validation, migration replay, manual CI inspection or CI triggering were performed. Existing automated safeguards were not removed or disabled.

Runtime acceptance and migration application remain pending. No hosted migration, production data change, model activation, paid inference, infrastructure provisioning, deployment or merge was performed.


## Media capability discovery gate correction · 2026-12-15

The shared `media_capabilities()` projection now separates private media storage from feature-specific execution gates. Registered neural-media deployments remain discoverable when the workflow worker or Rust tool runtime is disabled, matching the existing neural-media preview and dispatch path. Procedural graphic and melody operations remain gated by both the workflow worker and Rust tool runtime. This changes capability reporting only; registered route, workspace role, source-version, resource and dispatch-time authorization checks remain authoritative. No new worker, queue, grant or migration was added.

## Automatic authorization controls

The authenticated RPC allowlist now includes the existing pure-tool/knowledge graph authorization and revocation functions. Grant creation wakes the existing durable worker coordination mechanism. The Next.js reviewed graph displays authorization state and supports explicit fixed-input pre-authorization and revocation, without granting model or media execution. Manual tool approval submits the original preview payload and exact operation decision, rather than the graph digest. This is implementation-only; runtime acceptance remains pending. Other client authorization controls and automatic media/model advancement remain separate work.
