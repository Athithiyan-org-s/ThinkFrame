# ThinkFrame integration source and release dependencies

The integration is tracked in [draft PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) against `Develop`. GitHub redirects the former `ThinkFrame` repository URL to `ThinkFrame-Agent`. This record describes source delivery. Runtime acceptance is pending for this branch. Existing automatic checks and hosted branch protections were retained. The integration did not invoke development validation commands, publish a release, apply migrations, change hosted data, or provision resources.

## Candidate reconciliation

| PR | Inspected head | Integration decision |
| --- | --- | --- |
| [#49](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/49) | `41ba34ad168af25ce5cd72266b3824c2eca6bd34` | Python-first baseline inherited through #86 and #87. |
| [#72](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/72) | `79226de1486ee9255c4a6bc2a86103b928de3664` | Reused the forward Gemini BYOK, health and quota implementation in #86 and the separate reconciler and worker in #87. |
| [#74](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/74) | `a50a223c577ee70ad275248ce03b43c1e8b26b24` | Reused the bounded plan validator, caller-bound Agent Studio and existing synthetic runtime. The adaptive local implementation extends the shared graph driver. |
| [#84](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/84) | `2ba2e91558037a508986ef1210156f578f73fe06` | Preserved the technology checklist and earlier evidence through the consolidated candidate. |
| [#85](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/85) | `fe66f0637bb98f9ac05593aee53f3d6e3f17d153` | Applied the implementation and acceptance distinction in the integrated record. |
| [#86](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/86) | `587c819c88a6cd361963d72b01d7f191f703aa8c` | Consolidated candidate is an ancestor of #87. |
| [#87](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/87) | `1aab5f4b5a6a9128feb22d9ec6ad9eab5db7828c` | Integrated against current `Develop` at `c9e52b9930c0bc3774c60c2ad276b03159643e9c` in `9296ce4`. Resolved the roadmap conflict and carried the `Develop` Application, Database and Python Core CI workflow definitions verbatim. Existing tests from #87 are present in the integration. |
| [#88](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/88) | `a969867968a4afb000c14ddada90b6f63d32b60a` | Merged exact historical SQL and added a forward schema-usage repair in `2817545`. Legacy Vault accessor execute grants remain service-only. |
| [#89](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/89) | `7d86177321d07cac201647f4806aae845320dc8b` | Merged ADR-009 and the architectural requirements in `e2f3c3a`. |

All nine source PRs were open drafts during reconciliation. Their historical acceptance records apply to their recorded revisions. This draft uses source descendants and keeps the earlier branches available for rollback.

## Implementation commits and files

| Source | Main implementation files | Functionality |
| --- | --- | --- |
| `ae30f04`, `69e3a40` | `apps/core-api/local_agent.py`, `agent_engine.py`, `agent_graph.py`, `local_api.py`, `local_run_worker.py`, `local_run_contracts.py`, `compose.local-ai.yaml` | Adaptive local objective dispatch, schema-validated capability selection, sequential and parallel graph waves, bounded reassignment, synthesis, fenced checkpoints and terminal delivery. |
| `81c7dd4`, `5393e5a` | `apps/core-api/local_tasks.py`, `web_ai.py`, `apps/web/src/components/app-shell/productivity-workspace.tsx`, `local-workspace.tsx`, `native/apple/Sources/`, `native/android/app/src/main/` | Creative Studio, productivity text export, authenticated local run export, completed activity and partial-result feedback in web and mobile clients. |
| `109b4ab`, `6654243` | `services/tool-sandbox/src/media.rs`, `apps/core-api/tool_registry.py`, `workflow_runtime.py`, `apps/web/src/components/app-shell/workflow-workspace.tsx` | Local media header sampling through existing fenced workflow jobs and a prior-result field condition. |
| `7c359aa`, `2060248` | `apps/core-api/workflow_api.py`, `apps/web/src/lib/workflows.ts`, `apps/web/src/components/app-shell/workspace-usage.tsx` | First-party workflow templates, the local specialist capability catalog and CSV download of an authorized usage page. |
| `c20b830`, `68359fa` | `compose.production.yaml`, `infra/edge/haproxy.cfg`, `infra/terraform/local/staging.tfvars.example`, `.devcontainer/`, `scripts/bootstrap-codex-cloud.sh`, `apps/core-api/web_auth.py` | Linux development, separately scoped staging, TCP pass-through to direct TLS web sessions, mounted session keys and restart configuration. |

The complete file list and commit history are in [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90/files).

## Prepared database migrations

- PR #88 reconciles 14 timestamped foundation migrations against hosted history and imports two exact legacy Vault records. Compare the target project's migration ledger before any apply. A fresh Supabase environment needs the standard Vault extension available for replay of the legacy migrations.
- The inherited candidate migrations add provider policy and quota, the scoped registry, conversation and agent storage, knowledge and vectors, durable jobs, tools, workflows, local runs and Gemini receipt reconciliation.
- `20261213090000_restore_authenticated_private_schema_usage.sql` restores the existing authenticated usage grant that the historical Vault migration removed. Function execute privileges remain unchanged.
- `20261213091000_local_objective_checkpoints.sql` adds worker-only versioned checkpoints to local runs and a second permitted lease for newly submitted objectives.
- `20261213092000_media_sample_workflow.sql` allows a bounded media header sample in the existing workflow policy.
- `20261213093000_tool_workflow_conditions.sql` validates field-presence conditions over prior nodes on the existing PostgreSQL boundary.
- `20261213094000_local_objective_activity.sql` adds caller-scoped local task states to the existing run projection. Internal prompts and intermediate outputs stay inside the worker checkpoint until terminal release.

OpenAPI and generated database type snapshots still need to be regenerated as part of separately authorized acceptance. The TypeScript clients use their explicit response schemas for the new functionality.

## Environment definitions and acceptance

- **Codex Cloud and Linux** — Use the Python 3.13, Node 22 and pnpm setup script in a Linux x86-64 or ARM64 environment. The development container adds Go, Rust, Terraform, a C++ toolchain and protobuf tooling. Run Supabase, Redis and Docker profiles on an approved isolated host. Cloud system listener ports may overlap native development defaults. Select free ports using the local launcher arguments and preserve loopback and private service boundaries.
- **Native** — Build SwiftUI on macOS with Xcode and Android with the Android SDK and Gradle. Tauri has Linux, macOS and Windows source configurations. The synchronized roadmap filenames require a case-sensitive checkout, including for Windows and case-insensitive macOS volumes. Use a case-sensitive source location or export only the required native and brand asset paths for those builds. Existing build-only Actions workflows remain available for separate acceptance.
- **Local inference** — Supply an authorized model artifact and matching digest, isolated token file and the explicitly configured worker identities. The default has one inference slot. Set `THINKFRAME_LOCAL_INFERENCE_SLOTS=2` in the llama.cpp Compose profile only on an environment sized for two 4,096-token contexts. The Transformers and CUDA images use their separate approved workload profiles. Neither a GPU nor Xcode is assumed in Codex Cloud.
- **Hosted Auth and Gemini** — Requires an authorized HTTPS site, hosted Auth allowed redirects, SMTP and a transactional-email sender, controlled inboxes, an independently qualified free Gemini account/model, approved BYOK credentials and independent request cost receipts. Hosted adaptive execution is an open implementation item even after those dependencies are available.
- **Production** — `compose.production.yaml` defines an isolated Linux host with an optional HAProxy TCP edge on port 8443. TLS terminates in the Python web listener and preserves its actual scheme check. Supply digest-pinned images, the exact HTTPS origin and certificate, a dedicated Supabase project, restricted certificate and session key files, and a mode-0700 session directory owned by UID 65532. The account runtime uses existing encrypted sessions and recovery procedures. An external firewall or load balancer, DNS, backup storage, off-host state and secrets, and hosted worker identities require separately authorized environment choices. The production profile leaves hosted inference and account mutations disabled until separately configured with owner approval. Use the private gRPC and device HTTPS profiles for their intended approved ingress, after acceptance.
- **Rollback** — Use the prior application images/configuration and drain or stop affected workers before returning to an earlier schema-compatible release. The local worker reads the checkpoint RPC on every objective, so deploy that migration before the corresponding worker. Retain historical and forward migrations. Dropping records or repairing hosted history requires a separate owner decision.
