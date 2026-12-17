# Batch 02 — Autonomous objective intake and dynamic planning

PR #90 targets `Develop` from `feat/thinkframe-autonomous-integration`. The independently fetched starting commit is `8b3747e6b3dc96090e228dd987c39d949fe84830` (Unit 120). Preserve Batch 01 and its 239 tracked migrations through `20261216005400_neural_inflight_authority.sql`.

AAI-02 and AAI-03 govern intake and task selection. A direct objective must keep its low-overhead path and original instructions. A compound objective must cover every required deliverable in a validated, bounded graph. Review grants no capability authority. Objective and proposal history must survive retry and cancellation in caller scope. Exact resource and authorization checks remain enforced by the runtime and PostgreSQL admission boundaries.

## Source checklist

1. [~] **Existing source reconciliation** — Unit 121 inspected local/Gemini planning, LangGraph, graph review, and planning-related policies. Trace all remaining intake surfaces as they are integrated.
2. [~] **Unified objective intake** — Unit 122 adds a common private intake command preserving original instructions, explicit deliverables, source IDs and digests, privacy, model constraints, resource ceilings and deadlines. Existing dispatch callers still need integration.
3. [x] **Durable root identity** — Units 122 and 126 persist a unique caller- and workspace-bound intake ID. The exact direct admission carries that same identity into the existing durable job and route root, holds the intake lock and binds one accepted proposal. Existing reviewed graphs and hosted jobs retain their own scoped durable roots.
4. [~] **Objective lifecycle** — Existing job and graph reads, stops and history cover dispatched work. Unit 122 implements scoped create, read, cancel and resume before dispatch; link that lifecycle to reviewed graph admission.
5. [~] **Structured intent assessment** — Unit 121 adds read-only assessment of explicit objective clauses, intent, evidence, and dependencies. Semantic assessment and durable typed requirements remain.
6. [~] **Multi-intent interpretation** — Unit 121 detects separate requested capabilities and evidence dependencies; support assessed intent across surfaces.
7. [~] **Dynamic complexity assessment** — Unit 121 considers capability diversity, dependencies and constrained evidence. Incorporate measured feasibility and planner observation.
8. [~] **Intelligent clarification** — Unit 122 persists explicit missing inputs and revision-bound caller responses; automated detection and client integration remain.
9. [~] **Dynamic capability discovery** — Existing route candidates, deployments, tool registry, policies and readiness evidence need a unified planning projection.
10. [~] **Capability eligibility and policy** — Existing execution policy and graph grant boundaries apply. Include explicit feasibility and unknown states in planning.
11. [~] **Single-agent fast path** — Unit 121 retains direct local execution for ordinary requests and same-scope deliverables; extend intake and history across engines.
12. [~] **Dynamic specialist selection** — Existing bounded LangGraph tasks, dependencies, parallelism, delegation and reviewed branching apply. Strengthen objective-to-team coverage.
13. [~] **Structured task decomposition** — Existing graph schema has topological dependencies, actions and output bounds. Add immutable requirement mappings and completion criteria.
14. [~] **Dependency and deliverable coverage** — Existing DAG and final-sink checks enforce graph integrity. Preserve all mandatory outputs across revisions.
15. [~] **Resource-aware planning** — Existing local tokenizer, route readiness, graph budgets and neural holds are authoritative. Integrate estimates, unknowns and current budget blockers.
16. [~] **Context-aware planning** — Existing local admission measures exact tokenizer input and packs bounded evidence. Extend explicit context feasibility in proposals.
17. [~] **Governed model route proposals** — Existing local and Gemini route reviews use exact context, strict-free evidence and explicit transfer consent. Integrate these into plan review.
18. [~] **Knowledge, memory and media planning** — Existing exact scoped source references and reviewed nodes are available. Integrate source requirements into intake.
19. [~] **Strict plan validation** — Existing DAG and operation validators enforce structural and action limits. Enforce deliverable coverage and proposal-policy restrictions.
20. [~] **Plan review and revision** — Existing graph proposals are reviewed and revision-bound. Unit 123 connects durable intake to revision-bound advisory proposals and owner acceptance or rejection. Reviewed execution binding remains separate.
21. [~] **Durable planning persistence** — Existing worker checkpoints and graph revision histories retain execution plans. Unit 122 persists intake and clarification without queuing work. Unit 123 stores advisory assessment, route observations, dependency mapping and review decisions independently from dispatch. Automatic planner recovery remains.
22. [~] **Recovery and idempotency** — Existing durable dispatch forbids uncertain replay. Extend loss recovery to intake and clarification.
23. [~] **Next.js integration** — Unit 124 adds saved objective intake, clarification, plan review, blockers, measured direct token estimates, history and cancellation to the existing Next.js routes panel. Desktop and native workflows remain separate.
24. [~] **Python compatibility integration** — Unit 124 adds equivalent caller- and CSRF-scoped forms to the explicit compatibility profile. Additional intake surfaces and exact execution handoff remain.
25. [~] **Tauri integration** — Unit 125 adds scoped intake, clarification, review history, blockers, and cancellation through the Rust-scoped desktop session. Exact reviewed dispatch and remaining intake surfaces still need integration.
26. [~] **SwiftUI integration** — Unit 125 adds scoped intake, clarification, review history, blockers, and cancellation through the Apple secure session. Exact reviewed dispatch and remaining intake surfaces still need integration.
27. [~] **Jetpack Compose integration** — Unit 125 adds scoped intake, clarification, review history, blockers, and cancellation through the Android secure session. Exact reviewed dispatch and remaining intake surfaces still need integration.
28. [~] **Private operational observability** — Existing graph observer and diagnostics; add identity-free intake and planning pressure.
29. [~] **Migration and documentation synchronization** — Unit 121 preserved the baseline inventory and created this checklist. Maintain companion continuation records with each source increment.
30. [~] **Confirmed GitHub delivery** — Units 121 and 122 confirmed at `3a5b7764ec68d1841614d03397d579a1dd38f54a` and `5fa44e61e2b49dc37a0462f001886f519ba09de8`. Units 123 and 124 confirmed at `716f250f7ac61bdae488451fdb6db76657812dbc` and `efad5d552064180ce7d880de2f084e8710634b4d`. Unit 125 confirmed at `e42be88224d0fb1849e5f777f51e2888b22454ea`. Record subsequent increments after remote confirmation.

