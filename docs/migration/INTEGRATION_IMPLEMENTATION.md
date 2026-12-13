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

## Continuation from 714ee61

The branch continued from the existing draft head. Current phase scope and open source work are in the [roadmap](../ROADMAP.md). Source filenames for each implementation commit appear in the [commit file list](CONTINUATION_FILES.md).

| Commit | Implementation |
| --- | --- |
| 3322d5d | Shared intent and graph rules for Gemini objectives, explicit child prompt previews, edit-as-new, text attachments, filtering and observed queue latency |
| 172bda5 | Bounded local delegation and answer-agent Rust tool grants with invocation details |
| 5e99911 | Structured text ingestion and native task snapshots |
| 0789608 | Local project asset versions, JSON exchange, workflow and preset publication and private installation |
| 727792e | Atomic workspace job limits, performance summaries and policy change log |
| f488bd1 | Workflow result handoff, Rust PCM measurements, local media controls and desktop destinations |
| 428f8c4 | CUDA mutual exclusion, mounted Gemini secrets, operational profiles and systemd timer |
| e2f8e66 | GitHub profile-only OAuth, encrypted token references and manual synchronization |
| 179974e | Fenced specialist worker and parent recovery |
| b689f86 | Saved local retrieval references and worker authorization |
| 9047fc0 | Mobile Gemini planning, activity, review and per-dispatch approval |
| c87bce6 | Retained history organization, search and compatibility web objective controls |
| bc0b3a7 | Opt-in free reporting subscription and monthly verified receipt export |
| f35ce8b | Explicit one-way Gemini evidence handoff to local agents and native retrieval |
| ec63f1e | Private media reservation, authenticated uploads, frame saving, listing, download and removal |
| 6ad6419 | Dedicated GitHub profile synchronization consumer, opt-in schedule and signed public push wakeups |
| e1edaea | Shared bounded child delegation for local and hosted objectives |
| 83bd34c | Personal collection membership and restricted full-text, pgvector and local agent retrieval |

## Prepared database migrations

- PR #88 reconciles 14 timestamped foundation migrations against hosted history and imports two exact legacy Vault records. Compare the target project's migration ledger before any apply. A fresh Supabase environment needs the standard Vault extension available for replay of the legacy migrations.
- The inherited candidate migrations add provider policy and quota, the scoped registry, conversation and agent storage, knowledge and vectors, durable jobs, tools, workflows, local runs and Gemini receipt reconciliation.
- `20261213090000_restore_authenticated_private_schema_usage.sql` restores the existing authenticated usage grant that the historical Vault migration removed. Function execute privileges remain unchanged.
- `20261213091000_local_objective_checkpoints.sql` adds worker-only versioned checkpoints to local runs and a second permitted lease for newly submitted objectives.
- `20261213092000_media_sample_workflow.sql` allows a bounded media header sample in the existing workflow policy.
- `20261213093000_tool_workflow_conditions.sql` validates field-presence conditions over prior nodes on the existing PostgreSQL boundary.
- `20261213094000_local_objective_activity.sql` adds caller-scoped local task states to the existing run projection. Internal prompts and intermediate outputs stay inside the worker checkpoint until terminal release.

### Additional forward migrations

Keep the five earlier forward migrations and all historical records. The following files are prepared only. Apply in timestamp order in a separately authorized environment before enabling affected callers or workers.

| Migration | Dependency and effect |
| --- | --- |
| 20261213100000_gemini_objective_dependencies.sql | Builds on the 20261208073700 receipt and durable queue schema. Adds child submission and queue-to-held-answer milliseconds only for released responses. |
| 20261213101000_workspace_library.sql | Uses the workspace membership and durable actor helpers. Private revisions are scoped to author and workspace. Workspace listings require an active owner or admin publisher. Artifact publishing is unavailable. |
| 20261213102000_workspace_execution_limits.sql | Adds an admission trigger after durable job insert, daily accounting and a revisioned owner policy. The current day starts from retained jobs. Deleting jobs does not refund subsequent admissions. |
| 20261213103000_github_profile_connections.sql | Requires Vault and role creation authority. Adds a dedicated non-login role and a private connection broker. Never assign this role to the anonymous, authenticated or ordinary worker roles. |
| 20261213104000_local_specialist_leases.sql | Depends on local objective checkpoints. Worker-only tasks are deleted with their local run. The claim expires after at most 70 seconds or the root deadline. |
| 20261213105000_local_knowledge_references.sql | Depends on the activity projection, local context function and knowledge tables. Adds atomic submission with references and re-resolves evidence under the active lease. |
| 20261213110000_gemini_history_index.sql | Adds private run labels, pinning, archive and versioned changes over retained Gemini prompts. It requires the durable Gemini schema. |
| 20261213111000_workspace_statements.sql | Requires the quota and independent receipt tables. Adds an owner-controlled free reporting subscription and monthly aggregates. |
| 20261213112000_private_media_storage.sql | Requires Supabase Storage and durable membership helpers. Adds the private thinkframe-media bucket, reservations and per-author storage policies. |
| 20261213113000_github_profile_sync.sql | Requires 20261213103000. Adds per-connection opt-in scheduling, replay digests, limited SQL worker permissions and expiring leases. |
| 20261213114000_knowledge_collections.sql | Requires the existing private document and chunk tables, pgvector and authenticated usage on private. Personal filing uses the original document RLS for visibility. |

