# ThinkFrame product roadmap

Status values: Not Started / Planning / In Progress / Implemented / Testing / Verified / Blocked.

The [mandatory technology stack](architecture/TECH_STACK_FINAL.md) and [ADR-008](architecture/adr/ADR-008-mandatory-polyglot-stack.md) govern every phase. Phase numbers follow the [prompt-stage checklist](PROMPT-STAGE-CHECKLIST.md); both roadmap filename variants are synchronized. The former differently numbered outline is superseded.

## Phase 00–21 implementation requirements

Cross-phase requirement: [ADR-009](architecture/adr/ADR-009-autonomous-adaptive-intelligence.md) and the [autonomous intelligence design](architecture/AUTONOMOUS_INTELLIGENCE.md) govern objective execution. Track AAI-01 through AAI-09 in the [implementation follow-up register](AUTONOMOUS_INTELLIGENCE_FOLLOW_UPS.md). Phase 10 establishes autonomous planning and single-agent execution; Phase 13 delivers dynamic specialist teams and bounded replanning; Phase 14 provides durable coordination. Integrate chat, tools, memory, productivity, clients and production in their assigned phases. Existing provider, approval, acceptance and rollout gates remain unchanged. The integration record identifies runtime source delivered to date.

- Phase 00 — Audit: Inventory actual Git branches, implementation, dependencies, security and test evidence; retain history.
- Phase 01 — Architecture: Adopt the mandatory stack and ADR-008, document interfaces and trust boundaries; no substitute technologies.
- Phase 02 — Foundation: Next.js/React/TypeScript/JavaScript, Python/FastAPI/Pydantic, shared contracts, pinned tooling, Docker and GitHub Actions.
- Phase 03 — Database: Supabase/PostgreSQL/SQL, Auth, RLS, Storage, migrations, generated types and pgvector ownership; test tenant isolation.
- Phase 04 — Authentication and workspaces: Python domain services, Supabase identity/RLS, Next.js session BFF; migrate legacy logic with contract and rollback parity.
- Phase 05 — Shell and dashboard: Next.js/React/TypeScript accessible UI, authenticated Python dashboard reads, real metrics and responsive/browser acceptance.
- Phase 06 — Provider gateway: Python Gemini-only BYOK, encrypted user-owned keys, strict-free eligibility, quota, discovery, streaming, health and usage; Go/gRPC ingress contract and implementation after Python parity. No 200+ model target or other hosted providers.
- Phase 07 — Model Hub: Python Gemini registry and TypeScript UI; only validated models available to the user's own connection; truthful capabilities.
- Phase 08 — Chat: Python conversation engine and streaming, Gemini BYOK, PostgreSQL persistence and Next.js UI; cancellation/reconnect.
- Phase 09 — Comparison and routing: Python routing and bounded comparison of eligible Gemini models; Go high-concurrency ingress; no alternate hosted provider.
- Phase 10 — Agent Studio: Python custom bounded agent engine and agent SDKs, persisted plans/steps, budgets, approvals, cancellation and workers.
- Phase 11 — Tools and approvals: Python policy and approval engine; Rust isolated execution with least privilege, resource/network/filesystem limits and escape tests.
- Phase 12 — Knowledge and memory: Python ingestion/embeddings and SQL/pgvector scoped retrieval, citations, retention/deletion and durable jobs.
- Phase 13 — Multi-agent teams: Python/LangGraph and custom orchestration, bounded DAG, independent authorization, budget and recovery tests.
- Phase 14 — Workflows: Python/Go workers, Redis cache/dispatch, PostgreSQL authoritative fenced queue/outbox; React editor and restart recovery.
- Phase 15 — Productivity: Python research/coding/document/data services, React/TypeScript UI and Rust isolation; reuse authorized tools and memory.
- Phase 16 — Media: Python capability-gated media jobs, Python/Go workers, Rust isolation; no unsupported Gemini functions or hidden provider fallback.
- Phase 17 — Local AI, training and GPU: C++/Python llama.cpp and PyTorch inference, Python PyTorch/Transformers training, C++/NVIDIA CUDA GPU execution; isolated CPU/GPU builds, data permissions and privacy.
- Phase 18 — Integrations and marketplace: Python integration services and workers, Go ingress, Rust sandbox, encrypted credentials and scoped OAuth.
- Phase 19 — Business and analytics: Python/SQL domain and usage services, Redis cache, Go ingress limits, Next.js dashboards; no payment without approval.
- Phase 20 — Native clients: Tauri/TypeScript/Rust desktop; Swift/SwiftUI Apple; Kotlin/Jetpack Compose Android; versioned API and actual platform builds.
- Phase 21 — Production and security: Docker, Terraform/HCL, Bash/YAML and GitHub Actions; all mandatory layers verified, security/performance/restore and approved rollout.

