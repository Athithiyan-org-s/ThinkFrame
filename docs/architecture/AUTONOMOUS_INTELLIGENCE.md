# ThinkFrame AI — Core autonomous intelligence architecture

Status: Binding target with a partial local implementation in [draft PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90).
Date: 2026-12-13.
Decision: [ADR-009](adr/ADR-009-autonomous-adaptive-intelligence.md).
Implementation: [follow-up register](../AUTONOMOUS_INTELLIGENCE_FOLLOW_UPS.md).

## Implemented local execution

Saved local chat, local Agent Studio and the local studios use the shared Python graph driver. For ordinary prompts the engine dispatches one execution agent. An explicit team objective or a qualifying multipart objective may use one bounded local planning call. The proposal schema accepts zero to two specialist assignments. Each assignment has a supported text capability, scoped objective and explicit dependency. The graph schedules ready assignments together when resources permit and synthesizes the result from available evidence. One unused specialist slot can be reassigned when the initial output exceeds the evidence bounds. Local streaming continues to offer immediate single-model tokens.

Durable runs use the existing PostgreSQL job lease. The local worker persists the plan, revision, dispatch markers, results and incomplete assignments through a fenced RPC. A recovered worker keeps completed evidence and treats interrupted specialist work as unavailable. An interrupted synthesis fails explicitly. Redis remains a wakeup optimization. The caller can reconnect to the existing authenticated run projection for redacted task states, terminal specialist activity and any incomplete assignments.

Hosted Gemini execution retains separate consent, quota gates and independent verified-cost receipts. Adaptive hosted planning and execution, deeper delegation, arbitrary-duration tasks, per-agent tool/approval binding and complete staged acceptance remain open. The [integration record](../migration/INTEGRATION_IMPLEMENTATION.md) identifies which behavior is available in source.

## 1. Product vision and scope

ThinkFrame is an Autonomous Adaptive Multi-Agent Intelligence Platform.
The user supplies an objective, constraints and any necessary authorizations;
ThinkFrame decides how to achieve it. A simple objective needs one execution
agent. Complex work may need a team or multiple teams. The number and roles of
agents emerge from the task, capabilities, dependencies, risk, results and
remaining resources, not a predetermined agent-count mapping.

Autonomy means planning, selecting and coordinating agents, observing results,
revising plans, resolving recoverable problems and terminating appropriately.
Automation (timers, deterministic dispatch and policy checks) supports autonomy
but does not substitute for context-dependent decisions.

The intelligence engine is the default execution architecture for eligible
chat, agent and objective-driven productivity work. Explicit user-authored
workflows retain their declared semantics; the engine may delegate only
authorized objective-oriented steps. The same client experience works across
web, desktop, Apple and Android. Provider choice remains governed by ADR-008.

Non-goals: unrestricted agents, bypassing approvals, guaranteed success,
continuous unrequested background work, unlimited retries, new hosted
providers or unapproved paid inference. Training and local inference remain
separate Phase 17 workloads.

## 2. Logical architecture

```mermaid
flowchart TD
    U[User objective] --> I[Authenticated objective intake]
    I --> O[Python Autonomous Intelligence Engine]
    O --> R[Assess intent, requirements, risk and resources]
    R --> D{Delegation useful and permitted?}
    D -->|No| S[Single execution agent]
    D -->|Yes| P[Propose plan and select specialist roles]
    P --> V[Validate plan and reserve budget]
    V --> W[LangGraph and durable worker scheduler]
    W --> A[Authorized agent instances]
    S --> E[Governed model and tool execution]
    A --> E
    E --> Q[Observe outcomes and verify evidence]
    Q --> J{Objective satisfied or terminal limit?}
    J -->|Continue within budget| O
    J -->|Terminal| F[Persist and synthesize result]
    F --> U
    O --> L[(PostgreSQL run ledger)]
    W --> L
    W --> C[Redis dispatch hints]
    E --> G[Gemini BYOK gateway]
    E --> T[Rust isolated tools and approval policy]
    O --> M[Scoped pgvector knowledge]
```

The Go ingress and client BFF carry authenticated requests and events; neither
owns agent selection or policy. Python is the only core decision and execution
policy authority. LangGraph coordinates validated plans; it cannot grant
permissions. PostgreSQL is authoritative and Redis is only a dispatch/cache
optimization. Existing Supabase Auth, RLS, Storage and Realtime remain in place.

## 3. Building blocks

| Component | Responsibility | Required technology |
| --- | --- | --- |
| Objective intake | Authenticate, validate scope, persist objective and constraints | Python/FastAPI/Pydantic |
| Master orchestrator | Assess, plan, select, delegate, monitor, revise, finish | Python custom engine and agent SDK |
| Capability registry | Versioned role templates, tool scopes, model capabilities | Python/PostgreSQL |
| Plan validator | Schema, bounded graph, capabilities, budget, policy | Python/Pydantic |
| Multi-agent scheduler | Fan-out/fan-in, dependencies and bounded revisions | Python/LangGraph |
| Execution workers | Leases, fenced commits, cancellation, restart recovery | Python/Go, Redis, PostgreSQL |
| Model gateway | Caller-owned credential, eligibility, atomic quota reservation | Python/Gemini BYOK |
| Memory and evidence | Scoped retrieval, source references, durable artifacts | Supabase/pgvector/Storage |
| Tool boundary | Authorization, approvals, isolated execution | Python policy/Rust sandbox |
| Quality and synthesis | Acceptance criteria, evidence checks, unified response | Python, governed model gateway |
| Activity delivery | Redacted execution events, reconnect, cancel, approvals | HTTPS/SSE or Realtime |

