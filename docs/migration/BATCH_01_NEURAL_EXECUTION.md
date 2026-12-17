# Batch 01 — Neural execution and independent resource release

Authoritative source checklist, 17 December 2026 (IST). Supersedes earlier Batch 01 progress estimates, not the historical unit records. PR #90 remains the only integration target; branch `feat/thinkframe-autonomous-integration`, base `Develop`.

- User checkpoint: `dc02fdd7b146da3718de26ba9813af6d6960b993` (Unit 091).
- Actual remote starting HEAD: `48ede16f320ce080fd786a2a1e442496f4d6bf24` (concurrent Unit 092).
- Last independently fetched functional HEAD: `440091e621029400143bcc1ffddcfb09544026b4` (Unit 102).
- Unit 101 documentation checkpoint: `c01a5111fc5f413cc9924ded76517d9dc82e1dee`. Unit 103 updates this authoritative checkpoint after Unit 102; its Git identity is the commit containing this file. Resume from the latest remote branch HEAD (fetch first), not a detached commit or the older supplied checkpoint.
- Source completion: **16/23 (69.6%)**, 7 partial, 0 pending, 0 wholly blocked. Source-complete items do not imply runtime acceptance, activation or deployment.

## Delivered source and documentation commits

| Unit | Remote SHA | Source scope |
| --- | --- | --- |
| 093 | `a4781a0ed2c10c39ec0a8c8fd6fc447233d8de7d` | Checkpoint receipts and publication fencing |
| 094 | `e8b432afd33acc360b56b4841cedfbb9e94e3711` | Independent delegated speech receipts and retained CPU allocations |
| 095 | `01fb030d9f5fc0be91afe6f88441bb0a10178b91` | Restricted release reconciliation and receipt recovery |
| 096 | `fc8f55e607155a6865698dc2a4efa8cc9037fd45` | Shared private execution projections and worker pressure |
| 097 | `2dd676d62b20b55027f78753eb0ee2f0371da6ab` | Five application surfaces and maintenance mounts |
| 098 | `0ea1f1a7011266cda358ca8dd034aa45e0ec6e53` | Restore complete Python source after connector truncation |
| 099 | `e86ea19e877218f406ac5c8181c33271d53dd269` | Fresh standalone replacement authorization and five-client review controls |
| 100 | `2bb9456a93a745cc4d5d12001e3e65bcd7613d56` | Termination intent and erased execution history |
| 101 | `c01a5111fc5f413cc9924ded76517d9dc82e1dee` | Synchronize the 23-item checklist, inventories and continuation records |
| 102 | `440091e621029400143bcc1ffddcfb09544026b4` | Retained graph-hold fencing and exact graph revision receipt binding |

Unit 097's initial connector upload truncated `apps/core-api/web_ai.py`; Unit 098 restored the exact complete intended blob, and the remote Git tree was matched against the preserved local tree. Units 099 and 100 were published only after the exact intended tree matched. Unit 100's branch delivery was independently fetched after publication even though the PR metadata initially lagged.

## Persistent checklist (original 23 requirements)

