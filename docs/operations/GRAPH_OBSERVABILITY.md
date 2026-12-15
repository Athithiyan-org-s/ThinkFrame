# Private graph observations

The existing workflow worker can publish bounded graph observations through its existing authenticated loopback metrics listener. The existing private operations dashboard consumes those metrics and retains its bounded in-memory alerts and notification cooldown. This source does not enable telemetry, expose another endpoint to users, create a scheduler, send external notifications or provision infrastructure.

## Source contract

Prepared migration `20261215001500_private_graph_observability.sql` adds the service-only `worker_graph_observation` RPC. It reads the same current graph projection used by the applications, with current actor/workspace membership checks. It restores the caller's request identity after every observation pass, including exceptional exits. The operation cannot bind a plan, create a grant, admit a node or trigger a tool. The shared graph projection retains its existing idempotent media reconciliation from authenticated receipts; telemetry introduces no independent settlement decision or inference of process release.

The RPC returns only enum/boolean facts and aggregate quantities. It removes root/job/node identities, graph definitions, private prompts, source excerpts, artifact paths, model identities and credentials before the response leaves PostgreSQL. Python reuses the authoritative graph presentation rules to classify execution states; malformed or stale observations become unavailable telemetry.

`graph_observability.py`, `workflow_worker.py`, `durable_worker.py` and `worker_observability.py` connect the read to the existing worker. Sampling has its own three-second deadline and fifteen-second interval. Graph telemetry failure cannot block dispatch or erase the separate queue/readiness sample. Samples expire after forty-five seconds. Only the workflow exporter publishes `thinkframe_worker_graph_*` gauges, with fixed field names and no tenant labels.

## Coverage and meaning

The pass samples at most sixteen most recently created retained graph roots from a fixed twenty-four-hour window. It reports the total roots in that window, sampled roots, unavailable roots and truncation. Per-node and per-root figures refer to that sample. They are not complete fleet totals when the sample is truncated or a projection is unavailable. The operations dashboard marks that coverage as incomplete and does not clear prior alerts from missing evidence.

The dashboard shows:

- Node execution, dependency waits, resource waits, additional approval and independent receipt waits.
- Partial root outcomes, expiration, pending revision proposals and revoked grants.
- Retained unsettled local, Gemini and media reservations.
- Explicit uncertainty in historical media accounting.

Approval requests, revoked grants and pending proposals are ordinary governance states, not automatic failures. Uncertain effects and resource waits use the existing operator-alert path. Metrics never authorize a request or establish that a reservation can be refunded. Compute occupancy remains separate from measured hardware utilization; the optional hardware exporter is unchanged.

## Operational boundary

The existing metrics and operations token files, loopback binding, private access policy, bounds and cooldown remain in force. The matching source migration and worker image are prerequisites for this additional observation. Missing migration or access is reported as unavailable; no fallback fabricates a zero count. Existing public/user RPC allowlists do not include this service-only observation.

Source is prepared for the current continuation. Runtime acceptance, migration application, external activation and deployment remain pending. No tests, builds, formatting/type/lint checks, browser/database validation, migration replay or manual CI activity were performed.
