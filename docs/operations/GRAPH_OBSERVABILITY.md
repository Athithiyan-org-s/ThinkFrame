# Private graph observations

The existing workflow worker can publish bounded graph observations through its existing authenticated loopback metrics listener. The existing private operations dashboard consumes those metrics and retains its bounded in-memory alerts and notification cooldown. This source does not enable telemetry, expose another endpoint to users, create a scheduler, send external notifications or provision infrastructure.

## Source contract

Migration `20261215001500_private_graph_observability.sql` introduced the service-only `worker_graph_observation` RPC. Prepared forward migration `20261215002000_retained_graph_observability.sql` extends that same RPC with the `thinkframe.operator-graph-observation.v2` coverage contract. The original migration is unchanged. The RPC reads the same current graph projection used by the applications, with current actor/workspace membership checks. It restores the caller's request identity after each sampled projection and on exceptional exits, including query cancellation. The operation cannot bind a plan, create a grant, admit a node or trigger a tool. The shared graph projection retains its existing idempotent media reconciliation from authenticated receipts; telemetry introduces no independent settlement decision or inference of process release.

The RPC returns only enum/boolean facts and aggregate quantities. It removes root/job/node identities, graph definitions, private prompts, source excerpts, artifact paths, model identities and credentials before the response leaves PostgreSQL. Python reuses the authoritative graph presentation rules to classify execution states; malformed or stale observations become unavailable telemetry.

`graph_observability.py`, `workflow_worker.py`, `durable_worker.py` and `worker_observability.py` connect the read to the existing worker. Sampling has its own three-second deadline and fifteen-second interval. Graph telemetry failure cannot block dispatch or erase the separate queue/readiness sample. Samples expire after forty-five seconds. Only the workflow exporter publishes `thinkframe_worker_graph_*` gauges, with fixed field names and no tenant labels.

## Coverage and meaning

The candidate set contains every retained bound graph created within the last twenty-four hours and every older retained bound graph with outstanding work. Outstanding work means an actual queued, running or reconciliation-required root/descendant/controller job; a local prompt reservation in `reserved`, `dispatched` or `uncertain`; a Gemini quota reservation in `reserved`, `claimed` or `ambiguous`; a media leg in `reserved` or `unresolved`; or the root's explicit historical-media uncertainty flag. A retained budget ceiling or cumulative resource charge alone does not establish that a process or provider request remains active.

The complete candidate counts and the selected root identities come from one PostgreSQL statement snapshot. The pass selects at most sixteen roots, first taking the oldest unsettled candidates and then the newest remaining recent candidates. Root identities stay inside PostgreSQL. The response reports these coverage quantities:

| Field | Meaning |
| --- | --- |
| `roots_total` | Complete count of recent bound graphs plus older unsettled bound graphs at the selection snapshot. |
| `recent_roots` | Bound graph roots from the last twenty-four hours. |
| `older_unsettled` | Older bound graph roots that retain at least one outstanding attempt, reservation or explicit media uncertainty marker. |
| `unsettled_total` | All candidate roots with outstanding work, including recent roots. |
| `sampled`, `sampled_unsettled`, `sampled_older` | Selected projections, with unsettled and older cohort counts; selection remains capped at sixteen. |
| `unavailable` | Selected roots whose current authorized graph projection could not be obtained. |
| `truncated` | More candidates exist than fit in the selected sample. |

The Python contract enforces `roots_total = recent_roots + older_unsettled` and the exact sampling bounds. Per-node state, root outcome and reservation-detail gauges still describe successfully obtained **sampled projections**. They are not complete fleet totals when the sample is truncated or a projection is unavailable. An expired, erased, inaccessible or concurrently changed graph remains counted in the candidate snapshot when its retained ledger evidence qualifies it, but its unavailable projection never becomes an empty successful graph. Counts can remain conservatively positive for a pass when normal authenticated reconciliation settles a receipt during projection.