1. [x] **Durable single-invocation dispatch** — 20261215003200, Units 089/091/092; 099 requires a new job rather than replay.
2. [x] **Attempt-bound dispatch identity** — Unit 091 `dc02fdd7b146da3718de26ba9813af6d6960b993`; 092, 093 and 094 include dispatch, fence, exact request and checkpoint/speech identity.
3. [x] **Process lifecycle supervision** — Units 092–094 and 099: network-disconnected primary supervision, separate speech process group, bounded cleanup and generation-specific evidence.
4. [x] **Confirmed process reaping** — Units 092–094 and 099: group reaping, receipt callback after cleanup, no receipt on uncertain reaping; no broker boolean is proof.
5. [x] **Legacy publication bypass prevention** — Unit 089 migration `20261216002800_neural_publication_boundary.sql`; 092–094 require signed matching evidence on settlement/checkpoint transition.
6. [x] **GitHub delivery confirmed through Unit 091** — User checkpoint `dc02fdd7b146da3718de26ba9813af6d6960b993` preserved; actual remote included Unit 092 `48ede16f320ce080fd786a2a1e442496f4d6bf24`; Units 093–100 independently fetched from PR branch.
7. [~] **Existing neural implementation reconciliation** — Reconciled current source, 089–092 and surviving legacy holds. Erased pre-ledger execution evidence cannot be reconstructed; dedicated legacy recovery evidence remains unavailable where no signed receipt was ever issued.
8. [~] **Cancellation and shutdown propagation** — 091 authority monitor preserved across single/checkpoint invocations, 094 separate speech control, 099 cleanup callback, 100 durable broker termination intent. Still need durable supervisor-side interruption reason and separate speech shutdown/recovery propagation wherever the broker disappears before evidence import; no socket closure proves stop.
9. [x] **Conservative CPU allocation retention** — 090 primary CPU holds, 094 separate delegated CPU holds and independent receipt-only release; CPU conflicts fail closed. Backfill only surviving identifiable evidence; pre-ledger missing execution history is not synthesized.
10. [x] **Conservative GPU allocation retention** — 090 persistent GPU holds; 092–094 authenticate exact primary release independently of publication. Expired lease and erased job do not release retained holds.
11. [~] **Uncertain dispatch recovery** — 095 exact restricted operator classification/import, 100 termination and erased metadata. Unit 102 includes non-live unresolved holds in existing root/node reconciliation even after erasure where retained lineage exists. Receiptless legacy or lost spool cannot be definitively classified or released; authenticated recovery depends on actual evidence.
12. [~] **Attempt-bound settlement** — 092–094 match signed output and attempt/aggregate guards; 095 distinguishes no-publication reconciliation; 100 projects reconciled-without-publication. Further reconcile historical interrupted/erased attempts and retry-free graph successor settlement.
13. [~] **Authorization and source fencing** — 091 continuously rechecks source, scope, authority and deadlines; 093–094 bind exact source/checkpoint digests; 099 exact fresh standalone review. Unit 102 now binds the actual graph revision separately from the route-leg ordinal and includes independent unresolved holds in graph predicates. Graph replacement requires fresh immutable revision-aware authorization and objective budget integration; no such bypass is exposed.
14. [~] **Artifact publication integrity** — 089–094 protect new invocation and checkpoint publications; 095 release independent of output; remaining graph-successor and legacy evidence reconciliation must preserve the final atomic publication contract. No historical output is promoted to independent release.
15. [x] **Documentation synchronization** — Units 101 and 103 synchronized roadmap pair, prompt/AAI/technology and continuation records, lifecycle, observability and migration inventory; this is the authoritative 23-item checklist.
16. [~] **Safe replacement execution** — 099 fresh standalone job with exact prior prompt/seed/route/source, current actor/entitlement/listener/capacity, immutable lineage, authenticated release plus operator classification. Unit 102 prevents a former graph job with retained signed root/node lineage from slipping into the standalone RPC. Graph-bound, long-form and multi-checkpoint replacement remains fail-closed pending reviewed successor and aggregate objective budget/admission integration.
17. [x] **Next.js integration** — 097, 099, 100: media and objective state, cancellation policy, uncertainty, fresh standalone review and redacted erased history.
18. [x] **Python compatibility integration** — 097–100: existing explicit Python profile, CSRF and scoped review; original source restored in 098; lifecycle and erased history presentation.
19. [x] **Tauri integration** — 097, 099, 100: existing Rust-owned session workflow request, actual native state, cancellation and exact replacement selection; redacted history.
20. [x] **SwiftUI integration** — 097, 099, 100: native actor/session/workspace-bound actions and lifecycle state, replacement selection and erased history.
21. [x] **Jetpack Compose integration** — 097, 099, 100: native secure-session workflow, lifecycle-aware state, uncertainty and authorized replacement/cancellation; erased history.
22. [x] **Private operational observability** — 096: complete identity-free neural hold/attempt/receipt/uncertainty/settlement/reconciliation/age counts from a statement snapshot; separate private operational read and recovery mutation; missing samples unavailable. Blocked replacement metric denotes unresolved non-live holds.
23. [x] **Migration reconciliation** — Full tracked inventory at Unit 102: 223 SQL files. Both historical 66000 implementations, reserved 15000100 staging identity, 20261216000700 and 20261216000900 and Units 089–092 preserved; appended 03200–03800 only. No staging, target-history query, replay or application.

## Forward migrations prepared

- `supabase/migrations/20261216003200_neural_checkpoint_receipts.sql`
- `supabase/migrations/20261216003300_neural_delegated_speech_release.sql`
- `supabase/migrations/20261216003400_neural_release_reconciliation.sql`
- `supabase/migrations/20261216003500_neural_execution_projection.sql`
- `supabase/migrations/20261216003600_neural_safe_replacement.sql`
- `supabase/migrations/20261216003700_neural_termination_history.sql`
- `supabase/migrations/20261216003800_graph_neural_hold_fencing.sql`

The migration source directory contains 223 tracked SQL files at Unit 102. Historical duplicate 66000 implementations remain side by side; the approved history-aware staging procedure remains authoritative. Historical reserved identities for synthesis and governance were delivered under 20261216000900 and 20261216000700: do not recreate them. Unit 090's 02900 and Unit 091's 03000 are existing migrations, not new copies.

## Operational activation dependencies (not activated)