## MVP and final target

Phases 01–10 establish the web and Python/Gemini core. Every named final-stack component is required in its assigned phase, not necessarily in the MVP. Preserve Phase 04/05 release gates and existing implementation evidence. Current source coverage and remaining work are recorded below.

## Integration status for Phases 04–21

Implementation status describes source and integration coverage in [draft PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90). Historical acceptance evidence follows this table. The [integration record](migration/INTEGRATION_IMPLEMENTATION.md) lists commits, migrations, dependencies and rollback.

| Phase | Implementation status | Source delivered and open requirements |
| --- | --- | --- |
| 04 | Implemented | Supabase identity, secure browser sessions, registration, confirmation and recovery, profiles and avatars, workspaces, membership and invitation lifecycle, audits and transactional email transport. Hosted SMTP, Resend sender and browser acceptance are pending. |
| 05 | Implemented | ThinkFrame responsive shell, navigation, dashboard reads and real workspace metrics, account appearance and workspace switching. Integrated accessibility and browser acceptance are pending. |
| 06 | In Progress | Private prompt admission binds the requested model. Dispatch rechecks the selected sources. Gemini-only BYOK, Vault, health, streaming, quota and receipts with Go/gRPC. Added file-backed worker and broker secrets and transactional connection binding for dependent requests. Extra Gemini models require time-limited grants, operator configuration and independent token evidence. Stream duration and first text latency are released only with independently verified usage. Alternate consent binds the current credential and grant profile. Released turns include a receipt reference and release delay. Operator reconciliation accepts file-backed credentials. Source migration 20261214018000 prepares an optional operator-only revisioned five-scope outstanding-effect gate, exact immutable request consent, capacity checks at quota claim and fenced dispatch, and read-only caller policy evidence. The gate defaults off and does not relax single-flight admission. Live activation requires independent eligibility, billing and receipt evidence. |
| 07 | Implemented | Python model discovery, detailed catalog/capability and eligibility views, and account-scoped preferences and recent models. Live model availability depends on the approved connection and fresh evidence. |
| 08 | In Progress | Python chat also supports reviewed local document attachments. Gemini and local history, cancellation, reconnectable snapshots, continuations, regeneration, edit-as-new, text attachments, retained history search, pinning, labels, archive and objective intake. Retained turns now group continuations, edits and regenerations. Web supports DOCX and ODT text previews and adaptive local streaming. Group-wide labels use a retained-turn revision stamp. Browser and native clients support stamped group deletion and text extraction from PDF, DOCX, ODT and English PNG scans. Web and mobile preview exact private context for adaptive Gemini plans. Encrypted browser, Apple and Android archives support text-only continuity after deletion or expiry. New plain objectives accept up to 2,400 UTF-8 bytes within the serialized budget. Expired jobs cannot be resumed. Retained child activity can be inspected by original objective ID after root expiry; exact terminal-group deletion requires separate confirmation. |
| 09 | In Progress | Comparable released samples support first text, stream, token or truncation priorities on web and mobile. Comparison of released answers includes settled token totals, queue-to-answer time and optional local synthesis of authorized excerpts. Capability selection and ingress are bounded. The caller can authorize a separately approved text model for the same prompt after release or a known pre-dispatch failure. Both mobile clients expose released-answer comparison and explicit model rerouting. Same-account routing can break ties using released stream medians. Web and mobile review exact excerpts before local team synthesis. Released answer reads run concurrently. Independent provider/model/workspace/user/account outstanding-effect limits and uncertainty accounting are prepared, default off; concurrent hosted admission and automatic cross-account fallback remain open. |
| 10 | In Progress | Contextual plans can start with explicit deliverables from the user message. Explicit hosted lists can start directly with a specialist under separate per-call approval. Shared intent selection and validated plans, local fenced checkpoints, private versioned objective presets and hosted resume from settled request history. Agent presets constrain roles, supporting tokens and parallelism. Hosted roots support permanent stop and cancellation requests. The local SDK shares bound model execution. New intake distinguishes dependent transformations, separate deliverables and simple data lists. Team prompts reserve separate space for untrusted references. New plans distinguish attached evidence, collapse duplicated work and preserve direct execution requests. Python Agent Studio also uses adaptive intake. Hosted plan checkpoints are digest-bound and append-only; they are re-derived from independently released evidence, not treated as authority. Expired/deleted root content is not reconstructed. |
| 11 | In Progress | The Python web client supports exact-payload approval and separate author release. Research Studio also supports a separately scoped DataCite metadata grant. Rust sandbox, document sharing approvals and one-use grants for a selected local role to measure or hash the original prompt, with a caller-scoped activity journal. An exact saved artifact can be released to a configured destination with distinct admin approval, author confirmation and one fenced delivery attempt. A capability catalog and bounded line comparison support studios and conditional workflows. Mobile reviewers can inspect exact delivery JSON and approve or revoke. Research grants include a single fixed-origin Crossref DOI read. Durable team runs can bind a single Rust inspection to the original prompt and one allowed role. The lease protects consumption across retries. More external tool types remain open. Durable Rust grants now bind the actual assigned task, root objective, caller, workspace, exact original input digest and worker fence; the grant has a one-use dispatch boundary and can be revoked before dispatch. The existing artifact approval ledger supports exact retained local objective/task output, a full action binding, independent administrator and author decisions and authenticated offline receiver receipts without replay. Migration 20261214014000 and 20261214015000 are prepared only. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. |
| 12 | In Progress | Private retrieval ranks matching documents before secondary excerpts. Gemini preview supports optional local vector retrieval and personal collection filters. Python UI supports collection filing and durable retrieval. CSV, JSON, text and Markdown ingestion, embeddings, pgvector retrieval, memory and durable document and memory references with repeated authorization. Native clients can select saved retrieval and see citations. Personal collections filter text, vector and local agent retrieval. DOCX and ODT body text can be previewed before saving. Optional isolated PDF text extraction supports review before ingestion. Native clients manage private text, filing, reindexing, vector search and expiring memory. Optional isolated English OCR handles static PNG. Optional English OCR also handles pages without text in PDFs up to three pages. XLSX cell and PPTX slide previews support mobile and web import. Same-page mixed extraction and embedded objects remain open. |
| 13 | In Progress | Explicit joins can consume two sibling outputs. Local siblings checkpoint as they finish. Bounded local delegation, dependency waves, synthesis, reassignment, separate worker claims and recovery of committed child replies. Gemini supports bounded child delegation and advances serially with independent consent. Hosted adaptive plans retain three child slots including synthesis: a planner root permits two specialist children and a structured root can use its own specialist slot plus two dependent specialists. Each child has explicit caller consent, a deterministic identity, an atomic root-bound output reservation and retained source checks at dispatch. The existing one-in-flight actor/workspace queue is unchanged. An optional PostgreSQL plan ledger persists validated graph revisions separately from planner responses and remains disabled until its forward migration is accepted. A released truncation or unresolved assignment can use the remaining slot with new consent. Pre-dispatch evidence failure can trigger one consented local recovery. Unused identity reservations can transfer once before inference. New coordinators can adopt pending work. Measured unused specialist tokens can fund dependent calls within the original budget. Local partial evidence can trigger bounded reassessment. New Gemini roots use released finish reasons for reassessment. Explicit local deliverables can reuse the planner slot for a third specialist, including nested delegation. New checkpoints store workload-weighted token reservations. Hosted fan-in shares serialized capacity. The independent dispatch policy requires valid operator scope limits and exact per-request human consent when enabled; claimed and ambiguous reservations count until independent resolution. Root and support output ceilings reserve the full requested caps, including uncertain requests, and expose independently verified usage. Retained lineage supports metadata-only recovery without replay; ambiguous post-dispatch recovery remains restricted. A default-off, operator-configured two-sibling admission path now requires exact consent for both children, durable lineage, independent per-scope capacity, and a same-transaction batch; normal chat and objective admission remain one-in-flight. Existing sibling jobs are reconciled before another batch is offered. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Shared hosted input and total-token ceilings are anchored to the original root reservation and the existing bounded call count. Claim and fenced dispatch charge all unsettled reservations at their full bounds; only matching independent zero-cost receipts release unused capacity. Clients expose charged, verified and unsettled usage; a blocked budget prevents new dispatch. A pair that exceeds the budget can fall back to an individually affordable child with its own consent. Explicit mixed graphs can now send only saved model assignments to the existing opt-in distributed specialist workers, preserving the root fence, role/dependency checks and per-node output ceilings. Tool grants stay on the coordinator. Combined receipt recovery does not advance the wave revision until model adoption and tool observation finish. Separately retained, independently released hosted answers can be selected from the objective recovery view for a new local team run, with exact excerpt/receipt preview and fresh digest-bound consent. Source rows are locked and rechecked at local enqueue. No expired root is reconstructed, no hosted request is replayed, and the separate local copy has independent retention. Next.js, Python web, SwiftUI and Compose expose the copy workflow. Optional two-sibling admission now checks actual headroom across the five independent scopes, including queued/running work and unresolved claims without double-counting request IDs. It rechecks under the serialized policy write in the same enqueue transaction; later claims still independently enforce quota, consent, lease and budget. Ordinary single-flight admission remains unchanged. |
| 14 | In Progress | Python web includes node progress, scheduled objectives, history and halt. Conditional workflow editor, scheduled plans, triggers, version history, JSON exchange and explicit handoff from a successful node to a durable local objective. Consented schedules can launch a terminal adaptive local objective from a successful result. A visual dependency map, move controls, typed conditions and parallel ready waves are integrated. A scheduled objective can feed a separately authorized Rust job by reference. Additional local objectives and Rust steps can branch from eligible predecessors within eight nodes. Local objective joins require every selected predecessor to succeed within one trigger occurrence. Mobile clients can authorize schedule JSON and act on receipts. Pure-node recovery under a fenced lease, private progress and schedule-wide cancellation requests are integrated. Guided mobile scheduling copies a reviewed private version. All three clients page through retained occurrences and child job states. Hosted schedules remain outside current consent. Scheduled branches support a human-authored complete/partial condition on the primary retained local objective. The worker uses durable finish reason and incomplete-task metadata, not model-written instructions; an unmet condition records condition_skipped without creating work. Existing join, eight-node, authorization, retention, quota and cancellation bounds remain. The Next editor and JSON-based Python and native review surfaces carry the condition. |
| 15 | In Progress | Saved revisions can enter an external delivery review from the Python project library. Python web now includes personal artifact revisions, board tasks and edit review. Five local studios, editable text assets, project grouping, private versions, import and export, task reuse and Rust tool grants. Shared project boards include membership, assigned tasks, due dates, states and revocable version links. Board members can suggest revisions for author approval. Native clients read shared versions and manage assignments. Both mobile platforms run all five studios and support private revisions and export. Research can cite public DOI records with an explicit role grant. Board administration, saved version sharing, suggestions and author-only acceptance extend to both mobile clients. |
| 16 | In Progress | Python web includes the private library and local transcript lifecycle. Apple and Android can extract a local video frame into a private PNG draft. Queued Rust header sampling and PCM peak and RMS analysis, browser image resize, video frame capture, local voice playback and PNG export. Private storage includes upload, listing, frame persistence, download and deletion. On-device background WAV clipping, normalization, downmix and private export support files up to 32 MiB. WebM video clips, captions and title cards support local export and private upload. Queued private WAV transcription, cancellation and export use a separate offline PyTorch worker. Local creative agents can draft editable graphic layouts and scores for on-device PNG and WAV rendering. MP3 clips up to 150 seconds can be edited and exported to WAV on compatible browsers. Apple and Android offer local image and PCM clip editing with explicit export. Additional formats and eligible hosted generative endpoints remain open. |
| 17 | In Progress | Isolated llama.cpp, C++, Transformers, PyTorch, training and promotion, CUDA admission and optional shared GPU lock. One-way hosted-to-local synthesis requires explicit consent. Configured engine identity and opt-in pre-dispatch local recovery are integrated. An optional workspace registry pins artifact identity, engine, device and generation ceiling. Optional device UUID admission and final-block fine-tuning with exact optimizer layout binding are available. Broader hybrid routing and hardware acceptance remain open. |
| 18 | In Progress | ORCID public works now page through at most ten DOI records using signed, one-use actor-, workspace-, identity-revision- and public-snapshot-bound cursors with 15-minute expiry and replay/change rejection. Web, SwiftUI and Compose selectors support explicit continuation. The signing key is a dedicated file-backed secret in Compose and Terraform; migration 20261214012000 is prepared but not applied. Each page requires an explicit user request; no automatic ORCID synchronization or lookup runs. Crossref and DataCite remain independently consented. The Python client supports workspace template publication and installation. Opt-in GitHub public profile OAuth, leased opt-in synchronization, signed public push hints, Gemini credentials, workspace marketplace for agent presets and workflows, private installation and withdrawal. Connected users can select public repository metadata for local research. Signed outbound artifact delivery requires separate human approvals. A one-use role grant reads a digest-bound snapshot of public GitHub metadata. Apple and Android include private installation, editing, version history and publishing. Provider activation and broader integrations remain open. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. |
| 19 | In Progress | Admins can inspect daily admissions and remaining capacity with threshold warnings. Organization roles, audit and usage exports, retained job performance metrics, daily workspace limits and change history. Optional free reporting subscriptions provide monthly receipt records. Owners can issue immutable internal statements for closed periods. Monthly workspace and daily member ceilings and local role usage are integrated. Owners can save and void internal seat estimates against closed reporting statements. Owners can further restrict new durable admissions by member role. Native owner controls include restrictions, statement issuance and internal estimates. Commercial activation, tax invoices and broader enterprise administration remain open. Payments and paid inference stay disabled. |
| 20 | In Progress | The desktop launcher includes account, team and workspace selectors. Native clients also expose comparable model priorities, capacity trends and video frame export. Tauri approved workspace destinations, SwiftUI and Compose live specialist activity, session, chat, approvals and notifications. Apple and Android support hosted objective intake, review and advancement plus local knowledge selection. Both mobile clients support conversation browsing, edits, regeneration, continuation and objective stop. Tauri offers local browsing data removal. SwiftUI and Compose add attachment extraction, comparison, alternate routes, pre-dispatch recovery, history organization, local role and collection settings, project tasks and delivery review. Mobile Knowledge, projects, private Gemini context, evidence transfers and all five productivity studios share Python commands. Native workflow history, cancellation, schedule controls and marketplace operations use the shared API. Catalyst is configured. Mobile clients also expose governance and reporting, private media, speech jobs and browser-compatible encrypted conversation files. Workflow progress, schedule halt and private media editing use existing identities. Native file ingestion, durable role grants, guided schedules and run history are integrated. Broader parity, platform builds and signing remain open. SwiftUI and Compose include unused-grant revocation and objective-bound external review, consent and receipt display. Platform acceptance remains open. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. |
| 21 | In Progress | A separate Terraform delivery consumer mounts its own login and signing key. Optional Terraform local profiles add loopback HTTPS, research credentials and media without speech. Optional systemd status markers feed private backup freshness metrics and dashboard alerts. Docker, Terraform, TLS proxy, bounded production logs, private metrics, file-based secrets, encrypted backup timer and existing recovery tooling. Next standalone BFF packaging, a dedicated TLS listener and off-host encrypted replication definitions are prepared. Optional parser isolation and signed artifact delivery profiles are prepared. Terraform covers CPU registry, PDF and distributed specialist profiles. Compose and Terraform profiles isolate model-backed speech processing. The private operations dashboard covers the speech worker and Terraform can add the standalone browser. A separate production Terraform module wires read-only browser ingress through Go and mTLS with private metrics. Frozen media snapshot encryption and offline extraction can accompany PostgreSQL backups. Actual archive storage, environment provisioning, operational acceptance and rollout remain pending. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. |