OpenAPI and generated database type snapshots still need to be regenerated as part of separately authorized acceptance. The TypeScript clients use their explicit response schemas for the new functionality.

## Environment definitions and acceptance

- **Codex Cloud and Linux** — Use the Python 3.13, Node 22 and pnpm setup script in a Linux x86-64 or ARM64 environment. The development container adds Go, Rust, Terraform, a C++ toolchain and protobuf tooling. Run Supabase, Redis and Docker profiles on an approved isolated host. Cloud system listener ports may overlap native development defaults. Select free ports using the local launcher arguments and preserve loopback and private service boundaries.
- **Native** — Build SwiftUI on macOS with Xcode and Android with the Android SDK and Gradle. Tauri has Linux, macOS and Windows source configurations. The synchronized roadmap filenames require a case-sensitive checkout, including for Windows and case-insensitive macOS volumes. Use a case-sensitive source location or export only the required native and brand asset paths for those builds. Existing build-only Actions workflows remain available for separate acceptance.
- **Local inference** — Supply an authorized model artifact and matching digest, isolated token file and the explicitly configured worker identities. The default has one inference slot. Set `THINKFRAME_LOCAL_INFERENCE_SLOTS=2` in the llama.cpp Compose profile only on an environment sized for two 4,096-token contexts. The Transformers and CUDA images use their separate approved workload profiles. Neither a GPU nor Xcode is assumed in Codex Cloud.
- **Hosted Auth and Gemini** — Requires an authorized HTTPS site, hosted Auth allowed redirects, SMTP and a transactional-email sender, controlled inboxes, an independently qualified free Gemini account/model, approved BYOK credentials and independent request cost receipts. The adaptive Gemini path additionally requires the objective dependency migration. Live activation is pending.
- **Production** — `compose.production.yaml` defines an isolated Linux host with an optional HAProxy TCP edge on port 8443. TLS terminates in the Python web listener and preserves its actual scheme check. Supply digest-pinned images, the exact HTTPS origin and certificate, a dedicated Supabase project, restricted certificate and session key files, and a mode-0700 session directory owned by UID 65532. The account runtime uses existing encrypted sessions and recovery procedures. An external firewall or load balancer, DNS, backup storage, off-host state and secrets, and hosted worker identities require separately authorized environment choices. The production profile leaves hosted inference and account mutations disabled until separately configured with owner approval. Use the private gRPC and device HTTPS profiles for their intended approved ingress, after acceptance.
- **Rollback** — Use the prior application images/configuration and drain or stop affected workers before returning to an earlier schema-compatible release. The local worker reads the checkpoint RPC on every objective, so deploy that migration before the corresponding worker. Retain historical and forward migrations. Dropping records or repairing hosted history requires a separate owner decision.


## Configuration for the continuation

