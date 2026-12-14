# Prompt Stage Checklist

This is the source-of-truth checklist for the sequential implementation prompts in docs/prompts/. Update this file whenever a stage changes status or a new stage prompt is issued. Do not mark a stage complete merely because code exists: use CI, tests, target-environment verification, and the phase acceptance criteria.

**Binding scope:** [TECH_STACK_FINAL.md](architecture/TECH_STACK_FINAL.md), [ADR-008](architecture/adr/ADR-008-mandatory-polyglot-stack.md), and [roadmap](ROADMAP.md) govern all phases. Gemini-only BYOK supersedes multi-provider and 200+ requirements for Phase 06. Historical evidence and statuses below are preserved.

**Continuation after 967fa29** — The [source checklist](migration/INTEGRATION_IMPLEMENTATION.md#continuation-from-967fa29) records implementation by commit. The [next increments](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-03703f7) cover consented recovery, workflows, native routing, isolated previews and approved delivery. See [adaptive runtime, policy and compute changes](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-d92c96a). Phase acceptance is unchanged.

**Integration draft:** [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) delivers consolidated implementation with the owner's implementation-only process. Track current source coverage and open requirements in the [roadmap](ROADMAP.md) and [integration record](migration/INTEGRATION_IMPLEMENTATION.md). Earlier evidence below applies to its original revision. Hosted Auth, production activation, payments and paid AI require separate authorization.

| Stage | Prompt / workstream                       | Status       | Exit condition / note                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ----- | ----------------------------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 00    | Repository audit and product discovery    | [x] Complete | Audit, requirements, backlog, and risk records committed                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 01    | Technology and architecture decisions     | [x] Complete | Owner-approved ADRs recorded on 2026-11-28                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 02    | Project foundation                        | [x] Complete | Foundation implemented; application CI passed                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 03    | Supabase database foundation and security | [x] Complete | Hosted project ACTIVE_HEALTHY/Postgres 17.12; migrations 001–008 applied; six public tables have RLS enabled and forced; grants, policies, Storage and synthetic remote tenant checks verified; hosted types generated. See docs/PHASE03_HOSTED_IMPLEMENTATION.md.                                                                                                                                                                                                                          |
| 04    | Authentication and workspace management   | Implemented  | Identity, sessions, profiles, workspaces, roles, invitations and transactional email transport. Hosted Auth SMTP and controlled inbox acceptance are pending.                                                                                                                                                                                                                                                                                                                               |
| 05    | Application shell and design system       | Implemented  | Responsive ThinkFrame shell, activity, real workspace metrics, navigation, themes and account settings. Integrated acceptance is pending.                                                                                                                                                                                                                                                                                                                                                   |
| 06    | Provider gateway                          | In Progress  | Gemini-only BYOK, Vault, health, streaming, quota and receipts with Go/gRPC. Added file-backed worker and broker secrets and transactional connection binding for dependent requests. Live activation requires independent eligibility, billing and receipt evidence.                                                                                                                                                                                                                       |
| 07    | Model registry and Model Hub              | Implemented  | Python-backed model detail, capabilities, account-scoped favorites and recents.                                                                                                                                                                                                                                                                                                                                                                                                             |
| 08    | AI chat                                   | In Progress  | Gemini and local history, cancellation, reconnectable snapshots, continuations, regeneration, edit-as-new, text attachments, retained history search, pinning, labels, archive and objective intake. Rich attachments and grouped multi-turn threads remain open.                                                                                                                                                                                                                           |
| 09    | Model comparison and AI routing           | In Progress  | Comparison of released answers includes settled token totals, queue-to-answer time and optional local synthesis of authorized excerpts. Capability selection and ingress are bounded. Separate model authorization, concurrent model comparisons and automatic fallback across eligible accounts remain open.                                                                                                                                                                               |
| 10    | Agent runtime                             | In Progress  | Shared intent selection and validated plans, local fenced checkpoints, private versioned objective presets and hosted resume from settled request history. Rich configurable specialist policies and hosted root lifecycle controls remain open.                                                                                                                                                                                                                                            |
| 11    | Tool registry and approvals               | In Progress  | Rust sandbox, document sharing approvals and single-use grants for the local answer agent to measure or hash the original prompt. General external effect approvals and durable agent tool history remain open.                                                                                                                                                                                                                                                                             |
| 12    | Knowledge base and memory                 | In Progress  | CSV, JSON, text and Markdown ingestion, embeddings, pgvector retrieval, memory and durable document and memory references with repeated authorization. Native clients can select saved retrieval and see citations. Personal collections filter text, vector and local agent retrieval. Richer binary parsers remain open.                                                                                                                                                                  |
| 13    | Multi-agent teams                         | In Progress  | Bounded local delegation, dependency waves, synthesis, reassignment, separate worker claims and recovery of committed child replies. Gemini supports bounded child delegation and advances serially with independent consent. Deeper hierarchy and hosted adaptive recovery remain open.                                                                                                                                                                                                    |
| 14    | Workflow automation                       | In Progress  | Conditional workflow editor, scheduled plans, triggers, version history, JSON exchange and explicit handoff from a successful node to a durable local objective. Fully scheduled adaptive nodes and richer graph editing remain open.                                                                                                                                                                                                                                                       |
| 15    | Productivity studios                      | In Progress  | Five local studios, editable text assets, project grouping, private versions, import and export, task reuse and Rust tool grants. Project membership, planning and shared artifact lifecycle remain open.                                                                                                                                                                                                                                                                                   |
| 16    | Creative media                            | In Progress  | Queued Rust header sampling and PCM peak and RMS analysis, browser image resize, video frame capture, local voice playback and PNG export. Private storage includes upload, listing, frame persistence, download and deletion. Large-file processing jobs and supported generative endpoints remain open. The restored source-bound composite video and generated CTC SRT/VTT paths are in 54000/56000, with fixed audio enhancement presets and five-client export; no runtime acceptance. |
| 17    | Local and hybrid AI                       | In Progress  | Isolated llama.cpp, C++, Transformers, PyTorch, training and promotion, CUDA admission and optional shared GPU lock. One-way hosted-to-local synthesis requires explicit consent. Automatic hybrid routing and hardware acceptance remain open.                                                                                                                                                                                                                                             |
| 18    | Integrations and marketplace              | In Progress  | Opt-in GitHub public profile OAuth, leased opt-in synchronization, signed public push hints, Gemini credentials, workspace marketplace for agent presets and workflows, private installation and withdrawal. Broader integration adapters, agent grants and policy-controlled external effects remain open.                                                                                                                                                                                 |
| 19    | Organization, analytics, and billing      | In Progress  | Organization roles, audit and usage exports, retained job performance metrics, daily workspace limits and change history. Optional free reporting subscriptions provide monthly receipt records. Commercial plans, invoicing and broader enterprise administration remain open. Payments and paid inference stay disabled.                                                                                                                                                                  |
| 20    | Desktop and mobile clients                | In Progress  | Tauri approved workspace destinations, SwiftUI and Compose live specialist activity, session, chat, approvals and notifications. Apple and Android support hosted objective intake, review and advancement plus local knowledge selection. Broader parity, platform builds and signing remain open.                                                                                                                                                                                         |
| 21    | Production readiness                      | In Progress  | Docker, Terraform, TLS proxy, bounded production logs, private metrics, file-based secrets, encrypted backup timer and existing recovery tooling. Off-host storage, environment provisioning, operational acceptance and rollout remain pending.                                                                                                                                                                                                                                            |

## Status legend

- [x] Complete: all acceptance criteria are implemented, tested, and verified.
- Implemented means integrated source exists. Accepted or Verified requires evidence.
- [ ] Not started: no implementation work has been accepted for the stage.
- [!] Blocked: a specific external dependency or approval prevents progress; describe the blocker.

## Operating rules

1. Issue and execute one phase prompt at a time.
2. Keep docs/ROADMAP.md, docs/PROGRESS.md, and this checklist consistent.
3. Distinguish CI test databases from the connected hosted Supabase project.
4. Do not require the owner to use a local terminal, CLI, or Docker. Use GitHub Actions and connected remote integrations where available.
5. Never claim hosted deployment, external email delivery, or production readiness without direct verification.
6. Use dependency order for implementation. Track external acceptance independently.

## Historical Phase 04 and 05 evidence

- Phase 04. Hosted migrations 004 and 009–014 applied. Signup/sign-in/callback, verification resend, password recovery/reset, profile/avatar, personal/organization workspaces, settings, memberships, invitation lifecycle, audit history, token digest/rotation, durable expiry, and database resend cooldown are implemented. Hosted RPC privilege/search-path checks, synthetic invitation tests (rolled back), security/health advisors, and hosted RLS checks passed. Application CI passed on code snapshot 6f28473: format, lint, typecheck, 38 unit tests, production build and 5 Playwright browser smoke tests (run 46139799192). Database CI passed on the same snapshot (run 46139799244): migration replay, DB lint, pgTAP, type generation and generated-type/application typecheck. Remaining: deployed HTTPS app and runtime config; hosted Auth Site URL/redirect allow-list/email confirmation/Auth SMTP; separate Resend invitation delivery; live controlled-inbox signup/confirmation/login/recovery and invitation acceptance/rejection/expiry/cooldown/tenant-role journeys. Vercel is deferred by owner; no hosting deployment has been created.
- Phase 05. Shell components and 61 unit tests committed. On remediation commit `5cdbe84`, format/lint/typecheck, 61 unit tests, production build and 6 Playwright smoke tests passed; database CI passed. One duplicate DB run had a port collision. Authenticated browser/responsive verification at six viewports and automated accessibility/contrast checks remain outstanding. Phase 04 remains partially complete. See docs/PHASE05_IMPLEMENTATION.md.

Phase 05 follow-up: CI successfully initialized disposable Supabase and synthetic user, but formatting/parser failed before test execution. The TypeScript axe-test syntax was fixed in `f1f4b0a80bcd405d18732371861d6005e6eb3f91`; final CI evidence is pending.

CI security refinement: local Supabase startup output is suppressed to avoid printing generated service keys, and the ephemeral anon/service keys and generated E2E password are masked in GitHub Actions logs. No secrets are committed.

## Authenticated E2E remediation update

The first full CI browser execution exposed a real public-environment bundling defect: the client helper passed the complete `process.env` object to validation, preventing Next.js from statically replacing `NEXT_PUBLIC_*` variables in the client bundle. The authenticated browser therefore displayed a missing Supabase configuration alert and all login-dependent scenarios failed before authentication. Fixed in `env.ts` by referencing each public variable directly, with a regression unit test. Re-run CI on the fix commit is required before acceptance. Responsive and axe tests did not reach their intended authenticated states in the failed run; no responsive/accessibility pass is claimed.

Latest Application CI was blocked at Supabase CLI installation by a GitHub API rate limit (`setup-cli@v1` resolving `latest`). Both workflows now use `setup-cli@v3` with `v2.stable` to avoid the GitHub release lookup and pin the CLI major; rerun verification is pending.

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

## Consolidated Phase 06 implementation

See [Phase 06 crosswalk](PHASE06_CONSOLIDATED_IMPLEMENTATION.md) for the
candidate scope and outstanding live acceptance. Phase 04/05 remaining
acceptance is deferred until after Phase 21 implementation.

[Subsequent source changes](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-94efabb) include adaptive private context, retained thread deletion, scheduled tool lifetime restrictions and native project, attachment, approval and recovery interfaces. Existing release gates are unchanged.

[Scheduled dependencies, role-scoped public metadata, and private speech job sources](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-5bafc69) are recorded separately from external activation.

[Additional source](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-8950ab5) covers pre-start recovery, scoped planning, pro forma estimates, native Knowledge and studios, and Terraform deployment inputs. Payments and rollout remain inactive.

[PR 90 source through 7869c1e](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-299e136) includes scheduled joins, role admission, routing and context updates, project administration and proposal controls. Acceptance remains separate.

[PR 90 source through e3f6cae](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-1bf0620) covers local structural delegation, optional OCR, graphic and instrumental composition, native template installation and schedule controls.

[PR 90 source through d9ee066](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-36d7cf5) includes production infrastructure definitions, encrypted transcript files and one-use research citations. No hosted activation.

### PR 90 implementation continuation after cf10913

[Source evidence](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-cf10913) extends Phases 06 and 08–13 with released metrics, scoped context, objective intake, specialist budgeting and OCR. Phases 15–16 and 18–21 add a bounded MP3 path, researcher attribution, optional infrastructure and native governance. Acceptance and production activation remain separate.

Phases 12, 14, 16, 20 and 21 have additional [source evidence and rollout dependencies](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-35abaa8) for isolated recognition, workflow recovery, native controls and encrypted media archives. Acceptance status is unchanged.

The [2026-12-14 continuation](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-9b7b6d4) records model ranking, specialist intake, recovery, Python workflow controls, mobile frame capture, capacity views and timer metrics. Phase and acceptance gates remain unchanged.

See [private source protection and project integration](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-e13836a) for the latest Phase 06, 08, 10–12, 15–16, 18 and 20–21 additions. No automated checks or external providers were activated.

The [current checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#resume-checkpoint--2026-12-14) includes the private retrieval migration and delivery controls. All source increments remain separate from external acceptance.

### Route and private media implementation

Phases 06, 08–10, 13, 16, 17 and 19–21 remain in progress. [Source increments and pending work](migration/INTEGRATION_IMPLEMENTATION.md#route-and-media-checkpoint) include the route chooser, retained source transfers, local compute admission, private neural jobs, native media and optional infrastructure. No new verification or release status.

### Shared route source

- [x] Retained transfer allocations, template lifecycle, internal subscription records and mixed ingestion on API and clients.
- [ ] Remaining phase work and [first replay prerequisite](migration/INTEGRATION_IMPLEMENTATION.md#shared-route-checkpoint). No acceptance or activation recorded.

### Private vision and route cancellation

Phases 13, 16, 17 and 20–21 add source-bound vision, cancellation controls and GPU placement. See the [checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#private-vision-checkpoint). No acceptance changes.

### Reviewed workflow release and compute history

Phases 13–14 and 19–21, AAI-04/06–09 and sprints 2, 4–8 include occurrence-level review, delayed release and retained slot reports. See [source and outstanding work](migration/INTEGRATION_IMPLEMENTATION.md#workflow-and-capacity-checkpoint). No new acceptance evidence.

### Native desktop workspace

Phase 20, AAI-08/09 and S7 now include independent Tauri session management, route consent and activity controls. The remote workspace retains its isolated webview. See [implementation and remaining parity](migration/INTEGRATION_IMPLEMENTATION.md#desktop-bridge-checkpoint). No platform acceptance recorded.

### Reviewed conversation transfers

Phases 06, 08, 09 and 20, AAI-02/06/08 and S2/S5/S7 include reviewed follow-ups in five clients. The existing queue, consent and receipt gates still apply. [Source and remaining work](migration/INTEGRATION_IMPLEMENTATION.md#reviewed-conversation-checkpoint). Runtime acceptance pending.

### Loaded context and released evidence

Phases 06, 09, 13, 17 and 20, AAI-03/04/05/06/07/08 and S2/S5/S6/S7 now include context-bound local selection, reviewed inventory changes and local synthesis of retained sibling outputs. [Commit evidence and open work](migration/INTEGRATION_IMPLEMENTATION.md#model-lifecycle-and-synthesis-checkpoint). No runtime acceptance recorded.

### Private media operations

Phases 12, 16, 17 and 20, AAI-06/07/08 and S2/S6/S7 include scoped offline processing, source receipts and retained visual answer search in five clients. [Source records and open work](migration/INTEGRATION_IMPLEMENTATION.md#private-processing-checkpoint). No runtime acceptance recorded.

## Registered loaded-context binding · 2026-12-14

Registered local routes now publish advertised, configured, loaded and effective runtime context and slot counts through the existing listener registry. Reviewed route decisions bind the complete profile; the first registered claim records objective, route revision, artifact/device/inventory identity, worker/fence and generation ceiling in the existing local run. Replacement fences must retain that profile; specialists independently check their runtime. All five route clients display context state and conservative input/output allowance, distinct from exact template token counts at dispatch. Migration 20261214055000 is source-only. The existing 4096 platform ceiling remains; missing observations block execution.

Source commits `70f394e65e859d59349e7ad1b50cdfd28a8c04db` and `419816f078cddd2efcd8638647b165eef3cbadac`. AAI-03, AAI-04, AAI-05, AAI-07, AAI-08, AAI-09; S2, S5, S6, S7. No validation, CI inspection, hosted migration, activation or deployment. Historical registered jobs without a complete profile cannot be silently rebound; drain or obtain a fresh reviewed route. The original live head did not contain migration 54000 or the documented composite-media implementation; those missing components are unfinished. Next restore the missing media source and continue mixed local/Gemini graph placement.

## Private media restoration and timed captions · 2026-12-14

Source commits `6f26e1b3fd13d24f61368e4868a1fc3295f06b19` and `d18e09275fa6303865586cc6bf1e28f1e622662b` supersede the earlier missing-media checkpoint. The existing 54000 migration name is now present on the remote integration branch; 56000 extends its source-bound ledger with SRT/VTT artifacts. Approved workspace-bound BLIP plus CPU speech routes combine bounded sampled-frame evidence, local transcription and optional private subtitle sidecars. Independent source versions and digests fence publication. Supported private media now includes FLAC, Ogg, M4A and Matroska, in addition to the earlier formats. Fixed offline audio presets add denoise, speech filtering, leading-silence removal and a three-second clip. The existing imageio-ffmpeg 0.6.0 pin is retained for the neural image and added to speech inference; no unapproved models were downloaded. Caption-only routes use a registered CPU recognizer's emitted CTC word offsets and actual convolutional stride, group bounded monotonic cues, and fail closed when offsets are unavailable. These are decoded-audio-relative timings, not verified dialogue or a guarantee of alignment to every container's video timeline. The five clients can select caption sidecars and preview/export receipt-verified SRT/VTT artifacts; source and output remain private with the existing expiry and erasure controls. Phases 16, 17 and 20, AAI-06/07/08 and S2/S6/S7 remain In Progress. No runtime validation, tests, CI inspection, hosted migration, deployment or activation performed. Next: automatic reviewed mixed-model graph scheduling; full timeline/long-file media processing and hardware/runtime acceptance remain open.

## Reviewed mixed-model objective graph · 2026-12-14

Source commit `0ce19ac7ccac26993da8a8f160b45282b7a9b45f` and prepared migration `20261214057000_reviewed_route_graph.sql` extend the existing route roots and legs. A reviewed local planner run produces a strictly validated JSON plan of one to three independent text specialists and one local final synthesis. The exact retained planner-release digest binds the plan. Each branch uses the existing credential, model, context, quota, output, shared-budget, lease and consent checks; the graph grants no authority, reserves nothing when read/bound, cannot add unreviewed branches, and never sends unrelated plan text to Gemini. Atomic per-node admission allows each node once and requires current released dependencies; local fan-in waits for all branch releases and retains transitive source authorization. Next.js, Python web, Tauri, SwiftUI and Compose can draft/review/bind the plan, refresh its durable node state and preview/approve a ready node. Local-only plans reject Gemini assignments. Failure/expiry/erasure leaves the affected graph unavailable or blocked; no automatic uncertain replay or automatic provider transfer. The current graph shape is deliberately bounded fan-out/fan-in, not arbitrary mixed DAGs, automatic dispatch without approval, general tool/media-node graphs or adaptive replanning of failed branches. AAI-03/04/05/07/08/09 and Phases 10/13/17/20 remain in progress. Runtime, model output compatibility, migration replay and client acceptance remain unverified under implementation-only scope.

### Provider readiness, measured hardware and temporal evidence (2026-12-14)

Implementation-only source increments: `6a9f72c01067cd7b6eb9f17bae3978e41f8a7aef` adds forward migration `20261214058000_provider_readiness_metrics.sql` and extends Gemini worker/pressure observations and the private operations dashboard with current credential and worker binding, independent account/free-model/billing/health evidence, and provider/model/user/workspace request and token window headroom. Absent, stale or incomplete evidence is unavailable; metrics do not authorize or dispatch inference. `18df720869accdfab83825b10b942e51bcf409b2` adds the optional authenticated loopback host exporter (8067) for measured CPU activity, memory and visible NVIDIA device utilization/VRAM, with no tenant or device UUID labels. The systemd service requires operator-configured credentials, host driver access and explicit activation; select `hardware` in the operations dashboard worker list. Measured values are distinct from allocation reservations.

`473212705b4ebd15a573fbdf716b774a1cfb22dd` adds decoder-observed frame presentation timestamps and bounded ordered visual samples, optional real tokenizer language metadata, and audio PTS association only when the resampled PCM clock and contiguous decoded sample count are verified. Subtitle sidecar alignment remains explicitly unverified; repeated sampled answers are not continuous scene recognition. Existing source, output, speech deployment and processor digests, 4 MiB input/20-second audio limits, private receipts and cancellation boundaries remain. Re-registration of the changed approved codec artifact is required for activation; no model or service was activated. Caption revision editing, broader mixed graph scheduling/recovery, complete compute/governance accounting and other outstanding phase source work remain open. No validation, migration replay, CI inspection, deployment or hosted calls were performed.

## Exact loaded-tokenizer route preview · 2026-12-14

Registered local route previews now obtain exact non-generative chat-template token counts from the loaded llama.cpp or Transformers listener. The exact route and full context profile are rechecked around tokenization; unavailable counts block eligibility instead of falling back to a byte estimate. This improves route selection but does not replace exact dispatch-time accounting for later planner, knowledge, tool and specialist prompts. Phase 17 and AAI-03/04/07 remain In Progress.
