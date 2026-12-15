# Graph operation integration continuation

## Baseline and boundaries

Continue PR #90 on `feat/thinkframe-autonomous-integration`. Baseline `e82383acc7eaaba6ed1a12d354d519f2846a06b9` includes the 32 commits after `bf280224`. Migration preparation was delivered in `6de804646d261665ef91a1633f22719c6fb6a7d8`; see [66000 reconciliation](MIGRATION_66000_RECONCILIATION.md).

Original migrations 64000, 64100, 64200, 65000, 65100 and both 66000 sources remain intact. Their presence alone did not establish end-to-end runtime coverage. Source inspection found an invalid Python conditional, undefined early-preview scope, a shadowed Redis notification function, omitted graph RPC allowlist entries, an invalid media capacity argument, incompatible peer shapes, and different excerpt serialization at review and admission. The general graph, credential verification and previously committed token accounting are preserved, not recreated.

## Source implemented in this continuation

`apps/core-api/hybrid_routes.py` now routes graph operations through a shared server-side composition boundary in `graph_routing.py`. Dependency identities, source kinds, graph scope and bounded counts are checked before composing a request. Model nodes serialize the exact released excerpts from PostgreSQL; the existing 2000-byte request bound remains distinct from tokenizer measurement. Oversized compositions are rejected rather than silently truncating essential input or counting a different prompt. Existing independent worker token measurements, local reservations, Gemini quotas and count evidence remain authoritative.

Graph model peers use the exact four-field dependency contract; legacy sibling transfers retain their existing identity/digest contract. Graph workflow evidence is no longer misclassified as a scheduled occurrence. Missing exact input measurement remains unavailable rather than causing arithmetic on a missing value. Planning uses a shorter capability-scoped instruction; it does not truncate the original objective or raise model limits.

Tool and knowledge previews use the existing exact-request route cards shared by web/native clients. The review digest binds actor, workspace, request, graph, node definition, predecessor evidence and execution window. Plan binding is not an execution grant. Media previews obtain authenticated compute availability, match registered deployments and list compatible private source versions. Selected media settings pass the existing `NeuralCommand` contract, including processor presets, caption sidecars and source-free generation.

Prepared migration `20261215000200_graph_operation_admission.sql` adds an immutable review reference to the existing route decision, not another execution ledger. Admission rechecks actor, graph, exact predecessors, role restrictions, current media route and source policy. It delegates to the existing workflow/neural queues. Identical admitted requests return metadata without repeating an operation or reconstructing deleted evidence; changed requests cannot replace an existing attempt. Worker context reads recheck root cancellation, expiry, predecessor releases and the original node definition. Legacy unreviewed graph-operation RPCs become internal compatibility implementations. Standalone workflow and media behavior remains on its original infrastructure.

Prepared migration `20261215000300_graph_dispatch_projection.sql` propagates running and uncertain dependencies through the graph. Unresolved local prompt reservations and hosted requests cannot masquerade as ordinary failed branches and authorize final synthesis. The projection distinguishes cancellation, evidence unavailability, pending dependencies, review requirements and reconciliation. It adds an objective outcome without changing the underlying durable job states or refunding reservations. It also supplies the missing narrow private-function grant used by the existing fenced knowledge worker RPC.

## Migration and activation dependencies

Both forward migrations follow the explicit 66000 staging reconciliation, including reserved staged version `20261215000100`. Applicable local applied history remains unknown; do not run a direct replay from the unresolved original directory. Neither new migration has been applied. No credential verification, inference, model activation, notification, deployment or external effect was performed by this implementation session.

Queued legacy graph tool/media jobs without the new exact-review record fail closed at dispatch after activation. Drain or reconcile them under a separately approved rollout; do not retrofit a fabricated approval or replay an uncertain attempt. Roll out database and API source coherently only after separate acceptance.

## Exact remaining source units

Media selection/approval controls still need completion on all five application surfaces; the new API contract is present but the complete native selection flow is not claimed. General graph advancement still requires each exact missing approval. A full autonomous durable scheduler, immutable adaptive plan revisions, branch-level cancellation, resource-unit accounting and broad recovery are not complete from this increment. Knowledge retention/release checks, richer media lifecycle, caption editing, long-form chunking, enterprise entitlements and the other roadmap gaps remain open.

Source status: implemented portions above; remaining units explicitly incomplete. Runtime and migration acceptance: pending, not run. External activation and production deployment: pending separate authorization. Existing historical verification evidence is unchanged. No tests, builds, lint, formatting checks, type checks, browser/database validation, migration replay or manual CI inspection/triggering were performed.