- Local library and saved knowledge require loopback Supabase. Workflows require the existing workflow and Rust gates. The project field groups assets by name. Up to 100 revisions per item and 300 per author per workspace are retained. Publishing shares the complete saved inputs with active workspace members. Withdrawals leave previously installed copies intact. Agent presets store an objective and token cap only. They confer no context or tool rights.
- Use the optional compose.specialists.yaml with the local AI configuration and the local-specialists profile on the same isolated Linux host. Supply the local worker key via THINKFRAME_SPECIALIST_WORKER_KEY_PATH and enable THINKFRAME_DISTRIBUTED_SPECIALISTS on coordinator and consumers together. Keep the existing local inference and durable gates enabled. Scale consumers within the model listener capacity. PostgreSQL controls claims. Redis only wakes workers. Leave distributed mode disabled when no consumers are configured.
- The job dashboard uses PYTHON_USAGE_READS_ENABLED. Policy changes require an owner, THINKFRAME_WORKSPACE_LIMIT_WRITES set to true and the trusted database setting app.thinkframe_limit_writes set to on. Keep both disabled until separately authorized. The limit covers new durable jobs across actors. Retries under an existing job do not count again. Provider billing, eligibility, token limits and other admission controls stay independent.
- GitHub profile integration is optional. Configure a dedicated OAuth App with the exact HTTPS callback ending in /api/ai/github/callback, matching NEXT_PUBLIC_APP_URL. Set THINKFRAME_GITHUB_PROFILE_ENABLED on core and Next, THINKFRAME_GITHUB_CALLBACK and THINKFRAME_GITHUB_CLIENT_ID on core and mount THINKFRAME_GITHUB_CLIENT_SECRET_FILE and THINKFRAME_GITHUB_DSN_FILE there only. Use a dedicated TLS-verified thinkframe_github_login identity inheriting only thinkframe_github_broker. Disable SQL parameter and OAuth query logging across the database, proxies and application host. The gRPC bridge requires its write gate and THINKFRAME_GRPC_GITHUB_PROFILE_ENABLED. No private repository or write scopes are requested. Grants with broader scopes are rejected. Only the profile login, numeric identity and public repository count are synchronized on demand. Disconnecting removes the Vault secret. The account holder revokes the application separately on GitHub.
- For a single NVIDIA device shared by isolated workloads, use compose.gpu-lock.yaml with CUDA inference and compose.training-lock.yaml with training. Point THINKFRAME_GPU_LOCK_HOST_FILE at the same existing regular file on a local Linux filesystem. UID 65532 must be able to read it. All participants must opt in. This advisory lock supplements the existing memory limits. A dedicated device remains necessary for isolation against other processes.
- compose.gemini-secrets.yaml overlays compose.gemini.yaml and mounts separate restricted files for the writer DSN, runtime DSN and worker credential. compose.production-ops.yaml overlays compose.production.yaml for CPU limits, rotated local logs and authenticated loopback core metrics. Supply secret files outside the checkout, readable only by the intended service. These profiles do not activate inference.
- infra/systemd/thinkframe-backup.service and its timer are optional Linux definitions. Supply a dedicated thinkframe-backup user, the repository scripts under /opt/thinkframe, systemd credential files under /etc/thinkframe/backup and recipient.env with PGSERVICE and the AGE_RECIPIENT public key. Use certificate-verified read-only PostgreSQL access and a separate decryption host. The timer is uninstalled. Off-site replication, retention and restore authorization remain operator responsibilities. Use the existing disposable restore path only for an approved isolated target.

- Monthly statements are opt-in and group only independently matched zero-cost receipts by recorded UTC month for the last twelve calendar months. Enable PYTHON_USAGE_READS_ENABLED for reporting. Subscription edits require a workspace owner, THINKFRAME_STATEMENT_WRITES set to true and the trusted database setting app.thinkframe_statement_writes set to on. These records grant no model access, carry no payment method and do not calculate unverified costs.
- To enable private media, configure the existing workflow and Rust tool gates plus THINKFRAME_MEDIA_STORAGE_ENABLED on Next and core. Reserve a server-generated path before using the authenticated Supabase Storage client. The bucket accepts bounded PNG, JPEG, WebP, WAV, MP3, MP4 and WebM objects. Twenty slots of up to 32 MiB are available per user per workspace. Upload authorization lasts ten minutes. Empty slots are reclaimed on the next reservation after fifteen minutes. No public bucket, object overwrite or signature-bearing download URL is required. Operator cleanup of orphaned storage after workspace removal remains open.
- Hybrid synthesis requires the Gemini actor and workspace allowlist and a local durable deployment with caller access to the same released history. If the two data environments are separate this transfer is unavailable. No worker exports local prompts to a hosted provider.

- Apply both GitHub migrations before enabling the connector. compose.github-profile.yaml configures core and the optional github-sync profile. For automatic synchronization use a dedicated thinkframe_sync_login with membership only in thinkframe_profile_sync. Mount its TLS DSN at THINKFRAME_SYNC_DSN_FILE in the consumer. Enable THINKFRAME_GITHUB_SYNC_ENABLED on core, consumer and Next. Each connection holder must opt in separately. Job leases last 45 seconds. The next hourly read is reserved atomically at claim. Three recorded failures disable automatic refresh. Disconnecting or changing credentials invalidates the lease. The consumer has no OAuth client secret.
- The optional GitHub push hook uses /api/ai/github/push with JSON, a dedicated random signing secret of at least 32 characters mounted as THINKFRAME_GITHUB_HOOK_SECRET_FILE and HMAC-SHA256. Only recent push events by the owner of a public repository are accepted. The endpoint limits raw payloads to 128 KiB and keeps a replay digest for one day. A push can bring forward an opted-in read if the previous synchronization was more than 15 minutes ago. It cannot run tools, change a repository or create a new connection. Do not expose the internal core route publicly.
- Knowledge collections are personal labels on visible documents, with one label per document per actor. Removing the label leaves the document unchanged. Collection search filters before ranking. A saved local run captures selected source references and does not expand to later additions to a collection.