- Separately provision 32-byte hex signing keys for primary and speech supervisors and corresponding Vault entries `thinkframe_neural_supervisor_receipt` and `thinkframe_neural_speech_receipt`. Mount only in the respective supervisor service; never in the broker. Preserve durable exclusive dispatch markers and receipt spools with secure permissions; the maintenance and broker paths receive read-only access. Trusted child/runtime isolation and host process/secret custody must be established by the operator before activation.
- Upgrade SQL and matching broker/supervisor/application source as a coordinated, independently approved rollout; previous receiptless attempts cannot be released based on lease expiry, a missing socket, or a service restart. No keys, infrastructure, models or services were provisioned.
- Private maintenance `/internal/neural/releases` and detail/decision routes require current dedicated reconciliation authorization. Operator retain/confirm decisions never substitute for signed release. Confirmation imports primary and independent speech spool evidence in order; when evidence is missing, holds remain.
- Standalone replacement does not imply automatic replay, graph revision authorization, or restored budget. It may conservatively remain unavailable when capacity is already reserved; graph and checkpoint replacement stay blocked.
- Erased history exposes at most 20 minimal metadata records for retained caller-bound durable rows. A fully deleted durable row has no reliable caller binding and remains operator-only. Missing projection is reported as unavailable, not zero.
- Runtime acceptance, external activation, and production deployment: **pending / not performed**. Owner implementation-only policy: no tests added/modified/executed, builds, lint, formatting checks, type checks, browser validation, database validation, migration replay or manual CI inspection. Existing automated safeguards unchanged.

## Exact next resume checkpoint

Start Unit 104 after fetching the latest PR #90 branch. First extend the existing reviewed immutable graph-revision successor architecture with a neural-attempt-specific replacement lineage and exact review; require authenticated previous release, definitive classification, current revision, fresh grants, current entitlement, available aggregate objective budget and device capacity before any new execution. Preserve historical attempt identity and prevent old receipt/artifact reuse. Then reconcile independent supervisor termination reason/receipt import across every cancellation and shutdown route, remaining historical settlement/publication evidence, and refresh this checklist only against actual source. No graph replacement may be enabled solely by an operator release decision.

## Exact changed files, Units 093–103

Functional source (including forward SQL):

- `apps/core-api/graph_routing.py`
- `apps/core-api/hybrid_routes.py`
- `apps/core-api/longform_worker.py`
- `apps/core-api/maintenance_api.py`
- `apps/core-api/neural_media.py`
- `apps/core-api/neural_worker.py`
- `apps/core-api/offline_api.py`
- `apps/core-api/ops_dashboard.py`
- `apps/core-api/streaming_caption_worker.py`
- `apps/core-api/video_interval_worker.py`
- `apps/core-api/web_ai.py`
- `apps/core-api/web_media.py`
- `apps/core-api/worker_observability.py`
- `apps/web/src/components/app-shell/neural-execution-status.tsx`
- `apps/web/src/components/app-shell/neural-panel.tsx`
- `apps/web/src/components/app-shell/route-chooser.tsx`
- `apps/web/src/lib/workflows.ts`
- `compose.neural.yaml`
- `compose.speech.yaml`
- `infra/terraform/local/neural.tf`
- `infra/terraform/local/speech.tf`
- `infra/terraform/local/variables.tf`
- `native/android/app/src/main/java/com/thinkframe/mobile/NeuralMedia.kt`
- `native/android/app/src/main/java/com/thinkframe/mobile/ObjectiveRouting.kt`
- `native/apple/Sources/NeuralMedia.swift`
- `native/apple/Sources/ObjectiveRouting.swift`
- `native/desktop/src/workspace.ts`
- `services/model-training/Dockerfile.inference`
- `services/model-training/Dockerfile.neural`
- `services/model-training/neural.py`
- `services/model-training/neural_process.py`
- `services/model-training/neural_receipts.py`
- `services/model-training/speech.py`
- `services/model-training/speech_receipts.py`
- `supabase/migrations/20261216003200_neural_checkpoint_receipts.sql`
- `supabase/migrations/20261216003300_neural_delegated_speech_release.sql`
- `supabase/migrations/20261216003400_neural_release_reconciliation.sql`
- `supabase/migrations/20261216003500_neural_execution_projection.sql`
- `supabase/migrations/20261216003600_neural_safe_replacement.sql`
- `supabase/migrations/20261216003700_neural_termination_history.sql`
- `supabase/migrations/20261216003800_graph_neural_hold_fencing.sql`

Documentation:

- `docs/ROADMAP.md`
- `docs/roadmap.md`
- `docs/PROMPT-STAGE-CHECKLIST.md`
- `docs/AUTONOMOUS_INTELLIGENCE_FOLLOW_UPS.md`
- `docs/migration/TECHNOLOGY_STACK_COMPLETION_CHECKLIST.md`
- `docs/migration/INTEGRATION_IMPLEMENTATION.md`
- `docs/migration/CONTINUATION_FILES.md`
- `docs/migration/GRAPH_OPERATION_CONTINUATION.md`
- `docs/operations/NEURAL_PROCESS_LIFECYCLE.md`
- `docs/operations/GRAPH_OBSERVABILITY.md`
- `docs/audit/repository-inventory.md`
- `docs/migration/MIGRATION_66000_RECONCILIATION.md`
- `docs/migration/BATCH_01_NEURAL_EXECUTION.md`
