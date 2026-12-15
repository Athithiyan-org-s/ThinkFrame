# Workspace-aware capability discovery

Prepared migration `20261215001800_capability_policy_visibility.sql` extends the existing `compute_availability` projection with additional entitlement restrictions. It depends on the existing graph/adaptation,013 entitlement and017 bounded video readiness contracts. It preserves every earlier migration identity and does not alter historical SQL.

## Physical availability and permission

The database still returns the actual registered listener, device, context profile, freshness, slots and cooperative availability. It adds a separate `policy_allowed` flag and bounded reason per listener. A workspace restriction cannot manufacture busy hardware, erase an allocation, claim actual utilization or change a registered model identity.

The existing role-denied execution kinds are combined with current subscription feature restrictions. The projection returns the effective lifecycle state, immutable policy revision and supported feature flags, explicitly marked as additional restrictions and `execution_granted: false`. It returns no billing terms, credentials, other members' individual usage or private context. Unmanaged workspaces retain their previous behavior. Expired, suspended or cancelled subscriptions are represented as restrictions without needing a write or automatic renewal during discovery.

Python validates caller/workspace binding, the policy schema, unique known execution kinds and bounded listener policy facts before presenting any route. Missing or malformed policy evidence is unavailable; it is not silently interpreted as unrestricted. The matching source migration is required before enabling the updated core image.

## Route and media presentation

Local route preview skips tokenizer work when the selected model/device or explicit graph planning is already policy restricted. It retains loaded context metadata without claiming a new exact prompt count. Hosted candidates use the same effective deny facts before readiness/measurement work; metadata catalog access remains separate from inference authorization.

The existing capability rows now distinguish disabled services, absent or busy registered processors and workspace policy blocks. Registered media routes and017 operation-readiness reports are filtered by their independently reported policy eligibility, including the selected CPU/GPU restriction. All retained clients consume these existing row/state contracts; they do not implement a second entitlement policy. Server-confirmed graph authorization, membership checks and atomic dispatch remain required even when discovery reports no additional restriction.

## Adaptive alternatives

The existing graph adaptation observation is filtered against the same current registered listener and entitlement facts. Restricted local/Gemini alternatives are removed, while released evidence, original node observations and root budgets remain intact. The canonical observation digest is recomputed, so a changed alternative capability set requires a fresh proposal review. This does not execute a model, grant a replacement permission or transfer context.

All existing admission, reservation, dispatch, revocation, cancellation, receipts and reconciliation continue to use their authoritative contracts. Discovery cannot revive a job, bypass a ceiling or reinterpret consent.

## Source status

Source files: the018 forward migration, `apps/core-api/capability_policy.py`, `neural_media.py`, `hybrid_routes.py` and core Docker module inclusion. Runtime acceptance, migration application, external activation and production deployment remain pending. No tests, builds, lint/format/type checks, browser/database validation, migration replay or manual CI operations were performed.