See the [resume checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#resume-checkpoint--2026-12-14) for remaining tasks and external dependencies.

Record implementation when integrated source exists. Record verification or production acceptance only with evidence for the applicable revision and environment. This branch used the owner's implementation-only process.


## Historical phase notes

These entries record the scope and evidence of earlier revisions.

00 Repository audit — Complete.
01 Architecture — Complete; approved 2026-11-28.
02 Application foundation — Complete; application CI passed.
03 Supabase DB/security — **Complete.** Hosted project ACTIVE_HEALTHY/Postgres 17.12; migrations 001–008 recorded/applied; six public tables RLS enabled and forced; grants/policies/constraints/indexes, private Storage and audit foundation verified. Remote synthetic tenant tests passed and rolled back; hosted types generated. See [Phase 03 hosted report](PHASE03_HOSTED_IMPLEMENTATION.md).
04 Authentication/workspaces — **Partially complete.** Hosted migrations 004 and 009–014 applied. Signup/sign-in/callback, verification resend, recovery/reset, profile/avatar, workspaces, settings, membership roles, invitation lifecycle, audit, digest-only tokens, rotation, durable expiry and DB resend cooldown implemented. Public privileged RPCs are SECURITY INVOKER wrappers; private SECURITY DEFINER implementations have empty search paths and constrained grants. Hosted RLS/RPC checks passed; security and health advisors have zero findings. Application CI and Database CI passed on source snapshot 6f28473 (runs 46139799192 and 46139799244). Application CI includes 38 unit tests and 5 Playwright browser smoke tests; Database CI includes migration replay, DB lint, pgTAP and generated-type/application type-check. Live hosted Auth/SMTP, real Resend delivery and account-to-account browser journeys remain unverified. Vercel deployment is deferred by owner for the final hosting pass.
05 App shell/design system — **Partially complete under owner-approved sequencing exception.** Shell implementation and 61 unit tests exist; on remediation commit `5cdbe84` format/lint/typecheck, 61 unit tests, build, and all 6 Playwright smoke tests passed; database CI also passed on that SHA (a parallel DB run had an environment port collision). Authenticated responsive checks at six widths and rendered accessibility/contrast verification remain outstanding. Authenticated responsive checks at six widths and rendered accessibility/contrast verification remain outstanding. See `docs/PHASE05_IMPLEMENTATION.md`.
06 Provider gateway — In Progress (see [consolidated report](PHASE06_CONSOLIDATED_IMPLEMENTATION.md)).
07 Model Hub — In Progress; read-only Python registry and authenticated browser verified, full product requirements remain.
08 Chat — In Progress; durable offline Chat accepted, full product requirements and live inference remain.
09 Compare/routing — In Progress; durable offline comparison accepted, full metrics/evaluation requirements remain.
10 Agent runtime — In Progress; bounded plan candidate exists, full runtime and Agent Studio remain.
11 Tools/approvals — Not Started.
12 Knowledge/memory — In Progress; durable knowledge application candidate under repair.
13 Multi-agent — Not Started.
14 Workflow automation — Not Started.
15 Productivity studios — Not Started.
16 Media — Not Started.
17 Local/hybrid AI — Not Started.
18 Integrations/marketplace — Not Started.
19 Org/analytics/billing — Not Started.
20 Desktop/mobile — Not Started.
21 Production readiness — Not Started.

Track detailed prompt status in [docs/PROMPT-STAGE-CHECKLIST.md](PROMPT-STAGE-CHECKLIST.md).

Phase 05 acceptance CI found a Prettier parse error in the axe test before browser tests. Fixed in `f1f4b0a80bcd405d18732371861d6005e6eb3f91`; final run pending.

CI security refinement: local Supabase startup output is suppressed to avoid printing generated service keys, and the ephemeral anon/service keys and generated E2E password are masked in GitHub Actions logs. No secrets are committed.

## Authenticated E2E remediation update

The first full CI browser execution exposed a real public-environment bundling defect: the client helper passed the complete `process.env` object to validation, preventing Next.js from statically replacing `NEXT_PUBLIC_*` variables in the client bundle. The authenticated browser therefore displayed a missing Supabase configuration alert and all login-dependent scenarios failed before authentication. Fixed in `env.ts` by referencing each public variable directly, with a regression unit test. Re-run CI on the fix commit is required before acceptance. Responsive and axe tests did not reach their intended authenticated states in the failed run; no responsive/accessibility pass is claimed.

Latest Application CI was blocked during Supabase CLI setup by a GitHub API rate limit. The workflows have been updated to use `supabase/setup-cli@v3` with `v2.stable` (fixed CLI major) to avoid the `latest` GitHub-release lookup. Re-run CI on the workflow-fix SHA remains pending.

## Python-first architecture transition

The owner has approved Python/FastAPI as the target backend and Python as
the agent/runtime language. TypeScript remains the web UI/BFF and legacy
backend until migrated. Supabase, SQL migrations and security policies are
retained. The migration is a cross-cutting implementation track, not a
claim that existing phases passed.

See [migration stages and gates](architecture/PYTHON_FIRST_MIGRATION.md).
The first slice adds a private core API and opt-in read-only profile route.
Go, Rust, C++/CUDA, native clients and infrastructure are required, staged by the Phase 00–21 acceptance order.

Python migration slice two: opt-in authenticated workspace reads, shared
identity verification and disposable two-account Auth/RLS integration CI
are implemented in the draft. Verification remains in progress; Phase
04/05 release gates are unchanged and no AI execution or hosted schema
changes are included.

Python migration slice three: optional profile updates and atomic
organization/workspace provisioning using the existing RLS and RPC
contracts, with separate default-off write activation and disposable
two-user mutation acceptance tests. Implemented in draft; verification
pending. Phase 04/05 hosted and integrated release gates are unchanged.

Phase 05 consolidation remediation: PR #45 previously passed 19 of 21
browser tests; candidate fixes address the inert command trigger test
and accessible visible-label spacing. Exact-head application and database
CI must pass before merge consideration. Live acceptance remains open.

## Product requirements addendum

See the [competitor-gap requirements and existing issue crosswalk](product/COMPETITOR_GAP_REQUIREMENTS.md). Proposed requirements remain subject to owner review; phase statuses and implementation ownership are not changed by this link.

## Consolidated Phase 06 candidate

Phase 06 is in progress. See [6.1–6.12 crosswalk](PHASE06_CONSOLIDATED_IMPLEMENTATION.md)
for consolidated implementation and evidence. Phase 04/05 final acceptance
remains deferred until after Phase 21 implementation. Live strict-free
execution, complete CI and production release gates remain open.

Phase 06 scoped quota and bounded recovery follow-up: implementation
candidate on PR #72, with exact-head CI pending. No live execution,
hosted migration or scheduler activation is authorized. The provider
scope is not a claim of verified free model availability.

## ThinkFrame product name and visual identity

The ThinkFrame product rename and web branding are implemented in a dedicated
review branch. See
[ThinkFrame brand assets and acceptance criteria](product/THINKFRAME_BRAND.md).
Application CI and rendered visual acceptance are required before release. No
phase completion statuses or backend migration gates change.

## Python provider gateway checkpoint

Checkpoint 02 is integrated at `0be496fe6122b858021f48f8299583f5e351db94`
with all four exact-head hosted workflows green, including the 16 dedicated
web-to-core discovery acceptance tests. See the
[checkpoint 03 candidate report](migration/CHECKPOINT03_PROVIDER_GATEWAY.md) for follow-up status.
Checkpoint 03 adds provider-neutral contracts, a common discovery registry,
bounded text stream decoding and synthetic-only offline inference tests.
This is not a live execution grant or Phase 06 acceptance. Phase 04 hosted
Auth/email acceptance and Phase 05 release requirements remain open.

## Strict-free quota lifecycle candidate

Checkpoint 03 passed all four exact-head hosted workflows at `4a3b286f`.
Checkpoint 04 extends the existing PostgreSQL reservation lifecycle and
adds a fail-closed Python policy boundary. See the
[checkpoint 04 report](migration/CHECKPOINT04_EXECUTION_POLICY.md) for implementation and verification status.
No live inference is authorized; durable recovery scheduling and verified
credential provenance remain separate acceptance gates.

## Phase 06 routing and health candidate

Remaining Phase 04/05 final acceptance is deferred until after Phase 21
implementation by owner direction. Phase 06 is in progress: compatible
strict-free routing and account health/cooldown logic are implemented in
stacked offline candidates. See [routing](PHASE06_ROUTING_PLAN.md) and
[health](PHASE06_PROVIDER_HEALTH.md). Production persistence, trusted
observations, live inference and release verification remain pending.

## Durable provider health storage

See [durable provider health](PHASE06_DURABLE_PROVIDER_HEALTH.md) for the
revision-checked store, concurrency and restart evidence. The combined
candidate preserves the #73 single-read reconciliation of ambiguous writes;
no replay or live probing is enabled.