Gemini ancestry includes retained child runs and the existing immutable objective-dispatch links. Exact graph admission digests also retain attribution to an outstanding quota row after its private request payload is erased. The observer never reconstructs an erased prompt, recreates a child or interprets an expired authorization as permission to execute. Fully erased graph roots are outside this retained-bound-graph projection; the separate provider-pressure metrics still report their retained provider reservations when those rows remain.

The dashboard shows:

- Node execution, dependency waits, resource waits, additional approval and independent receipt waits.
- Partial root outcomes, expiration, pending revision proposals and revoked grants.
- Retained unsettled local, Gemini and media reservations.
- Explicit uncertainty in historical media accounting.
- Complete counts of older unsettled graph roots, with a local operator warning that persists while their retained evidence remains outstanding.

Approval requests, revoked grants and pending proposals are ordinary governance states, not automatic failures. Uncertain effects, older unsettled work and resource waits use the existing operator-alert path. The dashboard marks incomplete detailed coverage explicitly. Missing, unavailable, truncated or invalid coverage never clears prior workflow alerts. Metrics never authorize a request or establish that a reservation can be refunded. Compute occupancy remains separate from measured hardware utilization, and independent provider usage remains separate from quota reservations; the optional hardware exporter is unchanged.

## Operational boundary

The existing metrics and operations token files, loopback binding, private access policy, bounds and cooldown remain in force. The matching forward migration and worker image are prerequisites for this expanded observation. A v1 response from migration015 does not prove coverage of older unsettled roots: the updated exporter rejects it as unavailable until the v2 contract is present. Missing migration or access is reported as unavailable; no fallback fabricates a zero count. Existing public/user RPC allowlists do not include this service-only observation. The new partial local-reservation index supports the retained-root predicate and does not change any reservation or settlement rule.

Source is prepared for the current continuation. Runtime acceptance, migration application, external activation and deployment remain pending. No tests, builds, formatting/type/lint checks, browser/database validation, migration replay or manual CI activity were performed.

## Graph recovery observability · 2026-12-15

Forward migration `20261215003100_graph_recovery_observability.sql` extends the existing 020 service-only observer using 027's authoritative root uncertainty predicate and retained attempt tombstones. Counts are derived in one statement snapshot. Older roots with unresolved historical proof, receipt uncertainty or retained provider holds remain in the complete candidate population. The v3 identity-free response adds complete reconciliation-required, older reconciliation-required and explicit history-unresolved counts; detailed node states and erased-attempt counts remain bounded samples. Erased historical execution is not treated as current execution or released evidence. The workflow exporter validates the v3 contract and the private operations dashboard shows a separate complete reconciliation alert. Older observer schemas fail closed rather than report missing coverage as zero. Source files: `apps/core-api/graph_observability.py`, `apps/core-api/ops_dashboard.py`. Applies to Phases 13/21, AAI-07/09 and S5/S8. No new execution ledger, scheduler, privilege, data disclosure, or authorization. Preserve 029 and 030 as independently recorded concurrent continuations; 031 follows 027 and does not replace those changes. Runtime acceptance and deployment pending; no verification commands, tests, builds, CI inspection or migration application performed.

### Current objective wait presentation (2026-12-15)

The shared graph read projection exposes bounded, overlapping `objective_waits` derived from authoritative current node states: dependencies, authorization, resources, and released-evidence waits. It does not replace `objective_state`, alter a grant, introduce a durable ledger, or infer eligibility. Settled and expired roots do not acquire new waiting states. Reconciliation still takes precedence for the root; separately waiting branches remain visible. The official Next.js dashboard, Python compatibility profile, Tauri, SwiftUI and Compose consume the same backend facts. Operator metrics expose per-reason **sampled** root counts, which can overlap and must not be summed as a complete candidate count. Source implementation only; no validation, migration application, or runtime acceptance. No migration required; concurrent 029/030 remain reserved.
