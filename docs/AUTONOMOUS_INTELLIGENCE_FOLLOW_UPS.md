# Autonomous intelligence — implementation follow-up register

Status: Implemented in part in [draft PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90). Runtime acceptance is pending.

Source of truth: [ADR-009](architecture/adr/ADR-009-autonomous-adaptive-intelligence.md)
and [core intelligence design](architecture/AUTONOMOUS_INTELLIGENCE.md).
All work must preserve [ADR-008](architecture/adr/ADR-008-mandatory-polyglot-stack.md),
existing roadmap phases, provider policy and release gates. No new testing
phase is introduced; acceptance remains separate from source delivery.

## Baseline and reuse

The documentation baseline is `develop-python-first-polyglot` at
`41ba34ad168af25ce5cd72266b3824c2eca6bd34`. Its integration into
`Develop` is tracked by [PR #49](https://github.com/Athithiyan-org-s/ThinkFrame/pull/49).
Do not fork another incompatible runtime. Review and reconcile these open
candidates against their exact current heads before editing:

| Candidate | Existing evidence / integration follow-up |
| --- | --- |
| [PR #74](https://github.com/Athithiyan-org-s/ThinkFrame/pull/74) | Bounded plan validation, agent API/runtime candidate |
| [PR #86](https://github.com/Athithiyan-org-s/ThinkFrame/pull/86) | Consolidated polyglot delivery candidate |
| [PR #87](https://github.com/Athithiyan-org-s/ThinkFrame/pull/87) | Python migration candidate with custom engine, SDK, LangGraph, Gemini agent and worker paths |
| [PR #72](https://github.com/Athithiyan-org-s/ThinkFrame/pull/72) | Governed Gemini gateway candidate; preserve eligibility and quota boundary |
| [PR #88](https://github.com/Athithiyan-org-s/ThinkFrame/pull/88) | Supabase migration history reconciliation; preserve exact SQL and history |

Read-only source inspection of `feat/full-typescript-to-python` found
`apps/core-api/agent_plan.py`, `agent_engine.py`, `agent_graph.py`,
`agent_sdk.py`, `agent_runtime.py`, `gemini_agent.py`,
`durable_worker.py` and `redis_coordination.py`.
The inspected engine driver selected one ready task at a time; the inspected
LangGraph wrapper iterated a step counter. The Gemini agent candidate used a
fixed draft/review/finalize pipeline, while the synthetic runtime also had
fixed role restrictions. This describes the inspected candidate before integration. Redis wake hints
already preserve PostgreSQL authority. Inspect, integrate and extend these
boundaries instead of replacing them. This inspection did not execute code,
run CI or establish live acceptance.

## Ordered implementation backlog

Each ID is stable and should appear in its implementation PR, commit notes
and acceptance evidence. Statuses reflect the new requirement only, not
completion of historical roadmap phases.

| ID | Phase | Implementation | Dependency | Status |
| --- | --- | --- | --- | --- |
| AAI-01 | 00–01 | Reconcile agent and polyglot candidates; map exact current contracts and conflicts | ADR-009 review | Implemented. Exact-head reconciliation and rollback are recorded in the integration record. |
| AAI-02 | 08, 10 | Add objective intake, root run contract and one-agent fast path | AAI-01, governed chat/agent baseline | In Progress. Local and Gemini fast paths, hosted objective intake, explicit per-call consent and root replay in 3322d5d. 9047fc0 and c87bce6 add mobile and compatibility intake. Long prompts still use direct chat. 47ac639 and df9c139 integrate grouped Gemini turns and adaptive local response streaming. |
| AAI-03 | 10 | Add autonomous intent assessment, capability registry, structured plan proposals and validator | AAI-02 | In Progress. 3322d5d shares multipart intent detection and strict DAG proposals across local and hosted execution. Deeper resource estimation remains open. d933320 constrains role selection, concurrency and planning capacity using the saved policy. |
| AAI-04 | 10, 13 | Persist adaptive plan revisions, agent identities, dependency graph and shared root budget | AAI-03 | In Progress. 3322d5d reconstructs hosted nodes, 179974e persists local claims and b689f86 preserves exact knowledge references. An opt-in private PostgreSQL plan ledger now stores validated hosted manifests, graph revisions and plan digests independently of the planner response, bound to the original root job and protected by optimistic revision fencing. Migration 20261214013000 is prepared only; activation remains off. durable_jobs remains the sole execution ledger. b16be3e adds a forward repair for caller-bound SHA-256 plan integrity and append-only revisions, plus root-bound output ceilings and atomic per-child reservation in the existing dispatch ledger. Retained children expose metadata-only lineage after the original root expires. Explicit group deletion binds the exact retained IDs and rejects active/unsettled groups. No expired prompt or plan is restored. Aggregate input/cross-account capacity and independent hosted concurrency remain open. b7aa3c4 records hosted child slots and root stops. d933320 persists local policy on the job. Source c12228c prepares 18000, adding an optional independent five-scope effect-capacity policy, immutable exact caller consent for hosted requests, atomic capacity checks at claim and the fenced pre-effect marker, and actor-scoped status across web and native. The existing single-flight admission is preserved; broader parallel scheduling and activation remain open. Shared hosted input and total-token ceilings are anchored to the original root reservation and the existing bounded call count. Claim and fenced dispatch charge all unsettled reservations at their full bounds; only matching independent zero-cost receipts release unused capacity. Clients expose charged, verified and unsettled usage; a blocked budget prevents new dispatch. A pair that exceeds the budget can fall back to an individually affordable child with its own consent. Source 38e5bf4 and 0c82601; migration 23000 prepared only. Optional caller-selected aggregate hosted input and total-token ceilings are now bound to the immutable root manifest, preflighted against current token evidence and independently enforced by the existing shared-budget claim and dispatch barriers. These caps only narrow the original envelope; unresolved charges remain conservative, and local recovery is separately authorized. Next.js, Python web, SwiftUI and Compose expose the limits for new objectives. Older root manifests remain unchanged. Registered local route binding and specialist dispatch fencing are prepared in migrations 30000/31000; operational acceptance remains open. Registered local route binding now commits atomically with a workspace/capacity-filtered shared lease (migration 33000, prepared only). |
| AAI-05 | 13 | Implement dynamic team allocation, parallel/sequential execution, bounded delegation and fan-in | AAI-04 | In Progress. 172bda5 adds a single dependent delegation within available capacity. 179974e distributes local text specialists. e1edaea shares bounded delegation with hosted objectives. Hosted Gemini graphs keep three child slots including final synthesis; planner roots have two specialist children, and structured specialist roots can have two further specialists. b16be3e binds new child consent, deterministic node identity, dependency lineage and root output reservation atomically. The existing one-in-flight actor/workspace admission remains unchanged. d933320 constrains the DAG, parallel waves and reassignment to allowed specialists. Deeper delegation and independent hosted concurrency policy remain open. Source c12228c prepares 18000, adding an optional independent five-scope effect-capacity policy, immutable exact caller consent for hosted requests, atomic capacity checks at claim and the fenced pre-effect marker, and actor-scoped status across web and native. The existing single-flight admission is preserved; broader parallel scheduling and activation remain open. Default-off sibling batches now admit at most two independent children atomically; per-child digests, root budget reservations, lineage, one-in-flight defaults and operator capacity policy remain enforced. Explicit mixed graphs can now send only saved model assignments to the existing opt-in distributed specialist workers, preserving the root fence, role/dependency checks and per-node output ceilings. Tool grants stay on the coordinator. Combined receipt recovery does not advance the wave revision until model adoption and tool observation finish. Optional two-sibling admission now checks actual headroom across the five independent scopes, including queued/running work and unresolved claims without double-counting request IDs. It rechecks under the serialized policy write in the same enqueue transaction; later claims still independently enforce quota, consent, lease and budget. Ordinary single-flight admission remains unchanged. Scheduled branches support a human-authored complete/partial condition on the primary retained local objective. The worker uses durable finish reason and incomplete-task metadata, not model-written instructions; an unmet condition records condition_skipped without creating work. Existing join, eight-node, authorization, retention, quota and cancellation bounds remain. The Next editor and JSON-based Python and native review surfaces carry the condition. Registered local route binding and specialist dispatch fencing are prepared in migrations 30000/31000; operational acceptance remains open. |
| AAI-06 | 11–12 | Integrate approved tools, isolated Rust execution, scoped knowledge and memory | AAI-03, phase prerequisites | In Progress. 172bda5 adds single-use Rust grants. 5e99911 and b689f86 extend ingestion and scoped references. 83bd34c scopes retrieval to personal collections. d020b7a binds durable local grants to a concrete scheduled task and input digest with dispatch fencing, history and pre-dispatch revocation. 1f6d32c exposes revocation in both mobile clients. a30c54e extends the artifact ledger to objective/task-bound retained outputs, independent administrator/author decisions and authenticated offline receiver receipts; no ambiguous delivery is replayed. Additional external action types and runtime acceptance remain open. Independently contributed 26ea709 repairs the objective-bound export migration and 1598475 hardens parallel same-role grant claims; both are preserved. 40016b7 adds first-matching-role grants and a personal metadata journal. 2cd99e1 and e07d4d8 add office text intake. ORCID continuation now uses a signed, single-use actor/workspace/revision/snapshot cursor and a separately stored digest to reject replay; external lookup still requires an explicit user action. The shared external-effect approval path now binds exact artifact versions and released agent output; separate author consent, administrator approval, dispatch-time rechecks, one-use claims and signed uncertain-outcome receipts remain mandatory. Local pure-tool grants are actor/workspace/objective/task/action/payload-bound and fenced. Legacy unconsented Gemini write RPCs are revoked; consent is checked even with capacity policy disabled. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. Additional third-party action types, operational configuration and acceptance remain open. Dedicated human-approved local procedural media generation uses the existing isolated Rust sandbox and pure workflow checkpoint path; no agent-generated grant or external effect. |
| AAI-07 | 13–14 | Implement observe/evaluate/replan, cancellation, recovery, fencing and Redis/Go dispatch coordination | AAI-04, AAI-05 | In Progress. 179974e recovers completed specialist work, rejects stale replies and treats uncertain calls as unavailable. Provider failures after dispatch still require reconciliation. b7aa3c4 enables one revision for partial released work. df9c139 reserves the planner before dispatch. f80e3ac binds the terminal workflow handoff to the trigger receipt. Optional hosted plan writes now lock the root job and use optimistic plan revisions; no dispatch, receipt or one-in-flight policy changed. Source c12228c prepares 18000, adding an optional independent five-scope effect-capacity policy, immutable exact caller consent for hosted requests, atomic capacity checks at claim and the fenced pre-effect marker, and actor-scoped status across web and native. The existing single-flight admission is preserved; broader parallel scheduling and activation remain open. Hosted plan revisions and root/child lineage survive coordinator replacement within retention; recovery is metadata-only after root expiry, and group forget/purge follows retained-job deletion. Sibling effect claims are independently capacity-gated. Shared hosted input and total-token ceilings are anchored to the original root reservation and the existing bounded call count. Claim and fenced dispatch charge all unsettled reservations at their full bounds; only matching independent zero-cost receipts release unused capacity. Clients expose charged, verified and unsettled usage; a blocked budget prevents new dispatch. A pair that exceeds the budget can fall back to an individually affordable child with its own consent. Source 38e5bf4 and 0c82601; migration 23000 prepared only. Explicit mixed graphs can now send only saved model assignments to the existing opt-in distributed specialist workers, preserving the root fence, role/dependency checks and per-node output ceilings. Tool grants stay on the coordinator. Combined receipt recovery does not advance the wave revision until model adoption and tool observation finish. Separately retained, independently released hosted answers can be selected from the objective recovery view for a new local team run, with exact excerpt/receipt preview and fresh digest-bound consent. Source rows are locked and rechecked at local enqueue. No expired root is reconstructed, no hosted request is replayed, and the separate local copy has independent retention. Next.js, Python web, SwiftUI and Compose expose the copy workflow. Optional caller-selected aggregate hosted input and total-token ceilings are now bound to the immutable root manifest, preflighted against current token evidence and independently enforced by the existing shared-budget claim and dispatch barriers. These caps only narrow the original envelope; unresolved charges remain conservative, and local recovery is separately authorized. Next.js, Python web, SwiftUI and Compose expose the limits for new objectives. Older root manifests remain unchanged. Registered local route binding and specialist dispatch fencing are prepared in migrations 30000/31000; operational acceptance remains open. Registered workers preflight their configured listener, claim only matching new or identically bound jobs, and retain the existing lease and recovery checks. |
| AAI-08 | 08, 13–15 | Connect default chat/objective entry, user activity, approvals, artifacts and synthesis | AAI-05, AAI-06, AAI-07 | In Progress. 3322d5d, 0789608 and f488bd1 connect hosted objectives, private versions, studio assets and workflow handoff. 9047fc0 supports mobile Gemini objectives and f35ce8b adds native knowledge selection and one-way local synthesis. 47ac639 adds native conversation controls. f80e3ac adds scheduled handoff. 8050a05 and a0dc6ed connect shared studio artifacts and selected repository evidence. SwiftUI and Compose ResearcherWorks now page public DOI selections with explicit user continuation and clear stale-snapshot recovery; the Next BFF preserves 400/409 pagination outcomes. Web, SwiftUI and Compose expose objective-bound artifact approval, author release and receipt evidence. Python exposes exact per-child sibling consent and reconciles already-created children before offering a batch. Broader graph capability coverage and acceptance remain open. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Separately retained, independently released hosted answers can be selected from the objective recovery view for a new local team run, with exact excerpt/receipt preview and fresh digest-bound consent. Source rows are locked and rechecked at local enqueue. No expired root is reconstructed, no hosted request is replayed, and the separate local copy has independent retention. Next.js, Python web, SwiftUI and Compose expose the copy workflow. Registered local route binding and specialist dispatch fencing are prepared in migrations 30000/31000; operational acceptance remains open. Next, Python web and mobile clients now submit reviewed bounded private render designs, inspect history, cancel, erase and explicitly export digest-validated artifacts. |
| AAI-09 | 19–21 | Complete usage metrics, native API parity, performance evaluation, security and approved rollout | AAI-08, existing phase gates | In Progress. 727792e adds admission controls and metrics. 428f8c4 adds device locking and operations profiles. 5e99911 exposes native activity. bc0b3a7 adds receipt statements and ec63f1e adds private media management. Operational acceptance remains pending. ef3ff27 adds a standalone web image, TLS and archive replication. c875fbf adds issued reporting records. 0e960d6 adds time-limited model grants. Source c12228c prepares 18000, adding an optional independent five-scope effect-capacity policy, immutable exact caller consent for hosted requests, atomic capacity checks at claim and the fenced pre-effect marker, and actor-scoped status across web and native. The existing single-flight admission is preserved; broader parallel scheduling and activation remain open. Registered local route binding and specialist dispatch fencing are prepared in migrations 30000/31000; operational acceptance remains open. Offline reviewed Transformers bundle selection/rollback creates a private environment handoff and receipt without activating a model. |

This is dependency order, not a replacement phase numbering scheme. Foundation
work may proceed in compatible isolated branches; multi-agent live activation
must not bypass prerequisites. Phase 10 establishes the bounded engine and
single-agent path; Phase 13 delivers adaptive collaboration; Phase 14 delivers
durable distributed coordination. The final feature is not complete until
all applicable items are accepted. No fixed schedule or server sizing is
assumed.

## Acceptance criteria per follow-up

- [ ] **AAI-01:** Inventory exact branch SHAs, existing APIs, migrations, feature
  switches, tests, provider and worker boundaries. Record reusable components,
  integration conflicts, rollback and evidence without merging/deploying.
- [ ] **AAI-02:** An authenticated simple objective uses one execution agent
  and no forced multi-agent workflow or extra model planning call; preserves
  existing conversation/streaming contracts and persists truthful terminal state.
- [ ] **AAI-03:** Different objectives generate context-dependent validated
  plans and capability selection. Reject invalid graphs, scope expansion,
  missing capabilities and unavailable budgets. No hard-coded complexity
  count or mandatory draft/review/finalize pipeline for all requests.
- [ ] **AAI-04:** Persist plan versions, tasks, dependencies, role instances,
  attempts and atomic shared limits in PostgreSQL; tenant isolation and
  backward-compatible migrations; no double job authority.
- [ ] **AAI-05:** Demonstrate distinct agent contexts, independent tasks
  overlapping in execution, dependent tasks waiting, fan-in, and bounded
  expansion/reduction of the team. Nested delegation inherits parent limits.
- [ ] **AAI-06:** All tool actions and knowledge reads reauthorize identity,
  scope and permissions; approvals, isolated execution and artifact/source
  references enforced. Untrusted output cannot grant new authority.
- [ ] **AAI-07:** Recover after a worker restart from durable checkpoints;
  enforce total budget and cancellation across agents; bounded replanning
  after recoverable failure; no duplicate external effects after ambiguous
  writes; Redis loss cannot lose authoritative work.
- [ ] **AAI-08:** User submits one objective and receives one coherent answer
  with accurate agent/task events, real artifact links, explicit partial or
  blocked outcome, reconnect, cancel and approval actions. Chat is not a
  separate fixed execution path for eligible objectives.
- [ ] **AAI-09:** Record real single-agent baseline versus adaptive quality,
  latency and usage, cross-platform contract compatibility and applicable
  security, failure and recovery evidence. Document rollout and rollback.
  Do not release without owner approval.

## Global definition of done

An implementation PR must reference its AAI IDs, actual changes, exact-head
evidence, unresolved dependencies, known limitations and rollback. Use
Not Started / Planning / In Progress / Implemented / Verified / Blocked
consistent with roadmap definitions; do not mark an item Verified from a
file's existence or mock alone. Preserve historical acceptance evidence.
Provider keys, free-tier eligibility, quotas, user approvals and deployment
remain subject to existing authorization. Do not modify hosted Supabase or
enable production inference as part of documentation work.

See the [source integration record](migration/INTEGRATION_IMPLEMENTATION.md) for exact commits and migration dependencies. The acceptance checklist above is reserved for separate acceptance evidence.

## Implementation after 03703f7

AAI-01 reconciliation is retained. AAI-02 through AAI-05 reuse the model-bound SDK path and execute dependency-ready workflow nodes in bounded waves. AAI-06 adds isolated PDF text extraction and a separate two-person export path. An agent has no grant to queue or approve an export. AAI-07 permits one explicitly consented local recovery only before Gemini dispatch. AAI-08 adds grouped conversation labels, mobile comparison and routing, and desktop destinations. AAI-09 adds opt-in isolated delivery and parser deployments. [Commit evidence and prerequisites](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-03703f7) describe scope. The existing verification checklist remains unchanged.

### Further source integration after d92c96a

- AAI-02 and AAI-03 share structural intake for new requests and preserve legacy hosted replay. A single transformation over a list can use the direct path.
- AAI-04, AAI-05 and AAI-07 recover unclaimed distributed assignments under a newer coordinator fence. Truncation and explicit unresolved questions can select another permitted role. Original limits and uncertain-effect stops remain in force.
- AAI-06 integrates capability metadata, line comparison and caller-selected post-objective tools. AAI-08 connects these to workflow schedules and studios, with retained answer authorization.
- AAI-09 adds capacity policies, release-bound stream timings, workspace-bound compute inventory and Terraform definitions. See [source and outstanding prerequisites](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-d92c96a).

### Source continuation after 94efabb

AAI-02, AAI-03 and AAI-06 integrate private knowledge with hosted adaptive intake. AAI-04 and AAI-07 bind answer tools to job lifetime and consume released termination signals. AAI-08 adds native project work, document previews, delivery review, history management, agent controls and local recovery consent. [Source and migration evidence](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-94efabb) records limits. AAI-01 is preserved. AAI-05 deeper delegation and AAI-09 external operational acceptance remain open.

[Subsequent implementation](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-5bafc69) adds PostgreSQL branch admissions to AAI-04 and AAI-05, reviewed role-scoped GitHub reads to AAI-06 and a Media Studio job surface with network-isolated CPU speech inference to AAI-08 and AAI-09. AAI-07 preserves per-branch admission receipts on restart. These changes do not authorize undisclosed tools, automatic hosted retries or commercial activity.

### Intake and pre-start recovery

AAI-02 and AAI-03 now separate the local planning subject from attached reference content, honor direct execution instructions and collapse identical parallel assignments. AAI-04, AAI-05 and AAI-07 distinguish a reservation from an inference start. Only unused capacity from measured dependencies can transfer within the local specialist budget. AAI-06 and AAI-08 extend native knowledge management and all five studios. AAI-09 adds opt-in Terraform definitions and speech worker metrics. [Commit evidence](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-8950ab5) is separate from acceptance.

### Joint inputs and native consent

[Source after 299e136](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-299e136) extends AAI-02 and AAI-03 with context budgeting, AAI-04 and AAI-05 with same-occurrence joins, AAI-06 and AAI-08 with private source review and project approvals, and AAI-07 and AAI-09 with observed routing and role admission limits. Hosted calls remain serial and separately consented. Neither a measured latency nor a branch result can authorize a provider or tool.

### Structural planning and mobile workflows

[Source after 1bf0620](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-1bf0620) extends AAI-03 through AAI-07 with local structural planning, deeper delegation, checkpoint recovery and isolated PNG recognition. AAI-08 includes local creative composition and native marketplace and schedule operations. AAI-09 adds opt-in OCR service configuration. The hosted budget and approval model are unchanged.

[Source after 36d7cf5](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-36d7cf5) adds a scoped DOI lookup for AAI-06 and AAI-08 and separates user-owned transcript continuity from hosted execution state. AAI-09 includes dedicated production Docker Terraform definitions with Go and mTLS for eligible reads. Rollout and acceptance remain separate.

### Source after cf10913

[Implementation and dependencies](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-cf10913) cover AAI-02 and AAI-03 adaptive Python Studio entry, expanded bounded intake and relative workload estimation. AAI-04, AAI-05 and AAI-07 persist specialist allocations, preserve nested ancestors and share fan-in capacity. AAI-06 adds optional offline scan extraction and user-selected researcher citations. AAI-08 and AAI-09 extend native reporting, comparison metrics and infrastructure controls. AAI-01 remains preserved. These changes do not enable concurrent hosted inference, unattended hosted schedules or ambiguous-effect replay.

### Durable workflow continuation · 2026-12-14

AAI-04, AAI-05 and AAI-07 gain fenced recovery for pure workflow nodes in 4edc08e. The service reauthorizes scheduled context and only restores matching progress. AAI-06 and AAI-08 include caller-scoped progress and explicit cancellation of retained schedule descendants in 4da6d0d and 8a4cca5. AAI-09 adds encrypted media companions in a24a3c0. External effects, hosted schedule consent and operational acceptance remain separate. See the [migration order and checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#workflow-migration-order).

AAI-04 through AAI-08 additionally cover durable one-use specialist grants, paged schedule lineage and shared Knowledge imports in f0beaec through 4795d17. Committed claims survive loss of a coordinator. The agent cannot choose a new tool, expand the prompt scope or transfer its grant. Unused permissions expire with the job. See [the dependencies](migration/INTEGRATION_IMPLEMENTATION.md#additional-migration-dependencies).

### Structured objectives and recovery · 2026-12-14

AAI-02/03/05 use explicit ordered work and joins for hosted specialist intake (5f450be). AAI-04/07 save successful local siblings as they arrive and allow a bounded reassignment after an unusable result (9c8c407). AAI-06/08 include explicit Python web role grants, retained trigger history and node activity (4cde119). AAI-09 includes private backup age signals (92e1fa0) and capacity trends (eba3907). Hosted parallelism, deeper nested delegation and independent runtime acceptance remain open.

### Private context and collaboration

AAI-02/03/05 use only the caller message to schedule structured private objectives. AAI-04/06/07 bind approved private source digests to Gemini work, reject dispatch after revocation, and limit a public DOI grant to one registry. AAI-08 extends local retrieval, private artifacts, marketplace and project boards to the Python UI and collection-scoped Gemini retrieval to browser and native clients. AAI-09 adds opt-in loopback TLS, research and storage configuration. See [changes and migration dependencies](migration/INTEGRATION_IMPLEMENTATION.md#continuation-after-e13836a). No acceptance status changes.

AAI-06 and AAI-08 now include private-only ranking before excerpt allocation and Python artifact approvals. AAI-09 includes a separately configured delivery consumer. The [manual checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#resume-checkpoint--2026-12-14) records the next scoped discovery task, evidence limits and unresolved activation conditions.

### Route selection and retained evidence

AAI-01 reconciliation is unchanged. AAI-02–05 now include governed route intake for the shared adaptive runtimes and persistent source-linked decisions. AAI-06/07 recheck authorization, worker identity, retained evidence, quota and leases. AAI-08/09 add web and native review, private generation and operational profiles. The [checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#route-and-media-checkpoint) distinguishes separate authorized roots from outstanding mixed-root planning. No new milestone accepted.

### Shared route decisions

AAI-02–07 use one root for reviewed model handoffs, admission counters and retained-source checks. Each engine retains its own worker and receipt requirements. AAI-08 exposes the revision, budget and transfer details. AAI-09 includes [migration staging guidance](migration/INTEGRATION_IMPLEMENTATION.md#migration-replay-prerequisite). Automatic cross-engine assignment remains open.

### Private vision and route cancellation

AAI-04–08 include linked stop propagation, specialist reauthorization and reviewed private image questions. See the [checkpoint](migration/INTEGRATION_IMPLEMENTATION.md#private-vision-checkpoint). No acceptance changes.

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
