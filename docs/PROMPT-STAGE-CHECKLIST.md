# Prompt Stage Checklist

This is the source-of-truth checklist for the sequential implementation prompts in docs/prompts/. Update this file whenever a stage changes status or a new stage prompt is issued. Do not mark a stage complete merely because code exists: use CI, tests, target-environment verification, and the phase acceptance criteria.

**Binding scope:** [TECH_STACK_FINAL.md](architecture/TECH_STACK_FINAL.md), [ADR-008](architecture/adr/ADR-008-mandatory-polyglot-stack.md), and [roadmap](ROADMAP.md) govern all phases. Gemini-only BYOK supersedes multi-provider and 200+ requirements for Phase 06. Historical evidence and statuses below are preserved.

**Integration draft:** [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) delivers consolidated implementation with the owner's implementation-only process. Track current source coverage and open requirements in the [roadmap](ROADMAP.md) and [integration record](migration/INTEGRATION_IMPLEMENTATION.md). Earlier evidence below applies to its original revision. Hosted Auth, production activation, payments and paid AI require separate authorization.

| Stage | Prompt / workstream                       | Status                                        | Exit condition / note                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ----- | ----------------------------------------- | --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 00    | Repository audit and product discovery    | [x] Complete                                  | Audit, requirements, backlog, and risk records committed                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 01    | Technology and architecture decisions     | [x] Complete                                  | Owner-approved ADRs recorded on 2026-11-28                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 02    | Project foundation                        | [x] Complete                                  | Foundation implemented; application CI passed                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 03    | Supabase database foundation and security | [x] Complete                                  | Hosted project ACTIVE_HEALTHY/Postgres 17.12; migrations 001–008 applied; six public tables have RLS enabled and forced; grants, policies, Storage and synthetic remote tenant checks verified; hosted types generated. See docs/PHASE03_HOSTED_IMPLEMENTATION.md.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 04 | Authentication and workspace management | Implemented | Identity, sessions, profiles, workspaces, roles, invitations and transactional email transport. Hosted Auth SMTP and controlled inbox acceptance are pending. |
| 05 | Application shell and design system | Implemented | Responsive ThinkFrame shell, activity, real workspace metrics, navigation, themes and account settings. Integrated acceptance is pending. |
| 06 | Provider gateway | In Progress | Strict-free Gemini BYOK, quotas and receipt reconciliation, health and Go/gRPC. Live execution needs operator evidence and approval. |
| 07 | Model registry and Model Hub | Implemented | Python-backed model detail, capabilities, account-scoped favorites and recents. |
| 08 | AI chat | In Progress | Durable chat and local adaptive objectives. Hosted adaptive chat, attachment and conversation parity remain open. |
| 09 | Model comparison and AI routing | In Progress | Bounded comparison, routing and usage. Additional live model and latency evidence remains open. |
| 10 | Agent runtime | In Progress | Bounded local objective engine and Agent Studio. Hosted adaptive execution remains open. |
| 11 | Tool registry and approvals | In Progress | Rust pure tools and exact-content approvals. Broader agent tool and external action policy remains open. |
| 12 | Knowledge base and memory | In Progress | Scoped semantic retrieval, ingestion and memory. Broader parsers and client parity remain open. |
| 13 | Multi-agent teams | In Progress | Dynamic local specialist waves, synthesis and recovery. Hierarchical and distributed collaboration remain open. |
| 14 | Workflow automation | In Progress | Durable workflows, conditional steps, schedules and triggers. Adaptive nodes and richer editing remain open. |
| 15 | Productivity studios | In Progress | Local specialist-backed studios and export. Project management and artifact library remain open. |
| 16 | Creative media | In Progress | Durable local media header sampling. Full media processing and generation remain open. |
| 17 | Local and hybrid AI | In Progress | Isolated CPU/CUDA, llama.cpp, PyTorch and Transformers, training and promotion. Governed hybrid routing remains open. |
| 18 | Integrations and marketplace | In Progress | Connection status, Gemini lifecycle and built-in templates. OAuth and marketplace lifecycle remain open. |
| 19 | Organization, analytics, and billing | In Progress | Roles, audit, usage and CSV. Subscriptions, billing records and enterprise quotas remain open. |
| 20 | Desktop and mobile clients | In Progress | Tauri, SwiftUI and Compose functionality. Platform builds, signing and client feature parity remain open. |
| 21 | Production readiness | In Progress | Cloud development, Docker, Terraform and HTTPS production definitions. Environment and release acceptance remain open. |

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