Source status after Unit 126: 1 complete, 29 partial, 0 pending, 0 blocked. Source completion 3.3%. Status markers cover the full requirement, including existing evidence.

## Increments and resume checkpoint

- Unit 121 — `apps/core-api/objective_assessment.py`, `apps/core-api/local_agent.py`, and `apps/core-api/Dockerfile` introduce structural local intake triage before specialist work. Existing durable or hosted manifests retain their replay logic. No forward migration.
- Unit 122 — `apps/core-api/objective_intake.py`, `main.py`, `offline_api.py`, `Dockerfile` and `supabase/migrations/20261216005500_objective_intake.sql` add authenticated private intake, revision-bound clarification and retention via the existing local cleanup RPC. The tracked inventory increases to 240 SQL files.
- Unit 123 — `apps/core-api/objective_planning.py`, `objective_intake.py`, `offline_api.py`, `Dockerfile` and `supabase/migrations/20261216005600_objective_plan_review.sql` add immutable advisory plan revisions, explicit coverage, exact direct local token measurement, eligibility blockers and human review. Review does not start work. Inventory: 241 SQL files.
- Unit 124 — `apps/web/src/app/api/ai/objectives/route.ts`, `apps/web/src/components/app-shell/objective-intake-panel.tsx`, `apps/web/src/components/app-shell/route-chooser.tsx` and `apps/core-api/web_ai.py` integrate advisory planning and independent review into the two web profiles. No migration.
- Unit 125 — `native/desktop/src/workspace.ts`, `native/desktop/src-tauri/src/session.rs`, `native/apple/Sources/NativeAPI.swift`, `ObjectiveRouting.swift`, `ObjectiveIntake.swift`, `native/android/app/src/main/java/com/thinkframe/mobile/NativeApi.kt`, `ObjectiveRouting.kt`, `ObjectiveIntake.kt` and `apps/web/src/components/app-shell/objective-intake-panel.tsx` add native planning controls and clear stale decision controls after uncertain responses. No migration.
- Unit 126 — `apps/core-api/objective_intake.py`, `objective_planning.py`, `offline_api.py`, `apps/web/src/app/api/ai/objectives/route.ts`, `apps/web/src/components/app-shell/objective-intake-panel.tsx` and `supabase/migrations/20261216005700_objective_direct_admission.sql` link an accepted direct proposal to a separately confirmed local execution with one immutable attempt. The shared route retains conservative resource accounting. Cancelling a retained admitted intake requests existing route cancellation. Pre-126 proposals need a fresh revision to bind the exact deployment and prompt digest. Inventory: 242 SQL files.
- Next — Fetch PR #90, then implement durable planning recovery, private telemetry and reviewed adaptive graph admission. Source implementation, runtime acceptance, activation and production deployment remain independently tracked.