Orchestrator, planner, verifier and synthesizer are responsibilities, not
mandatory additional inference agents for every request. A logical agent is
a versioned role with a task, private working context and restricted tool scope;
it is not a distinct trained model. Instances are created per run and released
when their work is complete.

## 4. Execution contract and lifecycle

Persist a caller-scoped root objective with workspace, actor, immutable
objective, constraint snapshot, allowed capabilities, deadline and resource
limits. Persist versioned plan proposals, validated task graphs, scoped agent
instances, dependency edges, attempts, reservations, approval records,
evidence/artifact references and terminal outcomes. Reuse existing durable
ledger contracts where possible; do not introduce a competing job authority.
Exact schemas and migrations require a separate reviewed implementation.

Conceptual objective lifecycle:
accepted -> planning -> queued -> running -> evaluating -> succeeded,
partially_completed, blocked, failed, cancelled or expired. A running objective
may enter waiting_for_approval or return to planning for a bounded revision.
These are proposed domain states; map them to existing contracts before
changing any public API or database status enum.

Planning decisions may use a governed model proposal or the single-agent
execution context. A deterministic validator rejects malformed graphs, cycles,
unknown roles, forbidden actions, excessive delegation, scope changes and
unaffordable plans. Each revision has a monotonic version; preserve completed
evidence and never silently replay completed external actions.

Agents receive only their assigned objective, dependency outputs and authorized
context. Treat other agents' output as untrusted evidence, not instructions
that override policy. Share references to durable artifacts rather than
unbounded transcripts. Coding agents use isolated workspaces and explicit
integration ownership to avoid concurrent conflicting writes.

## 5. Adaptation and scheduling

- Single: one execution agent handles a straightforward task end to end.
- Parallel: independent tasks can be leased concurrently within available quota.
- Sequential: dependency completion gates subsequent work.
- Hierarchical: a delegated lead may propose child work within inherited limits;
  children cannot expand scope or reset the parent's budget/deadline.
- Iterative: a verification finding may justify a bounded revision or targeted
  specialist. Do not blindly repeat an unsuccessful plan.

Do not spawn more agents solely because a task is labeled complex. Estimate
benefit, cost, latency, uncertainty and resource availability. If safe,
authorized work cannot proceed, return the best supported partial result and
the missing prerequisite. Do not report fake progress, fake tool actions or
unverified success.

The fast path must not introduce mandatory review/planner model calls for
every simple request. Local deterministic checks may still run. If a simple
request becomes complex, the engine may expand the team after policy and
budget checks. Additional agents are optional execution resources, not proof
of higher intelligence.

## 6. Authority, privacy and resource limits

Enforce limits at the trusted API, scheduler, model gateway, tool broker and
durable write boundary, never in prompts alone:

- Authenticated actor and workspace binding, RLS and per-dispatch reauthorization.
- Server-issued, least-privilege capabilities and approvals for sensitive actions.
- Per-root limits for agent count, concurrency, depth, total tasks, revisions,
  attempts, wall-clock time, input/output size, model requests and token/usage
  budgets. Descendants share the parent budget; atomic reservations prevent
  concurrent overspend. Numeric defaults require policy review and evaluation.
- Gemini-only user-owned keys, independently verified free eligibility, no paid
  fallback; deny execution or stop gracefully when quota is unavailable.
- No credentials, raw private prompts or unrestricted context in queue
  payloads, logs or third-party traces.
- Rust isolation, resource limits and explicit egress/filesystem/tool policy.
  Agent output cannot authorize shell, browser or external side effects.
- Cancellation and permission revocation propagate to all child tasks, with
  late results rejected by the current durable lease/fencing token.
- Idempotency keys, transactional outbox, bounded retries and reconciliation
  before retrying uncertain external effects. Resume from committed evidence.

## 7. User experience and observability

Provide one conversation or objective surface and one coherent final response,
with optional agent activity: actual assigned roles, accepted tasks, queued/
running/completed/blocked states, dependencies, evidence and artifact links,
budget/usage, approvals and cancellation. Progress is derived from durable
events; display indeterminate progress when no reliable denominator exists.
A reconnect fetches the canonical run state, then resumes event delivery.
Never expose private internal reasoning or credentials as agent activity.

Use correlation IDs for root runs, revisions, tasks, attempts and model/tool
actions. Track completion quality, latency, model calls, tokens, concurrency,
replans, failures, cancellations and policy denials using redacted metrics.
Compare adaptive execution with the single-agent baseline for task families.
Prefer the simpler approach when collaboration offers no measured benefit.

## 8. Deployment and staged rollout

Use existing Python core services and the shared gateway. The initial
integration must work with deterministic offline fixtures and disposable
database resources. Integrate eligible Gemini execution only under existing
authorization and free-tier gates; do not enable live inference by adding
this design. Later stages add tools, memory, LangGraph collaboration,
Redis/Go worker coordination, client activity and production hardening.

Maintain compatibility with the TypeScript BFF, existing API contracts,
and legacy behavior until parity, rollback and applicable release evidence
are established. Proposed feature flags must default to off until approved.
Reuse Codex Cloud for Linux development and GitHub Actions for platform
builds; GPU and native toolchains remain separate assigned-phase environments.

Follow the [implementation register](../AUTONOMOUS_INTELLIGENCE_FOLLOW_UPS.md)
for ordered work, dependencies and acceptance criteria. This document
specifies target behavior, not a deployed capability.
