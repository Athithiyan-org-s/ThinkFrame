# ThinkFrame integration source and release dependencies

The integration is tracked in [draft PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) against `Develop`. GitHub redirects the former `ThinkFrame` repository URL to `ThinkFrame-Agent`. This record describes source delivery. Runtime acceptance is pending for this branch. Existing automatic checks and hosted branch protections were retained. The integration did not invoke development validation commands, publish a release, apply migrations, change hosted data, or provision resources.

## Candidate reconciliation

| PR                                                                  | Inspected head                             | Integration decision                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [#49](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/49) | `41ba34ad168af25ce5cd72266b3824c2eca6bd34` | Python-first baseline inherited through #86 and #87.                                                                                                                                                                                                                                     |
| [#72](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/72) | `79226de1486ee9255c4a6bc2a86103b928de3664` | Reused the forward Gemini BYOK, health and quota implementation in #86 and the separate reconciler and worker in #87.                                                                                                                                                                    |
| [#74](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/74) | `a50a223c577ee70ad275248ce03b43c1e8b26b24` | Reused the bounded plan validator, caller-bound Agent Studio and existing synthetic runtime. The adaptive local implementation extends the shared graph driver.                                                                                                                          |
| [#84](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/84) | `2ba2e91558037a508986ef1210156f578f73fe06` | Preserved the technology checklist and earlier evidence through the consolidated candidate.                                                                                                                                                                                              |
| [#85](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/85) | `fe66f0637bb98f9ac05593aee53f3d6e3f17d153` | Applied the implementation and acceptance distinction in the integrated record.                                                                                                                                                                                                          |
| [#86](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/86) | `587c819c88a6cd361963d72b01d7f191f703aa8c` | Consolidated candidate is an ancestor of #87.                                                                                                                                                                                                                                            |
| [#87](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/87) | `1aab5f4b5a6a9128feb22d9ec6ad9eab5db7828c` | Integrated against current `Develop` at `c9e52b9930c0bc3774c60c2ad276b03159643e9c` in `9296ce4`. Resolved the roadmap conflict and carried the `Develop` Application, Database and Python Core CI workflow definitions verbatim. Existing tests from #87 are present in the integration. |
| [#88](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/88) | `a969867968a4afb000c14ddada90b6f63d32b60a` | Merged exact historical SQL and added a forward schema-usage repair in `2817545`. Legacy Vault accessor execute grants remain service-only.                                                                                                                                              |
| [#89](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/89) | `7d86177321d07cac201647f4806aae845320dc8b` | Merged ADR-009 and the architectural requirements in `e2f3c3a`.                                                                                                                                                                                                                          |

All nine source PRs were open drafts during reconciliation. Their historical acceptance records apply to their recorded revisions. This draft uses source descendants and keeps the earlier branches available for rollback.

## Implementation commits and files

| Source               | Main implementation files                                                                                                                                                                   | Functionality                                                                                                                                                                             |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ae30f04`, `69e3a40` | `apps/core-api/local_agent.py`, `agent_engine.py`, `agent_graph.py`, `local_api.py`, `local_run_worker.py`, `local_run_contracts.py`, `compose.local-ai.yaml`                               | Adaptive local objective dispatch, schema-validated capability selection, sequential and parallel graph waves, bounded reassignment, synthesis, fenced checkpoints and terminal delivery. |
| `81c7dd4`, `5393e5a` | `apps/core-api/local_tasks.py`, `web_ai.py`, `apps/web/src/components/app-shell/productivity-workspace.tsx`, `local-workspace.tsx`, `native/apple/Sources/`, `native/android/app/src/main/` | Creative Studio, productivity text export, authenticated local run export, completed activity and partial-result feedback in web and mobile clients.                                      |
| `109b4ab`, `6654243` | `services/tool-sandbox/src/media.rs`, `apps/core-api/tool_registry.py`, `workflow_runtime.py`, `apps/web/src/components/app-shell/workflow-workspace.tsx`                                   | Local media header sampling through existing fenced workflow jobs and a prior-result field condition.                                                                                     |
| `7c359aa`, `2060248` | `apps/core-api/workflow_api.py`, `apps/web/src/lib/workflows.ts`, `apps/web/src/components/app-shell/workspace-usage.tsx`                                                                   | First-party workflow templates, the local specialist capability catalog and CSV download of an authorized usage page.                                                                     |
| `c20b830`, `68359fa` | `compose.production.yaml`, `infra/edge/haproxy.cfg`, `infra/terraform/local/staging.tfvars.example`, `.devcontainer/`, `scripts/bootstrap-codex-cloud.sh`, `apps/core-api/web_auth.py`      | Linux development, separately scoped staging, TCP pass-through to direct TLS web sessions, mounted session keys and restart configuration.                                                |

The complete file list and commit history are in [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90/files).

## Continuation from 714ee61

The branch continued from the existing draft head. Current phase scope and open source work are in the [roadmap](../ROADMAP.md). Source filenames for each implementation commit appear in the [commit file list](CONTINUATION_FILES.md).

| Commit  | Implementation                                                                                                                                           |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 3322d5d | Shared intent and graph rules for Gemini objectives, explicit child prompt previews, edit-as-new, text attachments, filtering and observed queue latency |
| 172bda5 | Bounded local delegation and answer-agent Rust tool grants with invocation details                                                                       |
| 5e99911 | Structured text ingestion and native task snapshots                                                                                                      |
| 0789608 | Local project asset versions, JSON exchange, workflow and preset publication and private installation                                                    |
| 727792e | Atomic workspace job limits, performance summaries and policy change log                                                                                 |
| f488bd1 | Workflow result handoff, Rust PCM measurements, local media controls and desktop destinations                                                            |
| 428f8c4 | CUDA mutual exclusion, mounted Gemini secrets, operational profiles and systemd timer                                                                    |
| e2f8e66 | GitHub profile-only OAuth, encrypted token references and manual synchronization                                                                         |
| 179974e | Fenced specialist worker and parent recovery                                                                                                             |
| b689f86 | Saved local retrieval references and worker authorization                                                                                                |
| 9047fc0 | Mobile Gemini planning, activity, review and per-dispatch approval                                                                                       |
| c87bce6 | Retained history organization, search and compatibility web objective controls                                                                           |
| bc0b3a7 | Opt-in free reporting subscription and monthly verified receipt export                                                                                   |
| f35ce8b | Explicit one-way Gemini evidence handoff to local agents and native retrieval                                                                            |
| ec63f1e | Private media reservation, authenticated uploads, frame saving, listing, download and removal                                                            |
| 6ad6419 | Dedicated GitHub profile synchronization consumer, opt-in schedule and signed public push wakeups                                                        |
| e1edaea | Shared bounded child delegation for local and hosted objectives                                                                                          |
| 83bd34c | Personal collection membership and restricted full-text, pgvector and local agent retrieval                                                              |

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

| Migration                                        | Dependency and effect                                                                                                                                                                                             |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 20261213100000_gemini_objective_dependencies.sql | Builds on the 20261208073700 receipt and durable queue schema. Adds child submission and queue-to-held-answer milliseconds only for released responses.                                                           |
| 20261213101000_workspace_library.sql             | Uses the workspace membership and durable actor helpers. Private revisions are scoped to author and workspace. Workspace listings require an active owner or admin publisher. Artifact publishing is unavailable. |
| 20261213102000_workspace_execution_limits.sql    | Adds an admission trigger after durable job insert, daily accounting and a revisioned owner policy. The current day starts from retained jobs. Deleting jobs does not refund subsequent admissions.               |
| 20261213103000_github_profile_connections.sql    | Requires Vault and role creation authority. Adds a dedicated non-login role and a private connection broker. Never assign this role to the anonymous, authenticated or ordinary worker roles.                     |
| 20261213104000_local_specialist_leases.sql       | Depends on local objective checkpoints. Worker-only tasks are deleted with their local run. The claim expires after at most 70 seconds or the root deadline.                                                      |
| 20261213105000_local_knowledge_references.sql    | Depends on the activity projection, local context function and knowledge tables. Adds atomic submission with references and re-resolves evidence under the active lease.                                          |
| 20261213110000_gemini_history_index.sql          | Adds private run labels, pinning, archive and versioned changes over retained Gemini prompts. It requires the durable Gemini schema.                                                                              |
| 20261213111000_workspace_statements.sql          | Requires the quota and independent receipt tables. Adds an owner-controlled free reporting subscription and monthly aggregates.                                                                                   |
| 20261213112000_private_media_storage.sql         | Requires Supabase Storage and durable membership helpers. Adds the private thinkframe-media bucket, reservations and per-author storage policies.                                                                 |
| 20261213113000_github_profile_sync.sql           | Requires 20261213103000. Adds per-connection opt-in scheduling, replay digests, limited SQL worker permissions and expiring leases.                                                                               |
| 20261213114000_knowledge_collections.sql         | Requires the existing private document and chunk tables, pgvector and authenticated usage on private. Personal filing uses the original document RLS for visibility.                                              |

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

## Continuation from 967fa29

Use the existing PR and extend each implementation through its authorized callers. Source acceptance requires the new command, persistence boundary where needed, worker and applicable client. Operational acceptance is separate. [Files by commit](CONTINUATION_FILES.md#implementation-after-967fa29) records actual paths.

| Commit           | Source implementation                                                                                                                                                      |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 47ac639          | Grouped Gemini turn pages, exact-source edits and regeneration, continuation and mobile controls. Existing requests without links stay separate.                           |
| f80e3ac          | Scheduled terminal adaptive objective, worker polling, reauthorization, event receipt and workflow controls.                                                               |
| b7aa3c4          | Stoppable hosted roots, retained dispatch slots and bounded reassignment on released incomplete evidence.                                                                  |
| 2cd99e1, e07d4d8 | DOCX and ODT main body text intake for Knowledge and Chat. The 32 KiB limits apply to input and extracted text.                                                            |
| 40016b7          | Agent-specific tool consumption and private journal of up to 500 requests. Unconfirmed invocations remain requested.                                                       |
| 8050a05          | Shared project boards, owner-selected members, assignment tracking and revocable links to immutable local studio versions. Removing a link cannot retract a member's copy. |
| 1db1d8f          | Private media reopening and cancellable 16-bit mono or stereo PCM processing. The browser worker ends with the tab.                                                        |
| ef3ff27          | Production browser container, HTTPS proxy, scheduled objective Terraform flag and encrypted archive copy timer.                                                            |
| 0e960d6          | Eligible alternate-model discovery, input-bound ordering and exact-prompt resubmission with fresh consent on the same credential.                                          |
| c875fbf          | Issued closed-month records and subscription audit, with no collection or payment credentials.                                                                             |
| a0dc6ed          | Five owned public repositories via the public GitHub API, explicit handoff to local research and no connector credential sent to the model.                                |
| d933320, df9c139 | Local preset policy, per-wave token allocation, planner reservation, simple studio fast path and streaming adaptive synthesis.                                             |

### Incremental SQL after 20261213114000

Keep the sixteen earlier forward migrations. These eight additional scripts are prepared in dependency order. None has been applied.

| Script                                  | Dependency                                                                                          |
| --------------------------------------- | --------------------------------------------------------------------------------------------------- |
| 20261213120000_gemini_threads.sql       | Durable Gemini projections, receipts and authenticated admission                                    |
| 20261213121000_scheduled_objectives.sql | Workflow schedules, event receipts and local checkpoints. Reuses one local admission implementation |
| 20261213122000_objective_control.sql    | Existing Gemini child RPC and durable cancellation                                                  |
| 20261213123000_local_tool_activity.sql  | Workspace actor guard and Auth users                                                                |
| 20261213124000_project_boards.sql       | Workspace library primary key and author-scoped version retention                                   |
| 20261213125000_gemini_route_grants.sql  | Gemini BYOK bindings, catalog, health and thread columns                                            |
| 20261213130000_reporting_documents.sql  | Statement subscriptions and verified receipts                                                       |
| 20261213131000_agent_policy.sql         | Local knowledge reference projection, claims and objective admission                                |

### Activation and rollback

- Set THINKFRAME_SCHEDULED_OBJECTIVES on the core, web and local worker only for the same loopback database. Both the workflow and durable local profiles must be enabled. Expired, skipped, oversized, unauthorized or capacity-limited handoffs do not start an objective. The dispatch window is fifteen minutes. Pause schedules before retiring a consumer. Cancel already queued jobs separately.
- Extra Gemini models are disabled by default. An independent operator must supply a private.gemini_model_grants record for each model, actor, workspace, account, credential and connection revision, expiring within 24 hours. The compose.gemini-routing.yaml overlay takes a comma-separated THINKFRAME_GEMINI_EXTRA_MODELS allowlist and a single JSON array of distinct approved token profiles including the primary. Refresh evidence through settlement. Each selection still requires recent successful health, catalog and billing evidence and the worker reservation and receipt path. Revoke grants to stop new use. Do not retry an uncertain dispatch.
- The browser Dockerfile uses repository-root context, with NEXT_PUBLIC_APP_URL, NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY set at build time. Only a publishable key belongs there. Use an approved image digest, matching runtime origin, exact browser authority, restricted HAProxy bundle and the optional browser profile in compose.production-browser.yaml alongside compose.production.yaml. The separate listener uses 9443 and the BFF binds loopback 3010. Keep the compatibility origin distinct. No provider secrets enter the browser image.
- The optional archive service requires rclone and a restricted archive remote configured in /etc/thinkframe/backup/archive.conf plus THINKFRAME_ARCHIVE_PREFIX in archive.env. Use trusted encrypted transport and separate retention controls. Only completed encrypted dumps are eligible. Replication neither removes remote objects nor manages retention. The timer has not been installed.
- Disable affected profiles and stop new submissions before rolling back clients and workers. Preserve new tables and immutable accounting history. Coordinate reader upgrades with projection changes. Existing clients that reject additional response fields require a compatible API version.

### Remaining source work

The [roadmap](../ROADMAP.md) records remaining work by phase. External authorization is required for live evidence, hosted migrations, storage and archive destinations, signed clients, hardware, payments and production deployment. Those dependencies are separate from incomplete source features. No automated development validation, hosted mutation or deployment is recorded for this continuation.

## Continuation after 03703f7

The [file register](CONTINUATION_FILES.md) maps each implementation commit to its source paths. Activation and production acceptance remain separate.

| Commit              | Integrated source                                                                                          | Dependency or limitation                                                                                                                                                 |
| ------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 4a72b7a             | Common optional Pydantic AI execution adapter and configured local engine, device and artifact identity    | PYTHON_AGENT_SDK_ENABLED at build and runtime. Operator-supplied identity alone does not prove the loaded artifact.                                                      |
| 4d4e7d4             | One consented local recovery for a pre-dispatch Gemini evidence failure, with history and stop propagation | 20261213132000_local_recovery.sql after scheduled objectives and objective control. Use compose.hybrid-recovery.yaml only with the same isolated database on both paths. |
| 28807ff             | Workflow graph layout, move controls, typed equality and parallel execution of independent nodes           | 20261213133000_workflow_literals.sql after tool workflow conditions. Two ready nodes per wave, existing lease and output bounds.                                         |
| c5a60cd and 139b3d0 | Additional approved Tauri surfaces and explicit removal of webview browsing data                           | Server sign-out remains separate. No remote IPC permissions.                                                                                                             |
| 098108c             | Versioned group label, archive and pin changes with inheritance on new turns                               | 20261213134000_conversation_labels.sql after Gemini history and threads. Upgrade the projection readers with the SQL.                                                    |
| cfb0ac5             | Mobile UTF-8 import, comparison, eligible route discovery and explicit reroute consent, Catalyst target    | Caller-scoped release and separate routing grants remain mandatory. Platform SDKs and signing are external.                                                              |
| 71ad8fd             | Two-person external artifact release, revocation, isolated signed delivery worker and activity inbox       | 20261213135000_artifact_dispatch.sql after workspace library and actor guards. No enabled destinations.                                                                  |
| 0144386 and c92389d | PDF preview in Knowledge and Gemini Chat                                                                   | Optional networkless Rust converter, Poppler text layers only.                                                                                                           |

### Operations and rollback

Prepare the four additional forward migrations in timestamp order after 20261213131000. No application to any database is recorded. Keep all historical scripts, grants and receipts. Disable feature flags and stop new work before reverting readers. For group organization deploy SQL and compatible API and BFF together.

For PDF parsing use compose.pdf.yaml, the pdf profile and THINKFRAME_PDF_PREVIEW on core. Mount a dedicated private directory owned by UID 65532 at THINKFRAME_PDF_SOCKET_DIR. This parser has no network, credentials or access to application data. Inputs and UTF-8 outputs are limited to 32 KiB and at most 32 pages. Review the text before ingestion or sending. Scans without a text layer require separate OCR.

Artifact dispatch is opt-in on a local workspace. Only after independent authorization, register the workspace and fixed DNS hostname in private.artifact_destinations. Use a dedicated TLS login named thinkframe_delivery_login inheriting only thinkframe_delivery, a restricted egress rule for the approved HTTPS IP and database, a unique signing secret of at least 32 random bytes and the file mounts in compose.artifact-delivery.yaml. Set the matching host, public IPv4 address, workspace ID, approvals and delivery flags. The artifact-delivery profile sends only the reviewed studio and text JSON to /thinkframe/artifacts. The endpoint should reject stale X-ThinkFrame-Time, deduplicate Idempotency-Key and verify the hex HMAC-SHA256 in X-ThinkFrame-Signature over timestamp, a dot, request UUID, another dot and the exact body. Never log payloads or database parameters.

A requester discloses a saved version to workspace administrators for twenty minutes. A second active administrator approves, the author explicitly queues and the consumer rechecks the version, identities and destination. Disable the destination and stop the worker to suspend dispatch. Revoke queued items before reactivation. HTTP success means endpoint acceptance only. Treat uncertain and interrupted sends as requiring direct reconciliation with the receiver. No automatic retry or duplicate claim is permitted.

## Continuation after d92c96a

Source increments in draft PR 90 are listed below. See [changed files by commit](CONTINUATION_FILES.md) for the complete paths. The six new forward migrations follow 20261213135000. No migrations have been applied.

| Commit              | Functionality                                                                                                                                                                                                                                                                                             | Migration and dependency                                                                                              |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| 2b878f3             | A coordinator with a newer lease can adopt an unclaimed specialist request. Completed siblings are collected concurrently. In-flight calls under a lost lease are never replayed.                                                                                                                         | 20261213140000_specialist_adoption.sql after local specialist leases and policy-aware context                         |
| bd71dc4             | Local and hosted intake distinguish single transformations from separate deliverables and dependent operations. Local specialists can escalate explicit uncertainty or a truncated response within role policy and remaining budget. Prior hosted objective manifests retain their original replay rules. | Existing checkpoint and dispatch slots                                                                                |
| 592a5d3             | Local silent WebM clip export, captions and title cards with opt-in private storage.                                                                                                                                                                                                                      | Existing private media bucket                                                                                         |
| ed83394             | Board members propose artifact edits. The author can accept a replacement as a new revision and share it on that board. Withdrawal, removal and version changes invalidate corresponding proposals.                                                                                                       | 20261213141000_project_edits.sql after workspace library and project boards                                           |
| 03117d9             | Monthly job limits, daily per-member limits, capacity history, role-level local token counts and owner-level policy updates.                                                                                                                                                                              | 20261213142000_capacity_policy.sql extends the existing workspace admission trigger and uses its lock and write gates |
| 27ab64c             | Scheduled tool graph → adaptive local objective → optional Rust text count or digest. New job, capacity check, event receipt, source authorization and cancellation boundaries for the last stage.                                                                                                        | 20261213143000_objective_results.sql after scheduled objectives, tool leases and workflow conditions                  |
| 9380fba and f84d18b | Workspace profile discovery, pinned serving aliases, active artifact, engine, device and output ceiling checks before inference.                                                                                                                                                                          | Operator registry and matching approved model deployment                                                              |
| 9ddee9c             | Terraform options for registry, PDF extraction and specialist dispatch on isolated Docker hosts.                                                                                                                                                                                                          | Separate immutable images and mounted file references                                                                 |
| f7230c7             | The worker records first text, stream duration and finish reason in the same transaction that holds the answer. Web, SwiftUI and Compose display these only on verified release. Old rows have no inferred timing.                                                                                        | 20261213144000_gemini_stream_timings.sql after Gemini reconciliation and objective projections                        |
| 8a55358             | Rust line comparison with rolling longest common subsequence, capability descriptions, one-time local role grants and typed workflow results.                                                                                                                                                             | 20261213145000_line_diff_grants.sql after local tool activity and workflow literals                                   |

### Activation details

Use coordinated API, client and worker versions with the new projections. Preserve old history, admission budgets, claims, receipts and checkpoints during rollback. Stop new dispatch before changing services. Disable scheduled objectives on all participating processes and drain running jobs before removing follow-up support. A queued continuation holds a saved answer reference. Losing the original source or membership prevents execution. Only retained successful answers of at most 8 KiB are eligible. This consumes a separate job and one of eight tool slots. Already queued work is cancelled separately.

Capacity writes use both THINKFRAME_WORKSPACE_LIMIT_WRITES and the existing app.thinkframe_limit_writes database gate. Monthly totals use the UTC daily ledger since its introduction. Initial member counts can only backfill retained jobs from the current day. Later deletions and cancellations do not refund admissions. The local role breakdown counts completed steps from retained successful jobs, excludes planner calls and is separate from Gemini settlement and billing. WebM needs canvas capture and a WebM MediaRecorder codec. This export runs for 1–30 seconds while the tab is visible.

For the registry merge compose.model-registry.yaml after one inference overlay, any GPU overlay and compose.specialists.yaml. Provide THINKFRAME_LOCAL_REGISTRY_PATH and THINKFRAME_LOCAL_REGISTRY_SHA256 for a private, immutable JSON file with a profiles array of up to 32 entries. Each entry contains name, revision, engine (llama.cpp or transformers), digest, devices (cpu and/or cuda), max_output (1–512), and workspaces (canonical UUID strings). Use the GGUF bytes digest or the promoted Transformers serving manifest digest. Set THINKFRAME_REGISTRY_ENGINE, THINKFRAME_REGISTRY_DEVICE and THINKFRAME_REGISTRY_ARTIFACT to the matching active configuration. All consumers need the same read-only inventory. The inventory supplies neither paths nor endpoint addresses to clients. Stop and drain consumers before changing artifacts. A digest-bound llama.cpp listener must report its exact alias in /v1/models. Unsupported identities fail closed. Terraform's local_registry object takes path and sha256 and uses the local_model CPU configuration. Its distributed_specialists flag also needs the local-specialist image and worker-only secret file. Its pdf_socket_dir must be distinct from Redis and tool sockets.

### Remaining implementation

The current [roadmap](../ROADMAP.md) remains authoritative. Higher priority open work includes richer hosted recovery without replay, additional native controls and workflow graph composition. Separate external dependencies include eligibility, billing and receipt evidence, authentication and mail infrastructure, private model and data approvals, device builds, deployment hosts and operator authorization. No validation commands, live execution, CI changes, data modification, deployment or merge are part of this work.

### Continuation after 94efabb

| Commit                    | Integrated source                                                                                                                                                                                                    | Forward SQL and dependencies                                                                                                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| b6566e6, 8d1d43e          | Native pre-dispatch recovery consent, local run readback, local role, resource and collection controls                                                                                                               | Existing recovery and local policy migrations                                                                                                                                    |
| 3d7a86e, 48f7106, ba43a97 | Native retained search and labels. Browser and native group deletion requires the current stamp and count plus explicit consent. Active, linked and unsettled turns are protected. Separate copies and usage remain. | 20261213150000_forget_conversation.sql after conversation labels, objective control, local recovery and receipt projections                                                      |
| a9276c1                   | Forgetting a scheduled objective permanently breaks the authorization reference. Recheck the active or completed schedule, subject and tool at execution.                                                            | 20261213151000_answer_lifetime.sql after 20261213143000_objective_results.sql. Drain outstanding answer continuations before applying. Older receipts have no retroactive grant. |
| f0e0e13                   | SwiftUI and Compose inspect and hash exact delivery JSON, distinguish author and reviewer, confirm actions and show uncertain results                                                                                | Existing delivery migration, operator-owned target and worker. Disabled by default                                                                                               |
| 357952c                   | Both native apps browse shared boards, assign and move tasks by revision and read linked studio versions                                                                                                             | Project and proposal migrations                                                                                                                                                  |
| f4a7e12                   | Private-context preview routes to governed adaptive objectives. New roots use released finish reasons for truncation and only the user message for intake.                                                           | Stream timing projection and existing private-context gate. Keep previous intake versions for replay                                                                             |
| 07ecfe9                   | Native PDF, ODT and DOCX server text extraction with editable preview and separate explicit send                                                                                                                     | Existing Knowledge adapter, PDF isolation profile for PDF only                                                                                                                   |

See [file register](CONTINUATION_FILES.md) for per-commit paths. Keep the new database restrictions on client rollback. Remove intake of new contextual objectives before downgrading the API and retain a reader capable of resuming their manifests. These are source changes only. No hosted migration, provider activation, production rollout, payment, CI change or development verification was performed.

### Continuation after 5bafc69

| Source                    | Change                                                                                                                                                                                                                 | Forward migration                                                                                                                                                                       |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 8dab3eb                   | GitHub Research Studio grants one answer or analysis role a public metadata lookup. The caller, workspace, account revision and exact reviewed fields must still match. No private access, writes or background grant. | 20261213152000_repository_read_activity.sql follows the local tool journal and line comparison constraint                                                                               |
| cf4e4a8, 234e42f          | Schedule editor, typed Python commands, worker dispatch, dependency references, per-node outcomes and lease checks for additional local objectives, measurement and hashing                                            | 20261213153000_adaptive_branches.sql after answer lifetime, workflow receipts, capacity and local admission                                                                             |
| 164ae94                   | Concurrent upstream Codespaces and Actions environment work retained unchanged                                                                                                                                         | None                                                                                                                                                                                    |
| 5da4a5a, 7a9a489, 234e42f | Private WAV job management, redis wakeups, local-only worker, network-isolated speech model, transcript history, export and erasure                                                                                    | 20261213154000_local_speech.sql after durable Gemini and worker admission, media storage and workspace capacity. Requires Supabase Storage object IDs, version, MIME and size metadata. |

The [file register](CONTINUATION_FILES.md) separates changes by commit. The additional SQL is prepared only. Release the migrations in order before enabling the updated clients. Preserve the admission and activity tables through rollback. Stop new submissions before rolling back a worker. Let queued work drain or cancel it, and keep expiration processing available for retained records.

#### Scheduled branch execution

Under the existing scheduled objective opt-in, the first successful local answer becomes step zero. Every additional step selects one preceding result. A dependent objective can use an earlier Rust result or an answer. It saves at most the first 1,000 characters of evidence, marks abbreviation and skips contexts over 2,000 UTF-8 bytes. Tools read the original authorized answer by reference. Keep the whole branched graph within eight nodes including initial tools and the first objective. All further admissions require a live schedule, an eligible subject and capacity within 20 minutes of the event. Each occurrence and ordinal has a unique admission. Stop queued jobs separately. No automatic external delivery or Gemini call is allowed.

#### Private speech activation

Use a disposable local Supabase instance with an approved private storage bucket. Overlay compose.speech.yaml on the workflow and coordination configuration. Enable THINKFRAME_MEDIA_STORAGE_ENABLED and THINKFRAME_LOCAL_SPEECH only for an approved deployment. Configure one canonical THINKFRAME_SPEECH_WORKSPACE UUID and a lowercase THINKFRAME_SPEECH_DIGEST containing the SHA-256 of the approved model manifest. Mount the local worker service key file using THINKFRAME_SPEECH_SECRET_PATH. Point THINKFRAME_LOCAL_WORKER_SUPABASE_URL at the local loopback API. Use a dedicated private directory owned by UID 65532 for THINKFRAME_SPEECH_SOCKET_DIR. The speech profile uses a separate worker and a CPU recognizer with no network or service credentials. Never share the socket with other deployments.

Provide THINKFRAME_SPEECH_MODEL and THINKFRAME_SPEECH_MANIFEST using the existing approved model provenance schema. A reviewed Wav2Vec2 CTC safetensors checkpoint, matching vocabulary, tokenizer and 16 kHz feature extractor are required. Language support depends on that checkpoint. No weights are included or downloaded. The recognizer accepts uncompressed 16-bit PCM WAV, 8–48 kHz, mono or stereo, 0.25–20 seconds and at most 4 MiB. It rejects silence and unusable output. Results are model estimates. Jobs have a three-minute deadline, two attempts, one active admission per actor and workspace, and a 20-job rolling daily cap. Only the current private source version permits reads. Transcript erasure preserves accounting. Results expire after 24 hours and a running worker removes expired terminal records in batches. Worker metrics use optional loopback port 8065. Keep the worker running until expiration has drained on shutdown.

Activation, platform acceptance and operation remain separate. No new CI workflow was authored in this continuation. No verification commands, migration application, hosted data changes, model execution, payments or rollout were performed.

### Continuation after 8950ab5

| Commit  | Integrated source                                                                                                                                                  | Dependencies                                                                                                                                                |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| a47d8df | Owner-entered per-seat terms on closed statements, quoted monthly total, administrator readback, export and void history. All pro formas have zero due.            | 20261213155000_internal_quotes.sql after reporting documents. Retains both owner write gates. No rate, payment instrument or plan activation is configured. |
| 10826ec | A specialist first reserves an identity. A current, unexpired start releases the prompt. An unused reservation can move once.                                      | 20261213160000_specialist_reservations.sql after 20261213140000 and the local specialist ledger. Upgrade SQL before consumers.                              |
| 382de29 | Local Terraform definitions for the standalone Next BFF, restricted CPU speech service, worker secret mounts and dashboard coverage                                | Separate approved image digests, local Supabase and model provenance. See infra/terraform/local/README.md.                                                  |
| 2003e77 | Evidence boundaries for intent analysis, explicit direct requests, duplicate assignment elimination, transfer of measured unused capacity to dependent local calls | Preserve earlier hosted intake policies. New roots use bounded-v5 or context-v2.                                                                            |
| 933e0ae | Mobile library controls for private plain text, filing, reindexing, text and vector search, citations, preference retention and deletion                           | Existing authorized Knowledge API and ingestion and embedding workers                                                                                       |
| 483d87a | Research, Coding, Documents, Data and Creative mobile interfaces, CSV profile, optional document references, private text revisions, browsing and export           | Existing local context and version library APIs over the HTTPS gateway                                                                                      |

A specialist reservation lasts at most eight seconds, within the existing assignment expiry. A consumer that obtained a start may have invoked inference and cannot be reassigned. Legacy claims remain atomic. Roll back the consumer first. Retain the migration and terminal task records. A commercial quote is an estimate entered by the workspace owner. It never grants entitlements or requests payment. Voiding preserves the original terms. Roll back application code before removing new commands from service.

No automated validation or acceptance was performed. The [changed files](CONTINUATION_FILES.md) are grouped by commit. The [phase ledger](../ROADMAP.md) tracks remaining work.

## Continuation after 299e136

| Commit           | Delivered source                                                                                                                                                                                                                               | Forward dependency                                                                                                                                                     |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 92c6a5c          | Same-credential released stream observations and alternate model authorization bound to the selected grant, credential revision, prompt, requester and token profile. The browser, SwiftUI and Compose render availability and timing.         | 20261213161000_route_observations.sql after route grants 125000 and timing 144000                                                                                      |
| 15143af, e9ceffe | Browser and mobile users review exact released excerpts before copying to a new local team objective. The confirmation digest changes if the rendered payload changes. Deleting an original leaves previously authorized copies.               | Existing Gemini release and local admission APIs                                                                                                                       |
| de0278d          | Revisioned owner controls restrict job kinds by role. New durable admissions recheck role in the inserting transaction. The policy cannot authorize an otherwise prohibited job. Existing jobs and direct unsaved calls are outside this rule. | 20261213162000_role_admission.sql after workspace capacity 142000 and speech 154000. Writes require THINKFRAME_WORKSPACE_LIMIT_WRITES and app.thinkframe_limit_writes. |
| b7c3adb          | Native project creation, rename, member access, due dates, discard, sharing and withdrawal, private suggestions, approval and deletion                                                                                                         | Project boards 124000 and proposals 141000                                                                                                                             |
| ac0068f          | Scheduled objectives can join distinct earlier results in the same occurrence. Independent branches can queue concurrently. A missing, expired or failed input prevents joint dispatch. Tools keep one answer source.                          | 20261213163000_schedule_joins.sql extends the 153000 graph functions                                                                                                   |
| bbda58c          | Mobile review of private context for chat and adaptive objectives, digest confirmation, request lookup and same-ID retries                                                                                                                     | THINKFRAME_GEMINI_CONTEXT_ENABLED and authorized private knowledge                                                                                                     |
| 7869c1e          | Local team prompts budget the goal and evidence separately within 8,192 bytes. Oversized serialized payloads progressively shorten the largest pieces.                                                                                         | Existing local runtime                                                                                                                                                 |

Apply forward migrations only under separately authorized rollout. Preserve role enforcement and existing receipts on rollback. Pause schedules with joined inputs before reverting consumers and keep their PostgreSQL dispatch function in place. Older code must never reinterpret joins as single-input work. No new credentials, models, payments or endpoints are activated. [Changed source paths](CONTINUATION_FILES.md) and [open work](../ROADMAP.md) remain distinct from acceptance.

## Continuation after 1bf0620

| Commit  | Source                                                                                                                                                                                                                                               | Operator dependencies                                                                                                                                                                                                                                                              |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| aa7206b | Knowledge and Chat can extract text from static English PNG scans on the web. Native Gemini attachments use the same private preview endpoint. The isolated Rust worker removes ancillary metadata and invokes Tesseract with a fixed English model. | Rebuild the optional pdf-preview service. Supply the private socket and enable THINKFRAME_PNG_OCR or Terraform png_ocr. Limit 32 KiB, 8-bit gray or true color with optional alpha, no interlacing, maximum side 2,048 and at most 2 million pixels. No scanned PDF rasterization. |
| 00d48b5 | Local Creative generates editable graphic layouts and instrumental scores. Browser canvas and the PCM worker render PNG and mono WAV. Existing export and private storage handle reviewed output.                                                    | Local inference for drafts. Manual JSON rendering works on device. A malformed response remains editable. No hosted image, audio or video model is enabled.                                                                                                                        |
| 607fee6 | Explicit independent deliverables and ordered transformations can supply the local graph directly. A spare inference can service a third specialty or a dependent specialist request. Task evidence and recovery share the existing ledger.          | Roll out consumers of four activity rows before the new coordinator. Drain new structured runs before rolling back readers. No quota, concurrency or deadline increase.                                                                                                            |
| ad6dad3 | Apple and Android template editing, history, workspace publishing, private installation, withdrawal, deletion and local runs. Recent workflow jobs expose results and cancellation.                                                                  | Existing library, workflow and local run routes and role checks. Publish only under the current administrative policy.                                                                                                                                                             |
| e3f6cae | Both mobile platforms support editable schedule definitions, confirmation, objective branch receipts, pause, resume, revoke and webhook triggering.                                                                                                  | Existing schedule and optional local objective activation controls. The mobile editor takes JSON. The web editor provides visual controls.                                                                                                                                         |

These increments require no additional migration beyond 20261213163000. Mobile platform builds, OCR assets, local models and interactive acceptance remain external. No validation suite, database change or deployment was performed.

## Continuation after 36d7cf5

| Commit           | Implementation                                                                                                                                                                                          | Activation and limits                                                                                                                                                                                                                                                                                                           |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| b1a69c5, f3f7ef2 | Separate production Docker Terraform module. TLS edge, Next.js browser, Go, mTLS gRPC and FastAPI with private metrics and bounded logs. Internal workspace session commands keep their private origin. | [Host and rollback instructions](../../infra/terraform/production/README.md). Stopped by default. No resources created. This profile disables domain writes and inference.                                                                                                                                                      |
| 387d22d          | Browser encrypted export of settled retained turns, account and workspace matching, text-only reimport and manual excerpts with fresh consent                                                           | AES-GCM with a separate random salt and nonce per file, PBKDF2 SHA-256, 600,000 iterations. Files outlive server expiry under the user's control. A holder of the file and passphrase can decrypt it independently. No restoration of job state, receipts or permissions.                                                       |
| d9ee066          | Fixed-origin public DOI lookup for the first selected Research Studio role on web, or the answer role on mobile. Output includes the exact DOI and returned metadata.                                   | 20261213164000_public_citation.sql extends the tool journal constraint after 152000. Use compose.research.yaml with THINKFRAME_CROSSREF_ENABLED and THINKFRAME_CROSSREF_WORKSPACE for one approved local workspace. No credential, prompt, document or memory travels to Crossref. No automatic retries or redirected requests. |

Disable the Crossref flag before reverting the app. Keep the forward activity constraint and journal rows. Private chat files have no server recovery key. No automated development validation was run.

## Historical checkpoint · 2026-12-13

**Safe stop.** The last source commit is `da97b9bc9b9e439a25ee28c84c3496d5069bb0fb` on `feat/thinkframe-autonomous-integration` in Athithiyan-org-s/ThinkFrame-Agent. Keep [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) open against `Develop`. Start from the current remote PR head. Preserve newer commits and local edits. Use [the file register](CONTINUATION_FILES.md) and [roadmap](../ROADMAP.md) to skip completed work.

### Completed source since f92b22e

| Commit  | Changes and dependencies                                                                                                                                                                                                                                           |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| e05e439 | Released Gemini turns expose scoped receipt references and release delay across Python, web and native clients. Prepare readers before applying `20261213165000_released_receipt.sql` after the existing timing and receipt definitions. No migration was applied. |
| bdd5abb | Shared PyTorch GPU admission for training, local inference and optional CUDA speech. The speech overlay requires a compatible NVIDIA host.                                                                                                                         |
| 7175461 | Operator-only reconciliation container with separate credentials, bounded evidence files and explicit independent zero-cost confirmation. External evidence is still necessary.                                                                                    |
| fd4a1ea | Apple and Android governance controls, spending limits, performance, free reporting and statement details.                                                                                                                                                         |
| dd57a59 | Native private media transfers, deletion, transcription and cancellation. Requires private bucket policies, storage activation and configured offline speech assets.                                                                                               |
| fae6801 | Apple refresh rotation coordinated across sign-out. Both mobile clients link signup and recovery to a configured HTTPS web origin.                                                                                                                                 |
| da97b9b | SwiftUI and Compose read and write the browser's encrypted conversation format. Text-only draft reuse requires account and workspace matching and new consent.                                                                                                     |

### Pending work and blockers

1. Phase 12 scanned PDF ingestion was the next item, since implemented in ae4d0dc and extended in 1d04a55. No rasterization changes were started. Extend `services/pdf-preview/main.rs` for bounded, opt-in offline OCR when an unencrypted PDF has no text layer. Preserve ordinary PDF extraction, input and output caps, the isolated process boundary and deadlines. Then expose the option via `apps/core-api/knowledge_ingestion.py`, `knowledge_api.py`, the existing Compose and Terraform parser settings, and web and native preview guidance.
2. Continue the remaining [phase rows](../ROADMAP.md) and [AAI register](../AUTONOMOUS_INTELLIGENCE_FOLLOW_UPS.md). Hosted recovery and scheduling must retain independent consent and avoid duplicate dispatch. Other open work includes authorized comparison routing, integration adapters, media formats, enterprise administration and native parity.
3. External activation depends on approved Gemini evidence, isolated service credentials, infrastructure, platform SDKs, signed native builds and GPU resources. No merge, deployment, hosted write, paid service or production activation is authorized.

**Test results.** No development validation commands were run under the implementation-only instruction. No passing result or production acceptance is claimed. Record independent evidence for the applicable revision before marking objectives verified.

## Continuation after cf10913

The implementation plan for this increment was to finish the saved scan task, improve adaptive planning and resource sharing, then extend Research Studio, media editing and native governance. Acceptance depends on retaining all authorization, consent, usage and isolation limits on each supported target. The following records describe source changes only.

| Commit           | Changes                                                                                                                                                                                                                                                           | Dependencies and boundaries                                                                                                                                                                                                                                                                                                                                                                                               |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ae4d0dc          | The Rust preview worker can rasterize textless PDFs and recognize English text for the existing authorized ingestion and chat preview path.                                                                                                                       | Upgrade the parser first. Enable THINKFRAME_PDF_PREVIEW plus THINKFRAME_PDF_OCR in compose.pdf.yaml or configure the Terraform local parser socket and pdf_ocr. At most three pages for scans, 1,400 pixels per side, one bounded grayscale raster at a time, 32 KiB input and combined text, shared process deadline. Any page failure refuses the scan. A PDF with a partial text layer still uses ordinary extraction. |
| 3982a96          | Local specialist reservations now weight the requested detail, workload and dependencies. Nested delegation keeps the existing ancestors.                                                                                                                         | The existing private PostgreSQL checkpoint stores the reservation vector. Drain older coordinators before enabling new writers. An older snapshot uses equal allocations.                                                                                                                                                                                                                                                 |
| 0e4b03c          | Gemini private previews reserve space for selected document and memory sources. Released dependencies share the available encoded prompt budget.                                                                                                                  | New context-v3 and bounded-v6 formats preserve older request reconstruction and consent binding.                                                                                                                                                                                                                                                                                                                          |
| 84e9838          | On-device MP3 editing in Media Studio, including private files. Frame parsing and WebCodecs feed the existing WAV editor.                                                                                                                                         | Up to 150 seconds, contiguous Layer III frames, supported browser decoder required. Speech uses a separately uploaded eligible WAV excerpt.                                                                                                                                                                                                                                                                               |
| fbe0d5c, aee377c | Python Agent Studio uses adaptive intake. Python chat supports objective stop, editing, governed alternative review and released comparison metrics. Web, SwiftUI and Android accept bounded-v7 tasks. Released comparison reads overlap within the caller scope. | Deploy readers first. Limit 2,400 UTF-8 bytes and 2,500 serialized task bytes for new plain objectives. Local recovery stays at 1,200. No expansion of the 4,000-byte provider envelope. Active inference stays serialized and independently authorized.                                                                                                                                                                  |
| add421b, 2e7cd5c | Optional researcher account linking, public DOI selection and browser management from Apple and Android.                                                                                                                                                          | See the ORCID activation notes below.                                                                                                                                                                                                                                                                                                                                                                                     |
| 8e94ab8          | Native role restrictions, issuance of closed reporting statements, internal seat estimates and voiding.                                                                                                                                                           | Existing role, statement, quote and write-policy gates. No payment, entitlement or tax document.                                                                                                                                                                                                                                                                                                                          |

### ORCID activation

The new forward migration `20261214001000_researcher_identity.sql` follows `20261213165000_released_receipt.sql`. It depends on workspaces, auth.users, audit_events, the private schema and private.job_actor_allowed. It creates a forced-RLS table, a no-login broker and an execute-only function. The migration is prepared only. A separately provisioned thinkframe_orcid_login identity needs membership in thinkframe_orcid_broker and private schema access. Use a verified TLS connection and disable database parameter logging for this login. Grant no access to other brokers.

Use compose.orcid.yaml with THINKFRAME_ORCID_CLIENT_HOST_FILE and THINKFRAME_ORCID_BROKER_HOST_FILE referencing restricted files. Set THINKFRAME_ORCID_CLIENT_ID and the registered HTTPS THINKFRAME_ORCID_CALLBACK ending in /api/ai/orcid/callback on the exact NEXT_PUBLIC_APP_URL origin. Keep callback query strings out of proxy logs. Enable THINKFRAME_ORCID_ENABLED separately in core and Next.js. gRPC deployments also require the existing write gate and THINKFRAME_GRPC_ORCID_PROFILE_ENABLED. Confirm provider terms, public API eligibility and client registration before activation. No credentials are needed by native applications.

Only the /authenticate scope is requested. State is actor and workspace bound, expires after five minutes and is consumed before exchange. OAuth tokens are discarded. The stored public iD grants no workspace privileges. Public works retrieval is manual, without a bearer token, capped at 1 MiB and ten DOI results. Large records or unavailable anonymous access can prevent retrieval. Selecting a DOI only fills the local form. Sending it to Crossref requires separate operator configuration and user consent. Disconnect clears the workspace link. Provider authorization can be revoked separately at ORCID.

For rollback, disable new browser and native controls before disabling core services. Disable PDF OCR before reverting the parser. Retain the append-only SQL history, private connection records and report documents. Retain readers for saved objective versions and outstanding reservations.

## Continuation after 35abaa8

| Commit           | Installed source and remaining dependencies                                                                                                                                                                                                                                  |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 4edc08e          | Pure workflow nodes commit success or skip independently. A new worker can restore a dependency-closed prefix under its own valid lease. Enable THINKFRAME_WORKFLOW_CHECKPOINTS or the local Terraform workflow_checkpoints setting only after migration and worker upgrade. |
| 4da6d0d          | Caller-only attempt and node activity across web, Apple and Android. The progress projection omits inputs and results. Use final receipts after intermediate data expires.                                                                                                   |
| 8a4cca5          | Confirmed halt locks and revokes a schedule and requests cancellation of outstanding retained jobs in all its trigger receipts. Existing revoke only stops future triggers. Running work may finish before observing cancellation.                                           |
| b41b93a          | Apple and Android edit private images and PCM WAV clips on-device. Explicit private uploads create new files. Maximum 24 MP, 8,192 pixels per axis, mono or stereo 16-bit PCM at 8–48 kHz, up to 20 seconds per rendered excerpt.                                            |
| a24a3c0, 8bf9e1d | Operator-supplied frozen bucket trees can be streamed to an age-encrypted media companion, linked to the encrypted PostgreSQL dump by digest. See infra/backup/README.md for isolated extraction, custody and consistency responsibilities. No hosted restore occurs.        |
| 1d04a55          | The optional PDF scan path recognizes individual pages without selectable text in short mixed PDFs. An entirely white page is ignored. Text and images on the same page still use the text layer only.                                                                       |

### Workflow migration order

Prepare 20261214002000_workflow_progress.sql after the existing private workflow reader, tool workflow runs and durable worker lease definitions. The service-only checkpoint RPC reauthorizes each write, matches the source digest and bounds saved results to 48 KB. Terminal transition or parent deletion removes progress. Next, 20261214003000_workflow_activity.sql reads this table under caller scope. Then 20261214004000_schedule_halt.sql requires the existing answer lifetime, branch, join and durable cancellation definitions. Apply none until separately authorized. Expose clients after SQL and Python. To roll back, hide the controls and disable worker checkpoint use, drain in-flight jobs and retain all SQL and receipts. Replaying previously uncommitted pure nodes can consume compute. No external side effects are eligible for node replay.

## Continuation after da74a5f

| Commit           | Source coverage                                                                                                                                                                               | Dependencies and limits                                                                                                                                                                                                                                                                                                                                           |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 02705f8          | Schedule any retained private template version on Apple or Android. Select a trigger, run ceiling, optional objective source and optional answer tool before the existing review.             | Copies are independent of later template edits. Advanced branches still use the JSON form.                                                                                                                                                                                                                                                                        |
| dab3123, 7d9fc0f | Optional physical device UUID admission for llama.cpp, Transformers, CUDA training and speech. The training CLI supports final-block fine-tuning with optimizer resume and promotion lineage. | See services/model-training/README.md. The device UUID is optional. The runtime must expose an exact match when configured. Shared lock files remain necessary on shared devices. Selective updates require compatible independent layers.                                                                                                                        |
| f0beaec, 54bb946 | A user can authorize the answer role or the first matching specialist to inspect the exact durable local prompt once via Rust. FastAPI, web and mobile clients show the invocation state.     | No retrieved contexts, tools from marketplace JSON or external adapters can be passed to this inspection. No release of raw tool output into the activity feed. A spent grant is never replayed.                                                                                                                                                                  |
| 4960bbe, 906794f | Browser and native schedules show retained occurrences in pages of ten with branch, objective, tool and cancellation states.                                                                  | Only retained trigger receipts are visible. The root job ID is a schedule-bound cursor. A deleted cursor requires reloading the first page. No intermediate outputs or input values.                                                                                                                                                                              |
| 4795d17          | Shared previews for XLSX and PPTX, native Knowledge import and a corrected web PNG contract.                                                                                                  | 32 KiB upload and rendered text, 256 KiB cumulative decompressed XML, up to 12 worksheets or 32 slides. No macros, formula evaluation, note extraction or external resolution. Raw values omit formatting. Hidden sheets and hidden rows are skipped, hidden columns refused. This is a text preview, not a redaction service. Review before storage or transfer. |

### Additional migration dependencies

Prepare 20261214005000_durable_tool_grants.sql after 04000 and the existing agent policy, journal, line comparison and specialist migrations. It extends private.local_ai_runs, keeps the earlier projection as a helper and uses the existing context authorization and fence checks. Upgrade consumers first. Drain prior workers. Merge compose.agent-tools.yaml with the coordination and local inference profiles and set THINKFRAME_DURABLE_TOOL_GRANTS and THINKFRAME_RUST_TOOLS_ENABLED on the core and local coordinator. Terraform local uses durable_tool_grants with tools and durable execution enabled. Only the coordinator receives the tools socket. A requested inspection without a recorded outcome is unresolved. Disable new submissions before draining or stopping coordinators. Preserve grant states and receipts.

Prepare 20261214006000_schedule_history.sql after 04000 and the scheduled branch and answer-retention definitions. It adds an ordering index and a caller-only read RPC with no new table access. Release the Python route before the web and native readers. Roll back by hiding the controls and retaining both additive migrations. Neither migration has been applied.

## Continuation after 9b7b6d4

| Commit  | Source coverage                                                                                                                             | Boundaries                                                                                                                                                                                                                            |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 46a4eba | Apple and Android video frame export to PNG, including a separately requested new private copy                                              | Nearby frame in a locally decodable MP4 or Android WebM, up to 32 MiB, ten minutes, 4096 px per axis and 8847360 pixels.                                                                                                              |
| 1bf31cd | Rank eligible Gemini choices using comparable released receipts from the same actor, workspace, credential and model                        | Up to 24 samples each in 24 hours within half to twice the prompt bytes and the same output ceiling. Three samples needed for median first text, stream time, settled token or truncation priority. A ranking never grants execution. |
| 9c8c407 | Explicit task joins, bounded reassignment and incremental local sibling checkpoints                                                         | Only independently completed results can be reused. A caller cancellation or ambiguous hosted outcome cannot initiate another paid or free request.                                                                                   |
| 5f450be | Structured Gemini objectives with an explicit task list start with useful specialist work. Additional released sources are shown on review. | Two or three explicit tasks, 1600 serialized bytes and at least 128 output tokens for this path. Four calls maximum, each separately approved and settled. Hosted execution is serial.                                                |
| eba3907 | Workspace owner and admin views of daily admissions, remaining capacity and warnings from 90%                                               | The monthly remainder divided by UTC days remaining is a planning figure. It confers no entitlement.                                                                                                                                  |
| 92e1fa0 | Opt-in systemd completion markers, private Python metrics, operator dashboard, Compose and production Terraform switches                    | Only the last successful process exit is recorded. See the backup instructions for the separate timer thresholds and archive recovery requirements.                                                                                   |
| 4cde119 | Python web workflow activity, scheduled objectives, retained trigger history, halt and one-use local role grants                            | Uses the same authenticated Python routes, migration dependencies and worker gates as browser and native clients.                                                                                                                     |

### Route and capacity reader dependencies

Prepare 20261214007000_comparable_routes.sql after 20261213161000_route_observations.sql and 20261213165000 released receipts. Prepare 20261214008000_capacity_timeline.sql after 20261213142000_capacity_policy.sql and the workspace admission ledger. Preserve the caller-only projections. Release database readers and Python services before new clients. Keep older clients on existing read operations. For rollback hide the new views, restore legacy request defaults and retain the additive SQL. Upgrade objective replay readers before emitting structured-v1 and keep support for active plans when disabling new admissions. No migration has been run.

## Continuation after e13836a

| Commit  | Functional changes                                                                                                                                                                                                                               | Activation and limits                                                                                                                                                                                            |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ae6d057 | Private uploads, downloads, deletion, local transcription consent, history, cancellation and erasure on the Python web client. Tauri adds account, workspace, team and Gemini destinations.                                                      | Compose workflow, tool and private media flags. Storage operations use the caller identity. The worker still needs the isolated speech profile. Two concurrent transfers per Python process and 32 MiB per file. |
| 7b85440 | Research Studio can grant a single public DOI lookup to DataCite or Crossref on Next, Python, Apple and Android. The destination is selected before consent and the journal excludes metadata.                                                   | DataCite was selected to support datasets. Only findable records and up to four creators are used. No records are fetched automatically or as fallback.                                                          |
| 1feda34 | Python studios can save editable artifacts, manage personal versions and shared boards, review suggestions, publish and install workspace templates and queue a reviewed private version.                                                        | Uses the existing library RPCs and requires disposable local storage. Installation copies data only. Each new run is separate from publication or installation.                                                  |
| cb13ca2 | The exact configured Gemini model is checked in the admission transaction for private previews. Source fingerprints are rechecked when committing the dispatch marker. Contextual structured objectives derive tasks only from the user message. | A fresh preview is required after rollout. Source deletion does not remove historical copies or retract a dispatched request. No retroactive lineage backfill for historical free-form turns.                    |
| 8aaa1dd | Optional named collection and local semantic retrieval for Gemini previews on web and mobile. Selection settings contribute to the digest and stay outside provider input.                                                                       | Requires the existing filing migration. Vector search needs the private embedding service, pinned revision and corresponding indexed documents. No synthetic embedding fallback on this path.                    |
| 4070e1d | Python Knowledge filing, collection search, reviewed file previews, attachments and durable local retrieval with references.                                                                                                                     | Existing document limits and isolated OCR flags apply. Browser-side import handles UTF-8 text and never submits a prompt automatically.                                                                          |
| 1aaa2d2 | Terraform local supports optional private media without speech, per-adapter citation scopes, private ORCID files, gRPC opt-in and loopback HTTPS.                                                                                                | See infra/terraform/local/README.md. Requires dedicated host paths, immutable images, a registered callback and trusted certificate. No host was provisioned.                                                    |

### Source protection and research migration order

1. Prepare 20261214009000_datacite_activity.sql after 20261213164000_public_citation.sql and 20261214005000_durable_tool_grants.sql. Preserve the existing activity constraints on every other tool. Release readers before writers. After outbound network and API terms approval, set THINKFRAME_DATACITE_ENABLED and THINKFRAME_DATACITE_WORKSPACE in compose.research.yaml or supply the datacite entry in Terraform citation_workspaces. Crossref is independently configured. To roll back, disable the relevant adapter and retain activity readers.
2. Prepare 20261214010000_gemini_private_sources.sql after the existing knowledge documents, durable jobs, Gemini queue, conversation links, objective control, alternate routes and released receipt migrations. It adds the source_guards column, caller-scoped submit_context_gemini RPC and checks under the original service-only effect boundary. Private document revision, ordinal, visibility, ownership, prefix digest and expiry are checked. Memory checks use ID, ownership, visibility, prefix digest and expiry. A new continuation, regeneration or route inherits the stored guard. A new edit is evaluated on its own content. Deployment requires draining the old workers, installing SQL under separate authorization, upgrading dispatch and objective readers, then enabling context submission. Keep old policy readers. An explicit CONTEXT_REVOKED result fails before transmission. An unknown barrier outcome never authorizes replay. To roll back, stop new context admissions, drain the queue and preserve compatible workers, guards, receipts and SQL.

## Continuation after c930df4

| Commit  | Source and operational conditions                                                                                                                                                                                                                                                                                                    |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 9b68b58 | Python web delivery requests bind a saved revision, destination and payload. A different administrator can inspect the exact JSON and digest before approving or rejecting. Only the author can queue a reviewed release. The existing worker claim ends the revocation window. Unknown outcomes must never be resent automatically. |
| ec3acb6 | Optional local Terraform artifact-delivery consumer. Requires existing 20261213135000_artifact_dispatch.sql, an independently provisioned destination, pinned IP, dedicated restricted login and signing key files, the immutable worker image and operator approval. No endpoint was registered or contacted.                       |
| 80424e4 | Private context retrieval now filters by actor, workspace, visibility, expiry and optional filing before ranking. The best text or pgvector match from each document precedes its secondary hits.                                                                                                                                    |
| c4271fa | Resolve Compose environment references and Terraform address and callback interpolation for the above profiles.                                                                                                                                                                                                                      |

Prepare 20261214011000_private_context_search.sql after 20261213114000_knowledge_collections.sql, existing embedding definitions and 20261214010000_gemini_private_sources.sql. The authenticated invoker function keeps RLS in force. Deploy SQL before upgrading the private preview reader. A new preview and consent are required when the ranked excerpts change. Disable new requests before rollback, retain the private source checks and leave previously authorized history subject to normal retention.

## Continuation after c4271fa — ORCID public works pagination

| Commit  | Source and operational conditions                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 911f558 | Python ORCID works now requests ten ORCID work groups per page, preserves the one MiB upstream response cap, and returns at most ten public DOI records. HMAC-signed cursors bind actor, workspace, ORCID identity revision, public snapshot metadata and position. A private broker-only digest ledger consumes each cursor once; cursor expiry is 15 minutes. Changed snapshots, replayed cursors and mismatched identity state fail closed. No ORCID OAuth access token is forwarded. |
| 85dd5c6 | Compose and local Terraform mount a dedicated URL-safe cursor signing secret as a read-only file. The service rejects missing file configuration and does not accept a direct environment secret. No secret value is committed.                                                                                                                                                                                                                                                          |
| 1d39c7f | Next.js ORCID request/response contracts bind cursor continuation to the authenticated actor and workspace. The BFF preserves invalid/stale pagination outcomes; the web Researcher selector accumulates explicit user-requested pages and offers a first-page restart.                                                                                                                                                                                                                  |
| 85a8b67 | SwiftUI and Compose ResearcherWorks selectors page results, enforce actor/workspace/revision and response bounds, and present a restart path when the snapshot changes or a cursor expires.                                                                                                                                                                                                                                                                                              |

Prepare `20261214012000_orcid_work_cursor.sql` after `20261214001000_researcher_identity.sql` and the preceding `20261214011000_private_context_search.sql`. It adds a forced-RLS one-use cursor digest ledger and a restricted `thinkframe_orcid_broker` RPC. Apply only through the authorized migration workflow after disposable-database acceptance; no hosted migration was applied. Configure a dedicated 43–128 character URL-safe cursor secret file before enabling pagination. The new reader fails closed if the migration or signing file is unavailable. Crossref and DataCite grants remain separate; each page request is explicit and no synchronization is started automatically.

## Continuation after 0e43092 — bounded hosted adaptive delegation

| Commit  | Source and operational conditions                                                                                                                                                                                                  |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 9147199 | Hosted Gemini objective expansion now validates a dependent specialist from a released leaf assignment and can extend a two-task proposal to a three-specialist graph.                                                             |
| 0e43092 | Reject duplicate delegated assignments and explicitly treat model-generated assignments and dependency excerpts as untrusted task context. The child inherits the original objective, authorization, budget and tool restrictions. |

The existing PostgreSQL `objective_dispatches` limit of three child slots, explicit caller advancement, per-request authorization and one-in-flight actor/workspace admission are unchanged. No concurrency relaxation, new provider call, new migration or automatic retry was introduced. Hosted post-dispatch ambiguity still requires reconciliation.

## Continuation after 20261214013000 — persisted hosted objective plans

| Commit  | Source and operational conditions                                                                                                                                                                                                                 |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 13dfb5f | The hosted objective reader can load a persisted validated specialist graph and uses optimistic revision updates after adaptive delegation or reassessment. The legacy root-answer reconstruction remains available when the feature flag is off. |
| 4bc0dab | Adds the authenticated Python RPC adapter and verifies the root, actor, workspace and manifest digest on every plan read/write.                                                                                                                   |
| 75137ea | Adds a strict plan-state response contract with root identity, manifest binding, revision and plan digest.                                                                                                                                        |
| cb4f616 | Adds the plan RPC to the private core allowlist.                                                                                                                                                                                                  |
| f5cd3bf | Prepares `20261214013000_gemini_objective_plans.sql`: a forced-RLS plan-only ledger bound to the root durable job, with manifest binding, bounded DAG validation, revision fencing and authenticated owner access. It is not an execution queue.  |
| 0570dbd | Exposes the opt-in `THINKFRAME_GEMINI_OBJECTIVE_PLAN_LEDGER` setting in the research Compose overlay, default false.                                                                                                                              |
| 327f03c | Adds the Terraform boolean activation control, default false.                                                                                                                                                                                     |
| 237c8cd | Documents migration-before-activation order and confirms that durable_jobs remains the only execution ledger.                                                                                                                                     |

| e19a078 | Reject malformed dependency arrays before invoking JSON array-length functions. |
| daa5945 | Bind plan reads and writes to a live durable root job; shared-lock reads and update-lock saves. |
| 863e689 | Map native HTTP 409 responses to a dedicated pagination conflict without extending the shared API error enum. |
| 907d734 | SwiftUI ResearcherWorks resets stale continuation state and requests a fresh first page. |

The new plan ledger is disabled by default. Apply the migration only through the authorized migration workflow after disposable-database acceptance; no local or hosted migration was applied. Root-job expiry/forget behavior remains authoritative, and the ledger does not enable post-expiry recovery. One-in-flight hosted admission, three child slots, explicit per-child consent and receipt fencing are unchanged.

## Continuation after 4c71ce7 — task-bound grants and objective-bound external effects

| Source commit | Scope                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| d020b7a       | Bind the existing durable local inspection grant to the actual active task, exact prompt SHA-256, root job, actor/workspace, and worker lease/fence. Persist the claim and dispatch boundary; keep the direct informational journal separate from the durable grant history. Rust verifies the supplied digest. Add explicit pre-dispatch revocation.                                                                                                                                                                            |
| 1f6d32c       | SwiftUI and Compose show the claimed task and grant state, and require explicit confirmation to revoke an unused grant.                                                                                                                                                                                                                                                                                                                                                                                                          |
| a30c54e       | Extend the existing artifact-delivery approval ledger to optional retained local objective/task outputs. Bind the exact saved version, author, workspace, source identity, destination, digest and expiry. Require the separate administrator decision and author release. The consumer commits its one-use sending claim before the network call. Distinct authenticated receiver receipts record outcome evidence without granting replay. Python, Next.js, SwiftUI and Compose expose review and consent for saved artifacts. |
| 4c71ce7       | Restore the previously implemented ORCID Python cursor source and migration 20261214012000 from 911f558. They had been omitted from the active branch tree during earlier continuation. Preserve the intervening source changes.                                                                                                                                                                                                                                                                                                 |

Prepared migrations: `20261214014000_bound_local_tool_grants.sql` and `20261214015000_objective_action_approvals.sql`. Drain or stop old local workers before applying the bound-grant migration, because it removes their previous consume RPC permission. No SQL has been applied. No new external destination was provisioned. Pure Rust inspections retain the existing user-selected role/action policy; irreversible artifact exports still require distinct human decisions and an approved fixed destination. Broader external action adapters are not yet implemented.

### Receiver protocol (operator gated)

Manual artifact deliveries keep the previous signing protocol. For an objective-bound delivery, signature version 2 is HMAC-SHA256 over the ASCII prefix `timestamp.delivery_id.workspace_id.binding_digest.` followed by the exact UTF-8 body, using the configured delivery key. The corresponding headers identify the workspace, action binding and signature version. Do not enable a destination for bound delivery until its receiver supports this protocol. The endpoint, TLS hostname, global address, dedicated login and existing two enable flags remain operator-controlled.

The offline reconciliation command `python -m artifact_dispatch --reconcile-receipt <file>` accepts a bounded JSON envelope containing exactly `receipt` and `signature`. Receipt version 1 contains `workspace_id`, `host`, `delivery_id`, `payload_digest`, `binding_digest` (null for a legacy delivery), `receipt_id`, `outcome` (applied or not_applied), and `observed_at_ms`. The signature is lowercase hex HMAC-SHA256 over ASCII `thinkframe-receipt-v1\n` plus the canonical receipt JSON (sorted keys, compact separators, ASCII escaping, canonical UUID strings, integer milliseconds). Mount a distinct receiver trust key via `THINKFRAME_RECEIPT_KEY_FILE` in the isolated operator process, alongside the existing delivery connection/key configuration. The receiver trust key must differ from the outbound delivery key. The command performs no outbound HTTP call. Only a matching retained claim can be reconciled, and recording evidence never requeues the action. Independent receiver issuance, trust-key custody, migration acceptance, and protocol compatibility remain deployment prerequisites.

## Continuation after b16be3e — hosted objective plan integrity, budget and retained lineage

| Source commit | Scope                                                                                                                                                                                                                                                                                                                                                                                    |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 26ea709       | Concurrently contributed forward repair of the objective-bound external action approval and receipt migration (15000).                                                                                                                                                                                                                                                                   |
| 1598475       | Concurrently contributed same-role parallel one-use claim correction (14000).                                                                                                                                                                                                                                                                                                            |
| b16be3e       | Repair optional hosted plan digest and live-root scope, version new bounded manifests, reserve specialist and final output capacity, bind each consented child to deterministic lineage and retained independently released dependencies, reauthorize at dispatch, and add metadata-only objective recovery and explicit exact-group forget across Python, Next.js, SwiftUI and Compose. |

Prepared migration order: `20261214016000_hosted_plan_integrity.sql` follows 13000 and requires the existing released receipt and plan ledger contracts. `20261214017000_hosted_objective_lineage.sql` follows 16000 and uses existing objective_dispatches and durable_jobs, the source-checking dispatch marker, Gemini receipt projection and retained-run deletion RPC. Keep the plan ledger default-off. Drain incompatible workers, preserve original receipts and apply no migration outside the separate authorized workflow. Upgrade every child writer before enabling the new RPC; the legacy authenticated child submit grant is removed by 17000. Versioned new objective intake reserves at most three support calls (root included) and one final answer. There is no new provider, automatic retry, parallel hosted admission, quota relaxation or unapproved effect. The authoritative retained request records still expire under their existing policy; metadata-only recovery of surviving children cannot reconstruct an expired/deleted root or resume inference. Legacy unrecognized linked children block group forget until explicitly addressed. Broader effect adapters, independently controlled parallel hosted admission and aggregate cross-account/input budgets remain outstanding.

## Continuation after c12228c — independent hosted effect capacity and request consent

`20261214018000_hosted_effect_capacity.sql` prepares an independent, default-off policy managed only by `thinkframe_gemini_capacity_operator`. Five required scopes (provider, exact model, workspace, user and account) use operator-controlled outstanding-effect ceilings and an expiring revision; no account or model eligibility, free-only quota window, worker fence, verified receipt or existing single-flight restriction is replaced. A serialized policy-row lock checks the existing reservation ledger and counts claimed and ambiguous effects until independently resolved. Missing/expired policy or scope, absent/mismatched consent, exhausted capacity, or stale request evidence denies a new claim/effect when enforcement is enabled. Explicit submissions and consented turns/children/context/reroutes bind the actual queued model, credential, payload digest, identity, workspace, lineage and output ceiling inside the submission transaction; pre-existing unbound work cannot acquire consent retroactively. Caller-scoped status includes no cross-tenant counts or credentials, and cannot authorize execution. The existing Go/gRPC Gemini command path carries the new read command without opening ingress.

The migration and compatible source must be accepted before the independent gate can be enabled. No operator login or policy was configured and no actual parallel hosted work is authorized. Legacy unbound requests remain subject to the old serial admission and cannot dispatch through an enforced gate. Use a separate dedicated operator login, verify its privileges, set a fresh expected revision and explicit confirmation in `private.configure_gemini_effect_capacity`, and supply the exact five scope types with integer ceilings and an expiry within 24 hours. Independently issued quota, cost, provider and receipt evidence is still mandatory. Do not enable enforcement on a hosted environment during this continuation. No apply or runtime verification performed.

## Continuation after 412fd0d — consent boundary and sibling admission

| Commit  | Source and operational conditions                                                                                                                                                                                                                                                                              |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2f3604e | Dispatch consent and four independent quota scopes are now checked even when operator effect-capacity policy is disabled. The final effect barrier rechecks consent and capacity; unbound pre-migration Gemini requests cannot dispatch. Legacy direct Gemini write RPCs are revoked.                          |
| b17d68e | Removes legacy unconsented Gemini submission and reroute RPCs from the private core allowlist. Read-only thread pagination remains available through a restricted wrapper.                                                                                                                                     |
| 412fd0d | Adds a default-off, operator-only two-sibling admission policy. A same-transaction batch binds both child payload hashes, separate consent digests, policy and capacity revisions, root budget reservations and durable sibling lineage. Normal chat and objective submissions retain one-in-flight admission. |
| source  | The objective reader checks deterministic child IDs before offering a parallel batch. If an earlier single-child advance already exists, it returns only the remaining single task; it never repeats an already-created sibling batch.                                                                         |

No operator policy was enabled, no migration was applied, and no hosted request was dispatched. Parallel sibling admission remains unavailable unless the dedicated environment flag and operator policy are both explicitly configured after migration acceptance.

## Resume checkpoint · 2026-12-14

**Branch and progress.** Continued existing draft [PR #90](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/90) on `feat/thinkframe-autonomous-integration`, base `Develop`, from `df24a99259dd8c8076a4ea19274078ec1d54aef2`. Latest source commit in this increment: `c12228ce2e6513fa9024667d502e61312a846037`. Concurrent forward repairs 26ea709 and 1598475 were retained without overwriting either. Earlier source and migration work remains in this register and [CONTINUATION_FILES.md](CONTINUATION_FILES.md).

- [x] Restore the ORCID cursor implementation and 20261214012000 migration in the active branch tree.
- [x] Implement the concrete AAI-06 task-bound local Rust grant, dispatch boundary, activity binding and revocation across Python, SQL, web and native clients.
- [x] Extend the artifact approval ledger to retained local objective/task exports with explicit distinct administrator approval and author consent, exact action binding, dispatch fencing and offline authenticated receiver receipts. No new arbitrary external action capability has been enabled.
- [x] Prepare hosted plan integrity, output reservation, receipt-gated dispatch lineage, retained metadata recovery and exact settled-group deletion for AAI-04/07, preserving the single-flight hosted admission and explicit consent. Keep the optional plan flag off until acceptance.
- [x] Prepare an independent expiring hosted effect-capacity policy, exact submit consent, atomic quota-claim and fenced pre-effect checks, and scoped capacity readers. Keep the policy inactive and single-flight admission unchanged until accepted.
- [ ] **Next implementation unit — AAI-08 model/tool interleaving.** Extend the existing bounded local objective DAG so a user can explicitly authorize multiple pure Rust tool nodes at specific task IDs and interleave them with dependent model nodes. Replace the current one-tool-per-objective grant shape with append-only per-node grants and one-use invocation receipts, preserving actor/workspace/objective/task/action/payload binding, worker fencing, revocation, result validation, and no agent self-authorization. Keep external effects on the separate administrator-plus-author approval path; do not add network tools or ambiguous replay.

- [ ] Continue the remaining roadmap and AAI requirements, including broader external action adapters, shared root budget accounting, distributed delegation and independent hosted concurrency controls, adaptive workflows, media and hybrid routing, integrations, enterprise, native parity and infrastructure.

**Implementation-only boundary.** No tests, formatting, lint, type checks, builds, manual CI inspection or workflow dispatch were run. No passing result or independent acceptance is claimed. All migrations prepared in this continuation remain unapplied. No merge, deployment, hosted data change, paid inference, payment or infrastructure provisioning was performed. External activation remains gated by disposable-database migration acceptance, approved credentials, zero-cost provider evidence, platform SDK builds/signing, receiver protocol compatibility and operator-approved infrastructure.

## Resume checkpoint · AAI-06/08 explicit graphs · 2026-12-14

Source head `2696b548b31868c24a3b68eeb8d8a2bd8ed1d11e` on existing PR #90. Explicit human-authored local model/tool graphs now have up to three prerequisite nodes plus synthesis, per-task one-use pure-tool permissions over the original input, fenced dispatch and durable receipt recovery, and individual revocation in Next.js, Python web, SwiftUI and Compose. Migration 20261214021000 is prepared only; acceptance and broader external effects remain open. Commits 73c40f1, b7ea4d1, cf216bc, 9170781 and 2696b54 retained. Client source integration is recorded separately from acceptance; migration and runtime behavior remain unverified. Native and Python web use a reviewed bounded JSON graph, while Next exposes node controls. Existing adaptive execution and single-flight hosted defaults remain intact.

**Next implementation unit:** AAI-06 general external-action adapters: inspect the existing objective-bound artifact approval and delivery ledger, then extend supported explicitly configured action types only where a concrete adapter and independently authenticated receipt contract exist. Preserve separate admin/author decisions, exact action/payload binding and no ambiguous replay. Next address shared root budget, distributed delegation, hosted recovery, adaptive workflows, media/hybrid routing, integrations, enterprise, native and infrastructure gaps. No tests, builds, manual CI, merge, deployment or hosted migration application performed.

## Resume checkpoint · AAI-06 fixed external effects · 2026-12-14

Source head `04e1e98c1912058d156020103d01ca97d6247ad6` on existing PR #90. Two opt-in external effects (create work item and publish private review notice) extend the existing objective-bound artifact ledger, with fixed receiver paths, an expiring operator registration revision, exact saved payload, independent administrator/author decisions, a one-use dispatch claim, separate receiver authentication, and no ambiguous replay. Next.js, Python web, SwiftUI and Compose expose action selection and review. An isolated reference receiver commits the actual work-item/inbox record with its receipt; no third-party account or public notification is enabled. Migration 20261214022000 is prepared only. Commits 500bff6, d0774a5, ccf6416 and 04e1e98. The old artifact adapter remains the default, and its claim excludes all new action types. New effects require an independently authenticated receipt; an HTTP success alone cannot confirm them. Existing ambiguous rows remain non-replayable. The original 15000 objective-pair insertion is corrected by a forward migration, not by rewriting history. The new work-item and notice types were chosen as bounded receiver-side records, not arbitrary third-party API access. See [receiver protocol](../architecture/EXTERNAL_ACTION_RECEIVERS.md).

**Next implementation unit — AAI-04/07 shared root budget accounting:** inspect hosted objective root/child reservation and verified usage ledgers; extend a shared input/output budget across root and every child, count ambiguous reservations conservatively, and permit only independently evidenced releases. Keep the existing single-flight default, separate consent and capacity checks. Continue distributed hierarchical delegation, durable recovery, adaptive workflows, media/hybrid, integrations, enterprise, native and infrastructure gaps. No tests, builds, manual CI, merge, deployment, production changes, paid activation or migration application performed. Independent receiver configuration, migration acceptance and actual operating evidence remain external gates.

### Shared hosted accounting continuation · 2026-12-14

Source 38e5bf4 and 0c82601, plus this documentation checkpoint's small corrections. Shared hosted input and total-token ceilings are anchored to the original root reservation and the existing bounded call count. Claim and fenced dispatch charge all unsettled reservations at their full bounds; only matching independent zero-cost receipts release unused capacity. Clients expose charged, verified and unsettled usage; a blocked budget prevents new dispatch. A pair that exceeds the budget can fall back to an individually affordable child with its own consent. The accounting anchor derives from the original model profile bound and fixed maximum call count, not a new user-supplied cap. Existing output budgets, consent, single-flight defaults and capacity gates remain independent. Migration 20261214023000 is prepared only. No verification or operational changes performed.

**Next implementation unit — AAI-05/07 distributed hierarchy and retention-aware recovery:** inspect the retained hosted plan and local distributed-worker hierarchy for the remaining bounded dependent delegation paths, preserving exact root/task consent, worker fences, independently released evidence and the existing root limits. Extend recovery using explicitly authorized retained evidence rather than replaying an expired root. Then continue remaining roadmap requirements. No tests, builds, lint, format, manual CI, merge, deployment, hosted migration, production changes or paid activation.

### Distributed mixed graphs and retained recovery continuation · 2026-12-14

Source cb8d6674689bd46502e841398ec14bd483777302, 572a70c8a95491d20b658a219fef51653b1d4c9f, and 2ff2dc8169b0645fa58b9cea8673b00fefc2b623. Explicit mixed graphs can now send only saved model assignments to the existing opt-in distributed specialist workers, preserving the root fence, role/dependency checks and per-node output ceilings. Tool grants stay on the coordinator. Combined receipt recovery does not advance the wave revision until model adoption and tool observation finish. Separately retained, independently released hosted answers can be selected from the objective recovery view for a new local team run, with exact excerpt/receipt preview and fresh digest-bound consent. Source rows are locked and rechecked at local enqueue. No expired root is reconstructed, no hosted request is replayed, and the separate local copy has independent retention. Next.js, Python web, SwiftUI and Compose expose the copy workflow. The new copy is explicitly selected by the caller, not automatically recovered. Migration 20261214024000 and 20261214025000 are prepared only. No tests, builds, lint, formatting checks, manual CI, merge, deployment, migration, production writes or paid activation.

**Next implementation unit — AAI-03/05/07 hosted hierarchy:** close remaining bounded hierarchy and independent hosted concurrency gaps within existing root reservations and separately consented child dispatch. Preserve historical replay manifests, one-in-flight defaults, revocation/receipt checks and independent per-scope capacity. Continue adaptive workflow, media/hybrid, integration/marketplace, enterprise/native and infrastructure source gaps; no operational activation.

### Independent sibling headroom continuation · 2026-12-14

Source `3b1007279662eb5b2cc1630fe1882e44f8825371` and `f9d1a53861b76cf2a0b2a067ce605a5a99e98bf8`. Optional two-sibling admission now checks actual headroom across the five independent scopes, including queued/running work and unresolved claims without double-counting request IDs. It rechecks under the serialized policy write in the same enqueue transaction; later claims still independently enforce quota, consent, lease and budget. Ordinary single-flight admission remains unchanged. The earlier prepared 20000 migration had an incomplete dollar quote; corrected that source without dropping any migration. New migration 26000 prepared only. No tests, builds, lint, manual CI, merge, deployment, hosted migration, production writes or paid activation.

**Next implementation unit — adaptive workflow scheduling:** inspect existing typed conditional branches and durable local objective handoffs. Add a bounded, explicitly consented outcome-aware policy using existing workflow jobs and source receipts, without adding model-controlled authorization. Then continue media/hybrid GPU, integrations, enterprise, native and infrastructure.

### Scheduled outcome conditions continuation · 2026-12-14

Source `8ed4138a3315e4f9a9a76bd82586b9b26b9383af`. Scheduled branches support a human-authored complete/partial condition on the primary retained local objective. The worker uses durable finish reason and incomplete-task metadata, not model-written instructions; an unmet condition records condition_skipped without creating work. Existing join, eight-node, authorization, retention, quota and cancellation bounds remain. The Next editor and JSON-based Python and native review surfaces carry the condition. Migration 27000 prepared only. No tests, builds, lint, manual CI, merge, deployment, hosted migration, production writes or paid activation.

**Next implementation unit — media and governed hybrid routing:** inspect existing private media and device admission contracts; implement the next bounded local capability and preserve explicit consent and registered model/device identity. Then continue integration, enterprise, native and infrastructure source gaps.

### Private media formats and immutable hosted ceilings · 2026-12-14

Source 7f7d14ac61a70bc9e3a0a80e780e54ed206fe32b, 15a358aea0a968c97b768750910919c893b49e8e and 6a4bff841f42fc1a775535e6101447c8251207e5. Private media now accepts BMP, AIFF PCM and compatible ISO-BMFF MOV, using the original private slot, actor/workspace, storage-version and backup boundaries. Web and native editors can produce PNG from supported BMP/MOV decoders; AIFF is available for private upload/download and speech recognition, not the existing WAV clip editor. Offline speech accepts uncompressed 8/16/24/32-bit PCM WAV or AIFF, mono/stereo, 8–48 kHz, 0.25–20 seconds and at most 4 MiB. The original bounded speech job, source checks, consent, cancel, erase and retention remain. Optional caller-selected aggregate hosted input and total-token ceilings are now bound to the immutable root manifest, preflighted against current token evidence and independently enforced by the existing shared-budget claim and dispatch barriers. These caps only narrow the original envelope; unresolved charges remain conservative, and local recovery is separately authorized. Next.js, Python web, SwiftUI and Compose expose the limits for new objectives. Older root manifests remain unchanged. Prepared migrations 28000/29000, not applied. Existing one-in-flight and independent zero-cost receipt rules preserved. No tests, builds, lint, manual CI, merges, deployments, hosted migrations, production changes or paid activation.

**Next implementation unit — Phase 17 durable registered local model identity and resource admission:** inspect the existing local run lease/context, model registry, model server and shared GPU lock; persist and enforce exact approved artifact/device route across admission and every worker dispatch, retaining legacy and pre-dispatch recovery boundaries. Continue remaining Phase 16 media generation and strict-free eligibility without inventing supported provider capabilities, then integrations, enterprise, native and infrastructure.

### Registered local device routes · 2026-12-14

Source `45b10439627c38ff10e358d19d54a75ef80efb0d` and `bd569a43bea3cda400a1b9af08ffc3b3c95d42ee`. Durable local workers now persist the registered artifact digest, immutable inventory digest and revision, engine, exact CPU/CUDA identity and profile output limit before first inference. A resumed objective must use the identical route; specialist reservation is restricted to the matching deployment and dispatch rechecks the root lease, exact specialist claim, live context and registered listener after waiting for capacity. Historical unbound work cannot be represented as a newly registered route. The registered llama.cpp/Transformers aliases encode device and artifact identity; registered CUDA additionally requires the same host GPU lease file and the approved physical UUID. The existing CPU service and explicitly unregistered legacy mode remain available. This is process admission, not hard VRAM partitioning. Local direct streams pin the route across planning and synthesis. Web, Python web and native saved-run views expose the bound identity. Upgrade registry-enabled listeners, readers and workers together; in-flight old registered work must drain before upgrade. This does not enable additional hosted calls, parallel arbitrary model selection or automatic context transfer. Migrations 30000/31000 prepared only; no testing, builds, lint, manual CI, merge, deployment, hosted migration, production changes or paid-service activation.

**Next implementation unit — Phase 16 durable private local media generation:** inspect existing procedural studio rendering and media storage/version/speech job paths. Extend a real bounded supported offline generation capability with durable cancellation, result retention and scoped artifact delivery; keep unverified hosted media unavailable. Continue governed capability selection, training promotion/rollback and the remaining roadmap requirements.

### Private background rendering and registered claim continuation · 2026-12-14

Source `c370ee4b42261b84d257695c958c32aa5ab42eff`, `da8d9ff28cbd8e5ed8fc114f81b5ba57c861e9f1`, `c605cceb97f41826135f88db6b5c914cad6d267a`, `846a398fb53fcc9157d730f7995d0a6e1a62b5c4`, and `9201899cbc6d17a84b648cdd966ca95ec09b917a`. Reviewed local procedural graphics and melodies now have a dedicated private durable render operation on the existing workflow queue and Rust sandbox. The bounded renderer creates 128×128 indexed BMP or up to two seconds of 8-bit 8 kHz PCM WAV. Each submission requires explicit consent; the exact immutable design, actor/workspace, cancellation, fenced pure checkpoint recovery and private digest-validated artifact receipt are preserved. History omits artifact bytes, exact read allows export, erase removes design and result and the worker cleans expired records after 24 hours. Next, Python web, SwiftUI and Compose expose JSON design presets, submit, refresh, cancel, erase and download. Exported copies may be independently uploaded using existing private media. This is deterministic local generation, not neural image/audio/video synthesis or a hosted media adapter. Registered local durable workers now inspect the pinned inventory and ready listener before claiming. The existing shared lease transition filters by approved workspace, output capacity, retained exact model/device route and first-attempt eligibility. It binds the registered route atomically with the claim; legacy workers cannot take already registered jobs. No new queue or hosted transfer is introduced. An offline operator utility prepares promotion and rollback handoffs for two approved Transformers bundles, verifies both model and registry manifests, requires digest-pinned exact transition approval, restricts the device and grants, and writes a new private selection.env plus a final receipt with activated:false. It does not activate, restart, train, download or overwrite artifacts. Migrations 32000 and 33000 prepared only. Enable rendering only with the existing local-database, media storage, workflow and Rust-tool deployment flags and compatible workers. Drain old registered workers before applying the claim upgrade. No hosted generation is activated or represented as supported without independent strict-free model, credential, quota and receipt evidence. No test, build, lint, manual CI, merge, deployment, hosted migration, production write or paid activation was performed.

**Next implementation unit — Phase 17 capability-aware hybrid route preview:** reuse caller-scoped local status and pinned deployment inventory plus existing governed hosted Gemini availability and token/quota evidence. Produce a non-executing capability/consent route decision for text, supported local procedural media and local speech, deny unverified hosted media, and expose the same explicit decision in Next, Python web, SwiftUI and Compose. Preserve separate local/hosted execution and new exact context-transfer consent; never treat a preview as a dispatch grant. Then continue Phase 18 integration and marketplace, Phase 19 enterprise and billing source work, remaining native/adaptive/workflow gaps and infrastructure. Do not change verification counts or mark all phases complete.

## Route and media checkpoint

Continued #90 from `94d7fa452783c52760af50398384aca08e6496e6`. GitHub confirmed source through `911895f34deff31563aca43a8067b7f5397718c4` on the integration branch. The [file ledger](CONTINUATION_FILES.md) and [compute contract](../architecture/COMPUTE_ROUTING.md) record affected paths, dependencies and activation order.

- [x] Route preview, actor-bound admission, retained handoffs and history in `4696705`, with web and native clients in `b4422bd`.
- [x] Private offline neural generation, media receipts and role policy in `daa1ca5`, with client access in `ec49f8c`.
- [x] Worker availability and device slots in `df34066`, live Gemini readiness and transaction-scoped source reauthorization in `6de303a`, Terraform and operator visibility in `911895f`.
- [ ] Carry mixed local and Gemini tasks under a single durable root with child-level transfer review and aggregate accounting. The current two-way transfer creates a separate explicitly authorized root.
- [ ] Complete additional vision and video understanding, native editing and parity, remaining integration and marketplace lifecycle, commercial records, governance and infrastructure gaps in the roadmap.

Implementation criteria include exact source and device binding, separate hosted consent, fail-closed dispatch and stale-worker publication refusal. Migrations 20261214034000 through 20261214037000 are prepared only. The owner excluded development validation. Runtime acceptance, independent evidence, approved weights and hardware, issuer and infrastructure configuration, platform builds, signing and production release remain pending. No hosted changes or payment activation.

Next source unit is workspace subscription, entitlement and invoice lifecycle beyond the existing reporting and internal estimates. Reuse the workspace statement, administration and governance routes. Preserve historical estimates and leave charging disabled.

## Shared route checkpoint

GitHub confirmed PR #90 through `343e95b70b9eeb695e7b67bb295d9cc9f8091139` on the existing integration branch. [Changed files by commit](CONTINUATION_FILES.md) include the following source increments.

- [x] `97d9870`, `2190780` add owner-reviewed internal billing on the existing statement and seat quote system. Use 20261214038000 after the reporting and quote migrations. The Compose billing overlay requires Python usage reads and both statement and billing write gates in the application and database. Entitlement is limited to internal invoicing. Legal tax rules, real charges and payment activation are excluded.
- [x] `3bf3f1d`, `ec88c53`, `42d2448` add searchable workspace template maintenance after the library migration via 20261214039000. Installations pin reviewed content. Updates and uninstall protect edited copies. Copies receive no credentials or execution authority.
- [x] `8c73b09` isolates Office parsing and supports bounded mixed PDF pages and opt-in embedded PNG OCR. Requires the parser service and configured OCR. Unsupported active content remains excluded.
- [x] `6cb16a2` prepares 20261214040000 and the offline replay path below.
- [x] `f6014d0`, `343e95b` add 20261214041000 after route decisions, readiness and budget repair. Reviewed local and hosted legs share a root, immutable allocations, revision fencing and reauthorization of retained predecessors. Roll out the API and clients with the new RPC signature.
- [ ] Next extend `apps/core-api/neural_media.py`, the private media worker and `services/model-training/neural.py` with bounded image and video understanding. Bind source identity, digest, retention, model and device at claim and publish. Keep unsupported deployments undiscoverable.
- [ ] Further cross-engine planning, cancellation across route branches, hosted scheduling, broader connectors, native parity, governance and infrastructure items remain in the roadmap.

### Migration replay prerequisite

PR #92 repairs the truncated expressions in 20261214028000 and 20261214029000 under their original filenames. On this branch, use the migrations in order, including 20261214040000 and 20261214042000. Leave versions already recorded in place. The historical staging instructions below refer to earlier source revisions.

For offline staging, `scripts/stage_migrations.py` copies both reviewed repairs unchanged. It substitutes the corresponding forward repair only for each known damaged blob and rejects unknown content. Staging copies files without applying migrations.

Runtime acceptance is pending. No validation commands were executed. External activation still requires approved identities, provider evidence and receipts, models, hardware, secrets and platform tooling. Production deployment is pending.

## Private vision checkpoint

GitHub confirmed `e7badf8c8f7755dadeb2dd3e3f6d9d825fd76f05` on draft PR #90. See the [file ledger](CONTINUATION_FILES.md) and [offline staging requirement](#migration-replay-prerequisite).

- [x] `43f2c30` adds 20261214042000 after the original private media and speech functions. The original broken versions required offline staging for first replay.
- [x] `1cdc38c` and `0aa21ad` add 20261214043000, offline BLIP inference, and private source and export controls. Requires private storage, neural jobs, capacity and current versions. Source deletion suppresses future reads of derived answers. Reuse the neural retention and receipt lifecycle.
- [x] `9816a93` adds 20261214044000 after shared routes and objective control. Stop seals a route tree and requests cancellation across local and Gemini branches. It leaves effects in flight subject to reconciliation.
- [x] `e7badf8` binds optional local Terraform CPU/CUDA placements and training device identity. Requires approved existing hardware, licenses, matching images, shared leases and a compatible NVIDIA runtime.
- [ ] Next extend `private.compute_allocations` with lease occupancy accounting across replacement fences and expose the resulting summary on the workspace capacity timeline and clients. Continue outstanding roadmap and mixed placement work.

No automated verification, hosted writes, GPU provisioning, model downloads or deployment. Runtime acceptance, external activation and production release remain pending.

## Workflow and capacity checkpoint

GitHub confirmed `7f2fbae06e6b3ce19e6c0606e0483498d6f2851b` on PR #90. See [file changes](CONTINUATION_FILES.md) and [replay prerequisite](#migration-replay-prerequisite).

- [x] `1c708ec` adds 20261214045000 after compute capacity and the existing timeline. New leases retain a separate interval per fence. Administrators receive month-to-date counts and reserved milliseconds. Earlier or purged claims cannot be reconstructed.
- [x] `7f2fbae` adds 20261214046000 after route stop and schedule receipts. It exposes a reviewed transfer from a recent successful occurrence. An optional 0–180 second delay fits the existing per-call consent deadline. No local schedule grants hosted access. Unattended hosted recurrence would need separate authorization within provider policy.
- [ ] Next extend the native Tauri launcher in `native/desktop/src-tauri/src/main.rs` and `native/desktop/src` with independent Rust-owned Supabase sessions and workspace controls, reviewed routes and active jobs. Preserve the remote webview isolation. Continue the remaining roadmap and cross-engine planning gaps.

Runtime acceptance remains pending. No development verification commands, external activation, hosted writes or deployment.

## Desktop bridge checkpoint

GitHub confirmed PR #90 through `3c3228ab5127e90ca9dc218a0dbdd07b5c1ffed2`. [Changed files](CONTINUATION_FILES.md) and [native configuration](../../native/README.md#desktop-native-workspace) record deployment dependencies. The [first replay prerequisite](#migration-replay-prerequisite) still applies. No further migration in this unit.

- [x] `e12a743` adds launcher-only Rust sessions, opt-in platform vault rotation and a bounded, fixed-origin API bridge.
- [x] `80d98fb` adds desktop workspace switching, direct route review, run history, local chat, knowledge, approval actions, grant revocation, workflow, studio, marketplace and neural media controls.
- [x] `3c3228a` adds schedule review and controls, connected profile metadata, administrator settings and optional foreground activity monitoring.
- [ ] Continue native parity with exact hosted child review, stream recovery, richer file handling and membership controls. Shared browser surfaces still handle advanced operations. Then continue the remaining roadmap and distributed assignment gaps.

No platform build, automated verification, signing, hosted data changes or deployment performed. Runtime acceptance and activation remain pending.

## Reviewed conversation checkpoint

GitHub confirmed draft PR #90 at `f03baca` (see [commit and file ledger](CONTINUATION_FILES.md)). Preserve the [first replay prerequisite](#migration-replay-prerequisite). Stage 20261214047000 after 46000. It uses existing conversation IDs, consent functions, connection binding, route inventory and pre-effect guards from 18000, 34000 and 37000. Deploy the API and worker together before clients.

- [x] `dce16c1` and `ad9c38d` add scoped live desktop activity, hosted objective advancement, independent child approval and native workspace role management.
- [x] `a19c030` adds caller-specific reviewed turn commands. Current source, credential, model evidence, prompt and output limits are rechecked before queuing. Dispatch rechecks the retained source and revision. Existing legacy submissions remain available for compatibility.
- [x] `f4c0495`, `4d306cf` and `f03baca` integrate exact turn review across both web clients, Apple, Android and desktop. The desktop client includes thread search, edits, continuation, pinning, archive, removal, released comparisons and reviewed rerouting.
- [ ] Next address model-specific context publication in local_inference.py and hybrid_routes.py. Preserve existing registered route identity, admission, local-only access and live worker fencing. Cross-engine automation beyond individual approvals and native parity remain open.

Implementation only. No validation commands, database changes, platform acceptance, activation or deployment.

## Model lifecycle and synthesis checkpoint

GitHub confirmed PR #90 at `5449a963746388e959fb25cf1f7cc39a2efe37bf`. The [file ledger](CONTINUATION_FILES.md) records individual changes. The [offline first replay prerequisite](#migration-replay-prerequisite) still applies.

- [x] `948d8c5` prepares 20261214048000 to remove a PL/pgSQL row alias conflict in 20000 without changing the capacity policy.
- [x] `d273645` and `0320f6e` prepare 49000 after 48000, extending registered listener observations, route consent and lease checks. Roll out the listener and registered worker together. Missing context information blocks new registered routes.
- [x] `f379bb6` and `cac3d71` prepare 50000 after 49000. Local synthesis can include up to three released sibling legs in addition to the selected branch. The API shares the excerpt budget. PostgreSQL checks the ordered set and digests, inherited source retention and root status. Both web clients and all three native clients offer explicit preview.
- [x] `5449a96` adds a disconnected registry handoff for reviewed local model registration, restrictions and retirement. Activation and drain remain operator-controlled.
- [ ] Next extend bounded private media transformations through the private job and receipt path. Continue adaptive placement, safe fallback, enterprise controls, specialist scheduling, native parity and the remaining roadmap. Live model and hardware availability, credential activation and signed external evidence are separate.

No validation commands or hosted migrations run. Acceptance, activation and deployment pending.

## Private processing checkpoint

GitHub confirmed PR #90 at `d1f0d198b2e456ba61bb594e164a120bad2afcd8`. See the [file ledger](CONTINUATION_FILES.md), [first replay prerequisite](#migration-replay-prerequisite) and [processing limits](../architecture/COMPUTE_ROUTING.md#private-file-processing).

- [x] `473eb3b` adds fixed offline transformations and Stable Diffusion image editing. Prepare 20261214051000 after 50000 for the broader private file selection and source lock. `c896eef` makes accepted input types and operations available to the five clients.
- [x] `634a518` prepares 52000 after 51000 and adds private input digests and authorized full-text search. `d1f0d19` completes mobile search and adds desktop text, PNG and WAV review. Deploy the updated worker and API together. Receipts issued before migration have no newly attested input digest.
- [ ] Continue the operational exporter in apps/core-api/worker_observability.py and ops_dashboard.py for queue and accelerator lease visibility. Continue caption handling, richer adaptive placement, governance and the remaining parity gaps. Desktop video export is available. Inline Tauri video playback remains open.

No validation commands or hosted migrations run. Runtime acceptance pending. Activation requires local Storage and media workers, an approved immutable processor or model registry and hardware within the selected limits. No deployment, hosted generation or paid service activation.

## Operator alert integration checkpoint · 2026-12-14

The existing private operator dashboard now derives severity-bearing alert state from the authenticated aggregate worker-pressure samples without adding another monitoring service. Queue age is a warning from 60 seconds and critical from 300 seconds; expired work and uncertain provider effects are critical. Local specialist backlog without an active specialist and queued local work without a fresh registered CPU/GPU listener are surfaced with concrete operator actions. A Gemini claim with no active handler and stale worker polling is surfaced for investigation. Missing exporters remain unavailable and preserve existing alerts rather than being interpreted as zero or recovery.

Alert transitions are deduplicated by service/reason, severity changes are retained, the in-memory transition history remains bounded to 64 entries, and local journal delivery is rate-limited per alert to one event per five minutes (clear transitions are immediate). The authenticated /internal/alerts projection now includes severity and the next operator action. The dashboard labels CPU/GPU leases as reservations and occupied devices; it does not claim measured hardware utilization or infer total physical capacity.

**Remaining telemetry boundary:** migration 20261214053000 exposes queue pressure, active lease/device counts, registered route counts, specialist counts and Gemini claimed/ambiguous reservation counts. It does not expose credential revision readiness, independent provider eligibility, four quota-window headroom or measured hardware utilization. Those remain explicitly unavailable from this dashboard; worker liveness is not provider readiness. No external notification destination is configured. Runtime acceptance and deployment remain pending; no hosted migration or production change was performed.

## Desktop private video playback continuation · 2026-12-14

The Tauri workspace now renders a verified private MP4 result in an inline native HTML video control after the existing receipt, byte-count and SHA-256 checks succeed. Playback uses a temporary object URL rather than embedding private media in a data URL. The player is controls-enabled, inline, bounded in display size and releases its object URL and media source when the result panel is closed or removed. This completes the previously recorded inline Tauri video playback source gap; runtime/platform acceptance remains pending.

## Resume checkpoint · 2026-12-14

Latest source parent confirmed before this checkpoint: `426439836c3bcf93182382beacb7eaad284f13a8` on `feat/thinkframe-autonomous-integration`, PR #90 targeting `Develop`.

The media increment is source-only. It adds the composite `video-understanding` route with exact BLIP and CPU speech identity, optional private SRT/WebVTT source binding, bounded frame sampling, local speech decoding, sampled visual evidence summary, independent caption provenance and expanded offline media formats. The optional speech socket is mounted read-only into the isolated neural generator. The local decoder package is pinned to `imageio-ffmpeg==0.5.1`. Forward migration `20261214054000_media_captions.sql` is prepared and has not been applied.

Preserve the existing operator alert lifecycle and Tauri receipt-verified inline MP4 playback. The media source increment does not complete the entire Phase 16 scope; additional neural image-to-image, audio enhancement/caption output, richer video summarization, lifecycle parity and runtime acceptance remain open. No tests, builds, manual CI, hosted migration, deployment, production data change, paid service or external infrastructure activation was performed.

**Exact next implementation task:** complete model-specific context publication in `apps/core-api/local_inference.py` and `apps/core-api/hybrid_routes.py`. Read the actual loaded context limit from the loaded model/runtime; bind it to the registered model ID, revision, artifact digest, device and generation profile; publish it to the planner and immutable objective manifest; apply it to planning, synthesis and streaming while preserving input/output reservations; reject stale route revisions; and reauthorize the exact context binding at worker dispatch. Expose unavailable context as unavailable, never a 4,096-token fallback, and synchronize the preview with Next.js, Python web, Tauri, SwiftUI and Compose. Keep preview non-executing and separate from dispatch authorization.

## Loaded-runtime context enforcement · source continuation

Reconciled the actual parent `6b6f32668d62c0e7753dac76504ade1d2cce5f8c`: 49000 exists, but the claimed 54000 media migration is absent from its tree. Do not treat the older media checkpoint as delivery evidence. The context runtime now reads llama.cpp per-slot loaded capacity from authenticated /props and model metadata; Transformers reports separately advertised, configured and loaded limits and counts the same approved chat template as generation. Both completion paths reserve exact input plus requested output before generation and recheck the runtime identity/profile. The planner receives the effective envelope, bounds specialist evidence and preserves the objective rather than silently shortening it. The existing 4,096-token platform ceiling is retained, not used as evidence of available capacity. No runtime validation performed. Next: persist the new complete profile through reviewed route admission, durable objective binding, specialist authorization and the five client projections.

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

## PR 92 replay and contract repairs

[PR #92](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/pull/92) targets `feat/thinkframe-autonomous-integration`. Status is **In Progress**. The implementation preserves migration identities and the current Python API. Acceptance requires disposable replay, lint, security assertions, pinned contract equality, confirmed deletion and both application checks.

### Migration audit

- The approval migration limits retries to the same independent reviewer and matching decision. Versions 16000, 23000 and 40000 group the existing conditional limits. Version 20000 restores the sibling policy delimiter.
- The 47 removed lines in 28000 included a broken expression and a duplicate WAV-only tail. The retained function handles WAV and AIFF, including the suffix anchor from 42000, object ownership, version, quota, cancellation and erasure.
- The 156 removed lines in 29000 included repeated snapshot fragments embedded in two unfinished patterns. The remaining function keeps the 23000 accounting loop, immutable anchors and receipt checks. Both caller limits can only reduce the envelope, as in 40000.
- Version 54001 requires the Gemini job and run. Ordinary chats with no objective evidence need no budget snapshot. Objective roots and children require the existing snapshot. Missing lineage, detached dispatches and missing budget evidence cannot authorize dispatch.

### CI baseline and acceptance

The original ten commits from `9f5191c` to `046faad` touched only eight SQL files. Both application jobs run `pnpm format && git diff --check`. The root Prettier command excludes `supabase/`. The reported drift (about 114 files) concerns unchanged inputs. The Python source and snapshot were also identical on those two revisions.

The scoped Gemini fixture submits requests 1 and 3 with authenticated consent from a confirmed synthetic owner and obtains a worker lease for each request. The claim trigger and final effect marker independently require the bound run, four original charges and applicable capacity limits. The initial knowledge page now skips the collection lookup when no documents are visible. Only confirmed forget actions reach the web deletion branch. The core maps each deletion explicitly to its caller-scoped RPC.

At `5557722`, [Database CI](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49291642777) passed all 476 pgTAP assertions and [Python Core](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49291642632) passed 904 tests including pinned schema equality. Both application jobs flagged the same 113 files. All were in the original SQL-only run.

PR #90 added media captions at 54000. The unpublished Gemini guard moves to 54001 to keep the two migrations distinct. Both caption source predicates now require an explicitly allowed MIME type. The pinned Python snapshot includes the new media contract.

### Application and database verification

Commit [d8dfef6](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/commit/d8dfef696ac9a5e032d962fd2135dc0e545dd35a) formats the 113 reported files with Prettier 3.6.2 and the pinned Tailwind plugin. Separate changes fix WebCodecs and navigation lint, Vitest resolution of Next's server marker, profile read selection and disabled integration views. Playwright selects the retained Supabase client only on the hosted Application CI loopback stack when no Python origin or explicit backend is configured. Production still defaults to Python.

At `ec50803`, [both application jobs](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49296018718) passed with 338 unit tests per architecture and 28 browser tests on x64. Existing conditions skipped 16 unit tests per architecture and four browser tests. [Python](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49296028567) passed 904 tests, [Go](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49296028424) passed and [database replay](https://github.com/Athithiyan-org-s/ThinkFrame-Agent/actions/runs/49296018401) passed 476 assertions.

The successful lint step still reported five errors. The follow-up groups JSON extraction before removing the step key and disambiguates the existing dispatch, lineage lookup, mixed-plan dependency and immutable budget comparison. The offline staging digest tracks the corrected aggregate-cap source. See PR #92 for checks on the latest revision.

## Exact loaded-tokenizer route preview · 2026-12-14

Source commits `741dc86f14f7c2209048e508d930540b8af69130` and `4992ed1444c3acd7e4e8dc3c646ceba4904e90b4`.

Registered route preview now uses the authenticated non-generative `/v1/chat/completions/input_tokens` endpoint with the exact reviewed user-message shape. It rechecks the exact active route and complete loaded `ContextProfile` before and after tokenization. Missing counts block eligibility; no UTF-8 byte estimate fallback is used. The exact count participates in the route decision digest and effective-context/output comparison. Existing migrations 49000 and 55000 remain authoritative; no migration was added. Existing clients already display context state and input/output/remaining capacity.

This closes route-preview byte estimation only. Later planner, knowledge, tool and specialist prompt compositions still require exact dispatch-time accounting. Broader adaptive graph expansion and cross-engine recovery remain open. No tests, builds, lint, type checks, manual CI inspection or validation were run.


## Exact local prompt accounting · 2026-12-14

Implementation commit `3645cd2d67e98cf1240ae602bab687e23d13a91f` adds exact local prompt measurement at the final serialized-message boundary. The loaded llama.cpp or Transformers listener's non-generative input-token endpoint measures the complete system/user message array using the same configured chat template as generation. The measurement includes a digest of the exact serialized completion payload, registered route, artifact/inventory revision, device identity and full loaded context profile. Dispatch repeats the count and rejects any changed payload, route or profile before generation. Planner, each model specialist, direct answer and final synthesis receive independent measurements; streamed synthesis is checked against the same measurement. Knowledge selection now measures the full composed prompt for each candidate excerpt and retains only excerpts that fit the actual loaded context; it does not use byte estimates as token counts. The route preview digest includes its exact input bound and explicitly labels that preview as objective-only, not a guarantee for later planner/evidence prompts.

Forward migration `20261214060000_local_prompt_token_reservations.sql` adds private, RLS-protected, immutable per-node input/output reservations over the existing local objective and route-root ledgers. Reservation admission is transactional, bound to actor/workspace, objective/root, worker/fence, route and context profile, and rejects changed retries. Reservations are conservative across interrupted attempts; no ambiguous generation is replayed or refunded. Existing 5,120 local-output route-tree ceiling remains authoritative; the additional local prompt ledger separately caps aggregate input and output. The migration is prepared only and has not been applied.

Changed source: `apps/core-api/local_inference.py`, `local_agent.py`, `local_run_worker.py`, `local_token_stream.py`, `local_api.py`, `hybrid_routes.py`, and the new migration. This is an implementation increment, not proof of runtime acceptance. The local durable reservation path is currently bound to registered local deployments; legacy unregistered paths still receive exact per-call tokenizer/context checks but do not receive the new durable per-objective reservation ledger. Distributed specialist replies are checked against the coordinator's measured prompt count, while a separate specialist-side durable reservation and exact digest handoff remain follow-up work. Tool nodes are non-model operations and do not reserve model tokens. Gemini retains its existing model-derived input upper-bound and quota reservation contract; exact provider tokenization of the final hosted wire payload is not claimed. All route previews remain non-executing. No tests, builds, formatting, lint, type checks, CI inspection, database replay, hosted migration, deployment or activation were performed. AAI-03/04/05/07/08/09 and Phases 08/10/12/13/17/20 remain in progress.

Next dependency-ready source work: propagate the same measured prompt digest and durable reservation contract into distributed specialist workers and all mixed-graph local nodes; add model-specific context transfer evidence to Gemini route previews and independently authorize each hosted child. Then continue graph recovery and media lifecycle gaps. Runtime acceptance remains separately pending.


## Durable per-node local prompt reservations and distributed specialists · 2026-12-14

Forward migration: `20261214061000_specialist_prompt_dispatch.sql`. This is source-only; it has not been applied.

The existing `private.local_prompt_reservations` and `private.local_prompt_budgets` ledger now owns the complete registered-local model-call lifecycle. Every local model call in a durable registered objective is measured with the loaded runtime tokenizer against the exact final chat-template payload and bound to its model route, artifact/inventory revision, device identity and loaded context profile. The worker reserves the exact input count and full output ceiling before dispatch, repeats measurement at the inference boundary, records dispatch before the generation request, and settles against the observed prompt/completion counts. A dispatched call with an uncertain outcome remains charged and cannot be replayed. A never-dispatched reservation can be reused only for the same immutable prompt and route binding. Aggregate per-run reservations are reconciled against the completed objective result; the existing root budget remains authoritative.

Distributed specialists now receive the complete serialized request and the coordinator's immutable prompt measurement as one handoff. The existing specialist task stores that measurement; the specialist worker independently measures the same request with its own loaded tokenizer and rejects any changed prompt digest, model/artifact, context profile, route or device binding. Its SQL admission is split into preflight and dispatch stages under the specialist claim and worker fence. Completion verifies the exact reserved input count and output ceiling before atomically settling the existing reservation and specialist result. A known pre-dispatch failure or replacement lease can safely return an unstarted specialist to pending without refunding its budget. Once dispatch is recorded, failure is uncertain and the task cannot be reassigned or replayed. No second execution ledger was introduced.

The existing local-run projection now exposes root input/output ceilings, reserved and remaining capacity, per-node reservation state, reserved token counts, actual output tokens, bounded attempt count and blocked reason without exposing prompt text or digests. Next.js, Python web, Tauri, SwiftUI and Jetpack Compose display this information in their existing local-run surfaces. The Go/gRPC gateway remains a transport for the Python-owned structured contract; it does not create another coordinator or ledger. Tool-only nodes do not reserve model tokens.

This path is fail-closed for durable team execution without a registered local model identity; ordinary direct local chat remains separate. The reviewed graph shape is still bounded and user-reviewed, not a completed arbitrary adaptive mixed DAG. Gemini still uses its existing conservative model-derived input bound and quota reservation; exact Gemini hosted-payload token counting is a separate unfinished requirement. The new migration is prepared only. Runtime behavior, migration replay, GPU availability and external acceptance remain unverified. No tests, builds, formatting, lint, type checks, CI inspection, database replay, hosted migration, deployment or activation were performed. Phases 08/10/12/13/17/20, AAI-03/04/05/07/08/09 and technology sprints S2/S5/S6/S7 remain in progress.

Next source unit: implement exact Gemini countTokens accounting for the final provider wire payload, retaining conservative upper-bound reservations where the provider cannot count the complete request shape; then extend the reviewed graph with dependency-ready adaptive scheduling and recovery without broadening node authorization.


## Gemini provider token counting increment · 2026-12-14

Source commits `c77f068baa737a6a09e86983d79038ebee2e73db`, `dab2921b0ecd3c5a6f81ae20f6859a80ead30168`, `4f5dcb706d6763a148d0d44e137372540b0317b3`, `a9c453acf047e57e0c5176d0940e6e29da5b3177` and `46cd00d4c8531b2ecda0a186f8ae319fa61a73e5` add a Gemini `models.countTokens` preflight for the exact final text-only GenerateContent body. The count request uses the selected model resource and wraps the same contents/systemInstruction/generationConfig request as `generateContentRequest`. The result is bound to a SHA-256 digest of the canonical final GenerateContent body and model identity, is exposed only as accounting evidence, and does not grant inference authorization. A count above the pre-reserved provider upper bound blocks dispatch. Authentication and rate-limit errors fail closed; unsupported request types, unavailable count endpoint and malformed responses retain the existing conservative provider upper-bound reservation and represent exact count as unavailable. The rehearsal transport now receives the same prepared request body that was counted, avoiding a second divergent serialization.

The currently supported exact-count shape is the existing text-only Gemini request generated by `prepare_text`. Image/audio/video and arbitrary tool/function-declaration request shapes are not represented by this adapter and remain conservatively bounded/unavailable; generationConfig fields not counted by the provider are not claimed to be exact prompt tokens. The live claimed-Gemini runtime also runs countTokens immediately before its stream dispatch and reauthorizes after counting. CountTokens is not an execution grant. Existing strict-free eligibility, quota reservation, credential claim, shared-budget, usage receipt and uncertainty rules remain authoritative. No new provider or paid fallback was added. No tests, builds, lint, formatting, type checks, CI inspection, DB replay, hosted migration, deployment or activation were performed. Runtime acceptance and provider behavior remain unverified.

Next dependency-ready source unit: propagate provider count evidence and exact request digest into the existing durable Gemini quota/reservation and objective receipt records, then complete coordinator-side local prompt settlement and arbitrary mixed-graph local-node lifecycle. Preserve conservative reservation for every unsupported Gemini request shape.


## Durable Gemini count evidence and coordinator local settlement · 2026-12-14

Source commits include `f6f240255f7ab8d69f0d163cfb3d912a0b3c7bf4`, `efe7fb0ffd7249adfc5e8386a80361aa1cfc194a`, `36959392e54ce293352375ba03e55f3c9ca2656c`, `8603cc11816545863bbac84ec01e3ebb55737ac4`, `1f48351de323fcd4f9f24dc88175ab271da0b103`, `a2caec4e10d11a3b57c2d4d0316c9a9488f979f3`, `77836d66e0dca57dae80f94db098161d9c242d54`, `f4f0485b891e03ec30badddebc3d201d6a23d714`, `eb213d5c3a86105d05b4d9d3af6dd076688cf233`, `c8ebf32084ff235de4648b5b75d890a5b27a0477` and `41ce0a9cd98ad62ddfc9e7d89dd1566ca216f8eb`. Forward migration `20261214062000_gemini_token_count_evidence.sql` adds immutable count-preflight evidence directly to the existing `public.ai_free_quota_reservations` rows; it does not create a second provider ledger. The service-only RPC binds evidence to the claimed quota reservation, durable worker/fence, actor, workspace, root, node, model, credential revision, model evidence revision and route digest. It stores request digest, count-response digest, method, timestamp, modality, coverage and exact count or an explicit unavailable status. Count evidence is persisted before the durable effect barrier and cannot authorize inference or settle a provider charge. The existing quota lifecycle continues to hold the provider request, actual usage and independent cost reconciliation. A forward wrapper records whether exact preflight input count matches provider-reported actual input usage; mismatches are explicitly surfaced while conservative settlement rules remain in force. The live Gemini worker now requires the evidence callback and moves the effect barrier after count preflight, preventing a count-only request from being recorded as inference dispatch.

The supported exact count remains the current text-only `prepare_text` GenerateContent request. Unsupported/failed count operations persist `unavailable` evidence and retain the model-derived conservative upper bound. Image, audio, video and arbitrary function-declaration payloads are not claimed to be exactly counted by this adapter. Provider-reported usage, count evidence and independently verified zero-cost evidence remain separate. No paid fallback or alternate provider was added.

The registered-local coordinator now invokes the existing SQL `dispatch_local_prompt_tokens`, `settle_local_prompt_tokens` and `mark_local_prompt_uncertain` lifecycle for non-distributed local model calls. Distributed specialist nodes continue using the same reservation and specialist preflight/dispatch/settlement row, avoiding double reservation. Coordinator recovery reads the existing `read_local_prompt_budget` projection before execution and reconciles again after completion, so retained reservations are not double-counted on resume and uncertain dispatched work remains charged. Local root totals are checked against actual successful usage without refunding unresolved reservations. Tool-only nodes remain outside model-token accounting.

Prepared migration only; no database replay or hosted migration was applied. No tests, builds, formatting, lint, type checks, browser checks, manual CI inspection, deployment or activation were performed. Runtime acceptance, provider API behavior, and external zero-cost evidence remain unverified. The reviewed objective graph is still bounded fan-out/fan-in, not arbitrary adaptive mixed DAG scheduling. Next source work is dependency-ready adaptive graph scheduling/recovery and the remaining Phase 16 media lifecycle, accelerator accounting, enterprise, connector/marketplace, native parity and infrastructure gaps. Phases 04–21, AAI-01–09 and the technology checklist remain in progress where source requirements are still open.


## Reviewed mixed-graph dependency scheduling · 2026-12-14

Prepared forward migration `20261214063000_adaptive_route_dependencies.sql` extends the existing `private.reviewable_graph` validator and `public.review_route_graph` projection without adding another queue or ledger. Reviewed graph plans can now express up to three bounded local/Gemini model nodes in topological order, with each non-final node having either no predecessor or one previously declared predecessor; the existing final local synthesis remains the bounded fan-in over all released nodes. A dependent node is not marked ready until its predecessor has a released, authorized source receipt. The returned node projection identifies the dependency and source job. Existing per-node consent, payload digest, model/route eligibility, quota, root-budget, worker lease and dispatch gates remain in the original route submission path. Parallel independent nodes remain possible under the existing single-flight/route capacity controls. The graph is still deliberately bounded: it does not yet support arbitrary multi-parent intermediate joins, conditional nodes, general Rust tool/knowledge/media nodes, automatic permission expansion or full adaptive reassignment after uncertain effects. Migration is prepared only; runtime acceptance and migration replay remain pending.


Graph refinement: migration `20261214063000_adaptive_route_dependencies.sql` now validates a topologically ordered bounded DAG in which each non-final node is independent or depends on one earlier node, and final synthesis depends on the graph's terminal nodes. This permits mixed sequential chains and independent branches while preserving exact released-source receipts. `route_siblings` resolves the actual terminal dependencies for fan-in rather than assuming all terminals share one parent. Intermediate multi-parent joins, conditional/tool/knowledge/media nodes and automatic uncertain-effect reassignment remain unsupported and must stay blocked rather than being silently dropped.


## Gemini credential and model-list verification · 2026-12-14

Forward migration `20261214066000_gemini_credential_verification.sql` adds a
revision-bound, one-use, 45-second verification claim to the existing private
Gemini owner-connection row. The dedicated `thinkframe_byok_writer` identity
can claim only a saved key belonging to the verified actor and active
workspace. The private Python core receives the Vault secret through that
claim, calls the fixed bounded Google Models API adapter, and verifies that
the exact configured model is listed with `generateContent` support. The
secret is not returned to Next.js or the browser, and only a successful claim
completion records `credential_verified_at` with a 24-hour expiry. Rotation,
disconnect, stale revisions, expired claims and concurrent verification are
fenced. Failure outcomes are sanitized and retain only a digest; no raw
provider response or key is persisted.

This is credential/model-list verification only. Google Models API listing
does not establish project Free Tier eligibility, account billing status,
model-specific free quota, data terms or a zero-cost entitlement. Those remain
separate operator evidence and existing strict-free gates. The operation does
not set `ai_free_accounts.enabled`, free-only/billing flags, model-free
evidence, quota or project billing attestations. It does not authorize
inference or add a paid fallback. The browser status explicitly continues to
say inference is disabled.

The migration is prepared only. No database replay, hosted migration, tests,
builds, lint, formatting, type checks, manual CI inspection, deployment or
activation was performed. Credential verification and project-level
free-tier evidence remain unverified until the local migration is applied and
the owner invokes the new Verify API key action.


## Continuation · adaptive graph operation parity and migration evidence · 2026-12-15

PR #90's current remote head is `960883022114dea4dbf22bb9ff9667cf1b82371d`. It is 64 commits ahead of the previously supplied `e82383acc7eaaba6ed1a12d354d519f2846a06b9` checkpoint and 96 commits ahead of `bf280224b434f05db0568f661a42fd1647701acb`. All intervening commits are preserved. PR #90 remains open on `feat/thinkframe-autonomous-integration` against `Develop`. PR #92 is merged and its migration reconciliation/staging work remains intact.

### Target-specific 66000 migration evidence

The connected Supabase project `AI Agent Project` reported `ACTIVE_HEALTHY`. Its read-only migration history contained 16 entries, ending at `20261202162929`, and contained neither recorded version/name for `20261214066000` nor `20261215000100`. The complete version/name listing and the target-specific safe mapping are in `MIGRATION_66000_RECONCILIATION.md`.

For this hosted target only, retain graph media at its original 66000 source identity and stage the unmodified Gemini credential-verification SQL at reserved 15000100 before graph operation migrations 15000200 and 15000300. Do not rename either original in the shared source directory: local/other database histories remain unknown. The offline staging utility is the authority for target-specific copies. No staging command, migration replay, schema validation or hosted migration was executed.

### Graph operation and worker capability integration

Source commits `5e597c87dc8a25941b37c135dc1f304352a4e1f1`, `4dd9a5737e82db2e57066287a6313e2e83c298b3`, `161a5b489819e4f0ccf55f09b2cda976c80bb317` and `0be5f5c060b3b41a7bad4c5ffa2704c0ccec9af7` decouple private neural-media and knowledge graph operation readiness from the Rust pure-tool feature flag. The durable workflow worker starts under the workflow feature flag. Knowledge nodes use the existing fenced SQL retrieval path; pure Rust tools check their own runtime immediately before execution and fail closed without retrying when disabled. No additional queue or retrieval engine was added.

The existing graph operation migrations `20261215000200_graph_operation_admission.sql` and `20261215000300_graph_dispatch_projection.sql` remain authoritative for exact review, source receipt binding, delayed admission, worker fencing, pending/uncertain projection and dispatch-time authorization.

### Five-surface graph media approval

The following source commits add the missing exact media-selection and approval flow:

- Next.js: `437f264ad5c9349dd8316ca802b541cb98961818`, `39f5993de6696d52d1f960506721d7a57847cda2`, `f1888d80f0ca9c082696fd9e2a6e4db70fa9e870`.
- Tauri: `d2aa472f736a6ed4c737ff6b2e90dac9a2dff9bf`.
- SwiftUI: `45045514dc68437748d8bf58097f09ee4d604f44`, `ab04c03717f876e956976dada8948867247aea96`.
- Jetpack Compose: `9a20e1add9ed96581dcab8d4161345b1c0dab095`, `8421952e954245bd9a323abae6d56448f35662a9`, `f4ecdfbb611c06adadbc2d008aef57bc70b1a172`.
- Python-rendered web: `6ae7493d3c127ed27d83ab5ac28515254b282d52`, `15ba842eed472b3e3f712529f2a26561ccbd6712`, `2ff141298d0b2e63c9cbe6cb112a9701886c89b7`.

Each surface now exposes current registered media deployments, eligible private source versions and optional caption sidecars, reuses the same request identity for selection re-preview, and requires explicit approval of the exact registered route, source/caption versions, parameters and graph dependencies. The Python web graph view now renders the complete bounded 15-node plan. Tool/knowledge graph review uses the current `strategy=graph` plus `operation_kind` response contract, and duplicate generic local-tool approvals are suppressed.

### Documentation and remaining scope

Source files changed include `apps/core-api/graph_routing.py`, `workflow_worker.py`, `workflow_runtime.py`, `web_ai.py`, `apps/web/src/components/app-shell/route-chooser.tsx`, `native/desktop/src/workspace.ts`, `native/apple/Sources/ObjectiveRouting.swift`, `native/android/app/src/main/java/com/thinkframe/mobile/ObjectiveRouting.kt`, and the graph continuation/migration reconciliation documents. The full changed-file register is updated in `CONTINUATION_FILES.md`.

This closes the graph media selection/approval source gap across all five surfaces; it does not close the broader autonomous platform. Exact node and specialist-branch cancellation are now integrated, but immutable adaptive plan revisions, automatic advancement of already-authorized graph nodes, alternative plan proposals and specialist reassignment, broader cross-engine uncertain-effect recovery, complete cross-engine resource-unit accounting, long-form media chunking, caption revision lifecycle, enterprise entitlements, connector/marketplace breadth and remaining native parity are still incomplete. Every hosted inference, tool, knowledge or media node retains its own exact authorization boundary.

No tests, builds, lint, formatting, type checks, browser validation, database validation, migration replay, manual CI inspection or CI triggering were performed. Existing automatic CI and safeguards were left intact. No hosted migration, production data change, model activation, paid inference, deployment, infrastructure provisioning or merge occurred. Runtime acceptance remains pending.


### Durable graph node and branch cancellation

Commits:
`c77d9936772f1cbd0fcd17e44289d58b4dc10a15`,
`e27c02efa81b8b8aea00a039db1041162dc971ee`,
`0bbec41649d4794030307dfda99ab7de97f64a3f`,
`47504170e0b6e4a2395807860099b885ab85e7a7`,
`1327c50c2f803be6aac512d94d57f4d3a7c0738e`,
`3ef558a4ea6b3efa504e0e638103d6addafe045e`,
`bf46c4979569f39fcdf70a953506d711e247765d`,
`85346cd58f45cc763ceeda225a8535e1c41e069c`,
`f09ed119f2b44619efe44bbd2ea22fb337ba09fb`,
`1ee1c18848bccd9c9a208d405ce6e8d3c56c6eaf`,
`749a0891f6b171a73a0ee1e6f3679625bf291abe`,
`ffd4914c4b7cb7d13308cd161ba9c7052d727a2a`,
`cf07ae3de3122f67e7a2dd0879946b9da41d9b24`,
`a4cb2eea628eac2d7817ba78297a8648cd6db5cf`,
`1f1e328f441cadfaf441d45db53374859e07e982`,
`d208434994fe34735aa3a5c907059e95f187a9b7`,
`c8f17894bb5ad0c99f617bda0e6045d018c3338b`,
`ebbc4458abec207cfe591d1b2a33d326c975512c`,
`17925821b3acaf628569258d93d43389cb646c2d`,
`0924289d199eea9c4126a828bc6e1331e5d6bf86`
 add the existing durable-job cancellation contract to graph nodes and branches.

The backend verifies the exact bound graph digest and actor/workspace, resolves the selected node and transitive descendants, then calls the existing `cancel_durable_job` RPC in reverse topological order. A specialist branch cancellation preserves the final `finish` synthesis node when it is not the selected node, allowing the graph projection to expose eligible released partial evidence. Explicit cancellation of `finish` remains possible. Running jobs receive cancellation requests; the durable worker and existing effect barrier determine terminal cancellation versus reconciliation-required state. No new queue or cancellation ledger was introduced.

Next.js, Python-rendered web, Tauri, SwiftUI and Jetpack Compose expose explicit confirmation for node and branch cancellation. Root cancellation continues through the existing `stop_route_tree` operation. This does not replace broader cross-engine uncertain-effect reconciliation or adaptive plan revision.


## Media capability discovery gate correction · 2026-12-15

The shared route capability projection in `apps/core-api/hybrid_routes.py` now reports registered neural-media capability independently of the workflow and Rust tool feature flags. The private media-storage switch and current registered deployment/capacity remain required. Procedural graphic and melody capabilities retain their workflow-worker and Rust-tool prerequisites. This aligns discovery with the already separate neural-media admission and worker path; it does not authorize execution or relax per-node review, workspace role, source, resource or dispatch-time checks. No schema migration was required.

This is a source implementation increment only. No tests, builds, lint, formatting, type checks, database validation, migration replay, manual CI inspection, CI triggering, deployment, hosted migration or activation was performed. Phase 16, AAI-08 and the mandatory stack remain in progress.


## Retained graph authorization clients · 2026-12-15

Source implementation continues from confirmed PR #90 head `611196c0732a79f7cd5a8dbc2c1abf015b3cd4e4`; that commit's Next.js controls, exact manual decision binding and Redis worker wakeup are preserved. Python compatibility forms, the Rust-owned Tauri API bridge, SwiftUI and Jetpack Compose now expose explicit per-node fixed-input pure-tool/knowledge authorization and revocation. Requests retain caller, workspace, root, node, exact graph digest and explicit consent. The API checks node-specific RPC receipts and returns a freshly read graph. Clients display server authorization/execution states and reject stale workspace/session responses. Manual tool/media approval keeps the original reviewed payload and operation decision.

Applicable scope: AAI-06/08/09, Phases 11/13/20; S5-02/S5-05 and S7-01/S7-02/S7-03/S7-04. Next.js remains the only product web frontend; Python-rendered forms remain an explicitly selected compatibility surface. The existing SQL authorization functions and durable controller are reused. No migration is added by this client unit.

Source behavior and remaining boundaries are recorded in [graph continuation](GRAPH_OPERATION_CONTINUATION.md). Automatic operation-specific media/local/Gemini advancement, cancellation of unadmitted authorized descendants, fair bounded controller scans, immutable adaptive revisions, resource accounting and broader phase/stack work remain incomplete. No phase or sprint is marked complete. Runtime acceptance, external activation and production deployment remain separate pending activities. No tests, validation builds, lint, formatting checks, type checks, browser/database validation, migration replay or manual CI inspection/triggering were performed.

Changed source:

- `apps/core-api/graph_routing.py`
- `apps/core-api/hybrid_routes.py`
- `apps/core-api/web_ai.py`
- `apps/web/src/components/app-shell/route-chooser.tsx`
- `native/desktop/src/workspace.ts`
- `native/apple/Sources/ObjectiveRouting.swift`
- `native/android/app/src/main/java/com/thinkframe/mobile/ObjectiveRouting.kt`

Next exact implementation unit: root-bound cancellation that closes unadmitted grants and fair controller polling; then independently typed media grants with source-byte integrity, registered runtime constraints and existing-worker admission. Preserve all historical SQL including both 66000 files, reserved staging version15000100 and migrations15000200–15000400.


## Atomic graph cancellation and fair continuation · 2026-12-15

The retained-client authorization unit is confirmed on PR #90 at `158cd67c422783c53103439e66d70afa788f45fc`. Its Git source tree is identical to preserved local checkpoint `92557caaf77dfd0c3390e2decdfadd7b9fcfc22b`; the local branch now follows the confirmed remote commit. Terminal push was unavailable, so the authenticated GitHub connector delivered that source with an expected-parent update. No CI was inspected.

Prepared forward migration `20261215000500_graph_control_lifecycle.sql` adds append-only root-scoped cancellation entries. A single authenticated transaction locks the current graph, closes selected grants, records unadmitted nodes and requests existing job cancellation in reverse dependency order. Specialist-branch cancellation leaves `finish` available unless explicitly selected. Admission and dispatch recheck cancellation. Tauri, SwiftUI, Compose, Next.js and retained Python forms offer cancellation before admission and preserve exact operation identity; grant creation remains pure-tool/knowledge only. Revocation controls are operation-neutral.

The existing bounded controller scanner rotates by its last scan timestamp, uses row/advisory locking and a shared operation eligibility predicate, and restores request identity after scanning. One blocked objective no longer remains permanently at the front of the 100-root window. Internal controller wakeups retain process-slot limits but are not blocked by the separate hourly user-workflow quota. Workflow admission still enforces that quota for actual tool/knowledge work. Graph projections distinguish observed resource waits, incomplete outcomes and reconciliation. Generic route-budget responses omit private graph/grant histories and scan cursors.

Source files: the new migration; `apps/core-api/hybrid_routes.py`, `offline_api.py`, `web_ai.py`; `apps/web/src/components/app-shell/route-chooser.tsx`; `native/desktop/src/workspace.ts`; `native/apple/Sources/ObjectiveRouting.swift`; `native/android/app/src/main/java/com/thinkframe/mobile/ObjectiveRouting.kt`. All historical migrations, both original 66000 implementations, PR #92 reconciliation, reserved staging15000100 and15000200–15000400 remain unchanged.

Status: this lifecycle source unit is implemented; runtime acceptance, external activation and production deployment are pending. No prohibited validation commands or CI operations were performed. Phases04–21, AAI01–09 and the full technology checklist remain incomplete. Next implementation unit: independent typed media authorization with exact source-byte hashes, current deployment and bounded resources through the existing neural worker; then exact local/Gemini model grants and existing reservation lifecycles. Caption revisions and historical count/specialist source repairs are being implemented separately and are not represented as delivered by this checkpoint.

## Exact grants, adaptive revisions and resources · 2026-12-15

The current source continuation adds independently bound media/local/Gemini grants, existing-worker automatic advancement, immutable caption edits, bounded adaptive revision proposals/acceptance, and root resource reporting/configuration. It preserves the existing controller, queues, receipts, strict-free Gemini policy, independent context-transfer consent and owner-approved Next.js frontend. A grant receipt is distinct from job admission. Changed payloads require renewed exact approval; uncertain hosted effects are not replayed.

The preceding cancellation/fairness unit is confirmed remotely at `05b12748dfd3fc5df46a7ad8e9a1f0af6cea78da`, equivalent to preserved local checkpoint `1f1047a6658bf8789cfc0b8c91ecd4b017503b88`. Prepared migrations15000600–15001200 extend existing contracts without changing original SQL. This checkpoint supersedes earlier statements that operation-specific grants, caption edit history and bounded graph revisions have no implementation.

No entire phase, AAI follow-up or technology sprint is marked complete. Runtime acceptance, external activation, platform builds and production deployment remain pending. No tests, verification builds, lint/format/type checks, browser/database validation, migration replay or manual CI operations were performed.

The detailed implementation contract is [GRAPH_AUTHORIZATION_AND_RESOURCES.md](GRAPH_AUTHORIZATION_AND_RESOURCES.md). Its source table separates completed bounded behavior from unrestricted live replanning and remaining long-form, GPU, integration, enterprise and native work. Migration012 includes individual workflow call observations, not just logical completed-node counts. Historical media reservations can remain overcommitted or uncertain; reporting does not discard them.

Changed components: Python graph/media/model authorization and adaptation modules; local, specialist, Gemini, neural and workflow workers; exact hosted context-transfer fields; private caption revision backend; resource projection and fenced worker/operation receipts; all retained graph/caption/resource interfaces; core image module inclusion; history-aware offline source repair; migrations15000600–15001200. See the continuation file inventory for paths.

Delivery status for this source increment must be read from its actual commit/remote confirmation, not inferred from an earlier interrupted write. Last confirmed preceding remote head is05b12748dfd3fc5df46a7ad8e9a1f0af6cea78da. Local checkpoints remain preserved under refs/thinkframe-checkpoints. No merge, hosted migration, production write, deployment, model activation or paid service was performed.

Next exact source units: bounded source-range audio chunks with durable per-chunk progress and evidence; enterprise entitlement lifecycle/enforcement using existing administrative ledgers. Preserve currently prepared operation-specific grant and worker contracts when continuing those units.

## Confirmed graph/resource delivery and active continuation · 2026-12-15

Remote delivery of the complete 006–012 source increment is confirmed at **ef20a49874462a698de60db6cbbe88196ea58b28** on the existing PR #90 branch. A fresh authenticated Git fetch returned that head and source tree `96268ef5f5e44232130d922a9cd6030bfe48f10c`, exactly matching local commit `b83fa4071237b3230561247ee1a46d35da5a34de`. The local commit is preserved under refs/thinkframe-checkpoints; the working branch follows the equivalent remote commit. The GitHub metadata response immediately after ref update was stale, so delivery was established by the subsequent Git fetch, not assumed from the write response. No CI was inspected.

This delivery includes independent exact media/local/Gemini automatic advancement, specialist recheck/count-source repairs, private caption revisions, bounded adaptive revisions with all retained client controls, root budget/resource controls and fenced per-operation observations. The newest implementation record supersedes older incomplete descriptions of these bounded units. No entire phase, AAI follow-up, technology sprint or production-readiness status is marked complete.

Active subsequent source is kept outside this confirmed tree: 013 workspace entitlement definitions/lifecycle/backend enforcement and client controls; 014 bounded long-form PCM chunk processing over the existing neural worker; 015 private aggregate graph telemetry through existing workflow metrics and operator alerts. Each remains separately committed/delivered only after its coherent source integration is complete. Preserve these working changes on interruption. Runtime acceptance and external activation/deployment remain pending; no prohibited validation or production operation was performed.

## Workspace entitlement continuation · 2026-12-15

Source extends the existing billing-event and execution-day ledgers with immutable owner-defined workspace entitlements, subscription/renewal/suspension/cancellation/restoration, feature and resource restrictions, member/seat admission and retained conservative usage. The existing billing and invoice behavior remains separate; no commercial prices, payments or execution grants are created. All five retained applications use explicit exact-command review and server-confirmed policy results.

Prepared migration15001300 follows the confirmed graph/resource delivery at `ef20a49874462a698de60db6cbbe88196ea58b28` (equivalent local `b83fa4071237b3230561247ee1a46d35da5a34de`). Runtime acceptance, policy activation and deployment remain pending. This unit does not mark Phase19, AAI09 or the complete technology stack finished. Long-form media014 and private graph observability015 continue separately; all earlier SQL remains unchanged.

The exact source contract is [WORKSPACE_ENTITLEMENTS.md](WORKSPACE_ENTITLEMENTS.md). Additional transport fixes align Go/gRPC graph review deadlines with the existing bounded media source checks. The compatibility image now includes the pure caption receipt contract; the core RPC import is lazy so public form rendering does not require privileged API wiring. Existing workers, queue, policies and frontend architecture remain authoritative.

Synchronous tool execution, direct local chat/context-chat, the initial and repeated local streaming checks and office preview now recheck the authenticated workspace execution restriction. Managed local inference must use registered durable admission and its existing reservation ledger. Read/status, cancellation, receipts and reconciliation retain their existing membership rules. The restriction RPC cannot authorize an execution or transfer private context.

Source implemented: this bounded entitlement unit and retained application integration. Source incomplete: remaining broad phase/AAI/technology requirements and current014/015 continuation. External dependency blocked: activation-specific model/credential/runtime evidence remains outside source delivery. Runtime acceptance pending, external activation pending and production deployment pending remain distinct. No tests, builds, lint, formatting/type checks, browser/database validation, migration replay or manual CI operations were performed.


## Confirmed entitlements and bounded audio continuation · 2026-12-15

Entitlement source delivery is confirmed by Git fetch at remote `d23cdb117a7dd498dcc6bbaa1e96803e825576a4`, source tree `a0a1fd9640a5bcb306717e255dbf7aa0621507bf`, identical to preserved local checkpoint `ad1e629ec6a5f68d282c9fb9ef24ceeba12148fe`. The existing branch/PR follows the confirmed remote commit; working014–016 source was preserved. No CI was inspected.

The next coherent source unit is014 bounded PCM captions: independently exact aggregate approval, immutable source sample ranges, existing-worker per-chunk attempts and checkpoints, private partial exports, source-relative CTC times, all-range bounded final publication and conservative interrupted accounting. All retained clients expose authoritative long-form progress and receipt-verified exports. The core/compatibility images and authenticated allowlist are integrated. See [LONGFORM_MEDIA_CONTINUATION.md](LONGFORM_MEDIA_CONTINUATION.md) for precise limits, paths and remaining source.

This source does not establish arbitrary-duration or continuous video support. Existing speech timeout containment is a separate next source increment; unconfirmed processes retain reservations.015 private graph observability and016 marketplace governance continue independently. Runtime acceptance, external activation and production deployment remain pending. No tests, verification builds, lint, formatting/type checks, browser/database validation, migration replay or manual CI operations were performed.


## Confirmed bounded audio delivery and graph monitoring · 2026-12-15

The014 audio unit is confirmed on the existing PR branch at remote `cdff97a6eab60bcbfe79a720dd4d9e40a5c863db`, tree `63b66b72f7261b7cb6367d67c26eabaa54dc2c50`, identical to preserved local checkpoint `17972aa8f97a78d1442c9c1959ede220db2d02a8`. A fresh Git fetch confirmed the source delivery. No CI was inspected.

The subsequent015 source unit adds service-only bounded graph observations, current enum-state projection, private workflow gauges and existing operator alerts. Samples are capped at16 roots from24 hours and identify unavailable/truncated coverage. The database removes all private identifiers/content before returning facts. Missing or incomplete observations retain outstanding alerts. Existing graph receipt-derived media reconciliation remains authoritative; metrics cannot authorize operations or infer resource release. Details: [GRAPH_OBSERVABILITY.md](../operations/GRAPH_OBSERVABILITY.md).

Source implementation of this monitoring path is complete; broader phases, AAI and technology checklist remain incomplete. Runtime acceptance, external activation and deployment remain pending. Marketplace016 source and bounded speech-process containment continue independently. No tests, builds, lint/format/type checks, browser/database validation, migration replay or manual CI operations were performed.


## Confirmed graph monitoring and CPU speech containment · 2026-12-15

Graph monitoring015 is confirmed remotely at `5f3c25ec853ac4e3f8c9b6230b53f64f69bcc2e9`, tree `43edd3162fc93ffea7513cf9ca5f3c4a16755346`, identical to preserved local checkpoint `155145509f310b06d34959f8e84e88b0ba92dcf8`. A fresh Git fetch established delivery to the existing PR90 branch; no CI was inspected.

The next source unit addresses the concrete CPU speech timeout gap: isolated probe and inference children, exact approved artifact receipts, bounded IPC/wall/CPU/memory, disconnect cancellation, parent-death protection, process-group kill/reaping and readiness suppression after unconfirmed release. Caption generator/recognizer/codec ceilings retain the existing440-second delegated CPU contract. Existing socket frames, durable queue, grants and conservative uncertain reservations remain. Compose/Terraform source supplies init/reaping configuration without provisioning or activation. Details: [SPEECH_PROCESS_LIFECYCLE.md](../operations/SPEECH_PROCESS_LIFECYCLE.md).

No migration is added by this unit.016 marketplace governance remains in progress;017 is reserved for the next independently reviewed bounded video interval continuation only if needed. Runtime acceptance, external activation and deployment remain pending. No tests/builds/lint/format/type/browser/database validation, migration replay or manual CI operations were performed.


## Confirmed speech containment and marketplace continuation · 2026-12-15

CPU speech source is confirmed at remote `3a6466363f753b45195281e09fb9acdc62faa11f`, source tree `32c94405aa4d2d086deeddbd18f8788c676cea7b`, identical to preserved local checkpoint `2ade373fe293263c0f00c70220140864d04714f4`. A fresh Git fetch confirmed delivery on the existing PR90 branch. No runtime validation or CI inspection occurred.

Prepared016 marketplace source closes exact-review, compatibility, author publication/private sharing, administrator restriction and command-receipt gaps using the existing private library/install/event ledgers. All retained applications expose reviewed, server-confirmed operations through the same endpoint. Next/Python inert library access no longer depends on worker availability; actual execution remains separately authorized. Details and paths: [MARKETPLACE_GOVERNANCE.md](MARKETPLACE_GOVERNANCE.md).

017 bounded video intervals and018 entitlement-aware capability discovery continue as separate working source. Shared connector scope/lifecycle gaps are under implementation. No entire phase or stack is declared finished. Runtime acceptance, external activation and production deployment remain pending; no tests/builds/lint/format/type/browser/database validation, migration replay or manual CI operations were performed.


## Confirmed marketplace delivery and bounded video source · 2026-12-15

Marketplace016 is confirmed at remote `fe61daf9870123405c1a8a90b9fae5c5c6b47163`, source tree `1952206b034adbb6403960b6d377ab301ba3bc1c`, identical to preserved local checkpoint `1e5610f45e0e73190ad61c970ae60949d49ac874`. A fresh Git fetch established delivery to PR90; local/remote identities remain distinct and no CI was inspected.

The017 source unit adds exact bounded video interval processing and all retained client progress/private export controls. It reuses the current media job, registered deployment, private source and chunk ledger. One interval attempt is consumed before dispatch; unknown effects retain reservations. Real frame presentation timestamps and measured audio ranges are retained, with no full-duration or continuous-understanding claim. Source packaging also restores explicit Docker inclusion of required existing modules. Details: [VIDEO_INTERVAL_CONTINUATION.md](VIDEO_INTERVAL_CONTINUATION.md).

018 entitlement-aware discovery,019 concrete connector lifecycle and020 older-unsettled graph observations remain separate working units. The next media unit is source-linked caption regeneration with immutable generated provenance, if a completed independently authorized receipt can be accepted safely. Runtime acceptance, external activation and production deployment remain pending. No tests/builds/lint/format/type/browser/database validation, migration replay or manual CI operations were performed.


## Confirmed video delivery and policy-aware discovery · 2026-12-15

017 is confirmed remotely at `68d2694156377bf1df33e2fb9b3eadd67205c5d0`, source tree `2ff565d605f81ae07aa0ce2a732f214676067adc`, identical to preserved local checkpoint `cf86edd3f6dc04bc49bec4aa4158f9432cf1fd4d`. The subsequent Git fetch established delivery to the existing PR branch. No CI was inspected.

018 integrates current subscription/feature/role restrictions into the existing capability and adaptive-alternative projections. Physical availability, loaded context and cooperative occupancy remain independent facts. Restricted local routes skip new tokenizer work, media/video readiness honors device policy, and graph planning observes the agents feature for both local and Gemini routes. Independent authorization and admission remain necessary. Details: [CAPABILITY_POLICY_VISIBILITY.md](CAPABILITY_POLICY_VISIBILITY.md).

019 concrete connector lifecycle/native controls and020 retained graph monitoring remain separate working source.021 caption regeneration and022 training/model lifecycle reconciliation continue next. Source implemented is distinct from runtime acceptance, external dependencies/activation and production deployment. No tests/builds/lint/format/type/browser/database validation, migration replay or manual CI operations were performed.


## Confirmed capability-policy delivery and connector lifecycle · 2026-12-15

018 is confirmed at remote `969651a206d4ef759dc2fb8b77a6e653170163a8`, source tree `320fc2241de95c57df612483e420b0b00975e972`, identical to preserved local checkpoint `5bb28fe2ddc4e56f4355c774e9d85ed4762821b5`. A fresh Git fetch confirmed delivery to the existing PR90 branch; no CI was inspected.

019 implements concrete shared registry/health/activity, exact GitHub credential revision/rotation and synchronization lifecycle across the retained application surfaces. It preserves caller-owned credentials, one-use secure callbacks, remote isolation, current authorization boundaries and independent Gemini evidence. Browser/native reviewed-actor checks prevent a session switch from changing the owner of a credential mutation. Detailed source and limits: [CONNECTOR_LIFECYCLE.md](CONNECTOR_LIFECYCLE.md).

020 extends monitoring coverage to retained older unsettled graphs.021 source-linked caption regeneration and022 managed training/compute lifecycle remain independent working source. Tauri Studios exact DOI intake is a further concrete native gap; no registry action is advertised for absent execution. Source implementation, external dependency blocks, runtime acceptance, external activation and production deployment remain distinct. No tests/builds/lint/format/type/browser/database validation, migration replay, manual CI or production/provider operations were performed.


## Confirmed connectors and retained graph observations · 2026-12-15

Connector019 delivery is confirmed at remote `c6f513db2f43dd035eedb1db97bd5d8a96b7fc76`, tree `c3c1666dfbc551a21badc91e34ba22f30881a920`, identical to preserved local checkpoint `fd9a14f98828657011fb191f8b16382a98e2a9a5`. A fresh Git fetch confirmed delivery to PR90. Existing parallel021/022 changes are outside that delivered tree and remain preserved. No CI was inspected.

Prepared020 extends the existing private observer to include older retained bound graphs with outstanding jobs, local/Gemini/media reservations or explicit media uncertainty. Complete candidate/cohort counts and at most sixteen oldest-unsettled-first projections share a selection snapshot. Unavailable or truncated detail never proves settlement or clears prior alerts. Exact graph admission digests preserve attribution after private request payload deletion; erased prompts are never reconstructed. The exporter requires the v2 coverage contract, and the dashboard distinguishes complete candidate counts from sampled detail. Details: [GRAPH_OBSERVABILITY.md](../operations/GRAPH_OBSERVABILITY.md).

Source implemented for this bounded monitoring unit; source incomplete for the remaining phase/AAI/technology requirements.021 caption regeneration and022 managed training/compute admission continue next, followed by the retained native DOI intake gap. Runtime acceptance, external dependency availability, external activation and production deployment remain distinct. No tests/builds/lint/format/type/browser/database validation, migration replay, manual CI, hosted migrations or deployment occurred.


## Confirmed retained monitoring and caption regeneration · 2026-12-15

020 is confirmed at remote `93c2af5c3867bcb95fbd8b5fafab2ad6d390c102`, tree `0bfe0f5ee9353d8210598a5f0083334fce782ab0`, identical to preserved local checkpoint `a87a96ff1e5fef6ea44adc03ac84147970475384`. A fresh Git fetch established delivery on PR90. No CI was inspected.

021 adds explicitly reviewed adoption of an independently completed same-source caption receipt as an immutable generated revision. It preserves real CTC timing, source/model/device/publication identity, exact current-head/request/digest consent, idempotent historical adoption receipts, deletion-aware history and private exports. Subsequent text edits bind the selected generated timing revision. Retained caption copies now reserve/release exact bytes under the existing root storage ceiling; resource reports reuse their existing caption category. All five retained client surfaces use the authenticated workflow contract. Details: [CAPTION_REGENERATION.md](CAPTION_REGENERATION.md).

This bounded caption source unit is implemented.022 durable training/compute admission,023 internal billing lifecycle and the Tauri DOI research flow continue independently. The remaining broad phase/AAI/technology scope is still incomplete; external dependencies, runtime acceptance, activation and production deployment remain separate statuses. No prohibited validation, CI, hosted database, paid operation or deployment occurred.


## Confirmed caption delivery and desktop research intake · 2026-12-15

021 is confirmed at remote `82df0daa0d183f1598906b26ef17f2d8b84018ff`, tree `d6898b98c8f35be5da8df8596a97dbba6e73688d`, identical to preserved local checkpoint `a041577ac817ac5f155188d3aa529e38078149f8`. A fresh Git fetch established delivery to the existing PR90 branch, without CI inspection.

The next source unit closes the Tauri DOI intake gap recorded in019: native Studio request/review, exact DOI and local question consent, a narrow Rust-owned fixed API bridge, current actor/workspace fencing, server-confirmed citation/result presentation, partial-output distinction, local draft/export and retained connector activity. Existing Python context-chat, public citation, tokenizer, entitlement and invocation boundaries are reused. No new migration, authorization service or queue is added. Details: [DESKTOP_RESEARCH_INTAKE.md](DESKTOP_RESEARCH_INTAKE.md).

022 managed training/client integration and023 internal invoice adjustments/audit continue independently. Broad phase/AAI/technology scope remains under source reconciliation. Runtime acceptance, external dependencies/activation and deployment remain pending. No tests/builds/lint/format/type/browser/database validation, migration replay, manual CI or external execution occurred.

## Confirmed desktop research and managed training · 2026-12-15

The Tauri DOI research unit is confirmed remotely at `6549f3f9fddb11c0ab33120a8aa00c2f9432e78c`, tree `9cf75a693a8a24fea2b6c6319ee1dea2e325335b`, identical to preserved local checkpoint `cf053f8e3d6d04ac4581858692411e972b5a458f`. A fresh Git fetch established delivery to the existing PR90 branch. No CI was inspected.

Prepared022 adds exact operator-registered training and bounded fine-tuning through the existing PostgreSQL jobs, compute admission, Python worker and isolated offline trainer. Every job retains current actor/workspace/policy/model/data/device/resource bindings; preparation is durable before dispatch, uncertain attempts retain device holds, and missing storage never authorizes replay. All retained clients expose exact review, progress, receipts, cancellation and erasure. Existing optimizer resume and independent artifact promotion/rollback/retirement are preserved. Opt-in Compose and Terraform definitions include private metrics and explicit CPU/GPU/storage ceilings. Detailed source contract: [MANAGED_TRAINING.md](MANAGED_TRAINING.md).

The bounded training source unit is implemented;023 internal invoice adjustments/audit and024 knowledge reconciliation continue. Broad phase/AAI/stack completion is not asserted. Actual approved artifacts, service/device availability, runtime acceptance, migration application, activation and production deployment remain separate. No prohibited validation, CI, hosted database, paid operation or deployment occurred.

## Confirmed managed training and internal invoice lifecycle · 2026-12-15

022 is confirmed at remote `776069ae96c71d77982818b9f3eb745d50c98c2f`, tree `e0d9dc32c7e061cadfc0583281aa7383165ab575`, identical to preserved local checkpoint `b7a70749cdd495535d5bbab93f51cb94f17454c8`. Fresh Git fetch confirmed delivery to the existing PR90 branch. Parallel023/024 source was preserved outside that commit; no CI was inspected.

Prepared023 completes the bounded internal invoice continuation: immutable adjusted drafts, one-time append-only reversals, exact review-bound issue/void actions, owner tax metadata, currency precision, current-scope administrative/invoice pagination and receipt-verified private exports across all retained applications. It reuses existing records and the shared013 revision ledger. Historical records retain missing-evidence flags; independently reported provider totals and zero-cost proof are not reinterpreted. Payment processing remains disabled. Details: [INTERNAL_INVOICE_LIFECYCLE.md](INTERNAL_INVOICE_LIFECYCLE.md).

024 fixes knowledge expiry, exact older citation resolution and source-retention propagation. Infrastructure frontend alignment and backup/recovery source reconciliation continue independently. Broad phase/AAI/stack source completion is not asserted. Runtime acceptance, external dependencies, activation and production deployment remain separate. No prohibited validation, CI, migration replay, hosted database changes, paid operations or deployment occurred.


## Local infrastructure frontend alignment · 2026-12-15

The local Terraform source now defaults to the approved Next.js application and
Python Core. Python UI retention requires its own explicit compatibility option
and image. Existing resource keys are preserved, public origins and invitation
links reflect the selected frontend, and worker/provider secrets remain outside
the Next container. Old Python-only inputs require an explicit image/profile
choice before any later authorized plan. No infrastructure state or live service
was changed.

Details: [LOCAL_FRONTEND_CONSOLIDATION.md](LOCAL_FRONTEND_CONSOLIDATION.md). This bounded source unit adds no
migration.024 knowledge lifecycle,025 semantic artifact attestation and backup
recovery continue independently. Broad phase/AAI/technology source remains under
reconciliation; runtime acceptance, external dependencies/activation and
production deployment remain pending. No prohibited validation or CI operation
was performed.

The preceding023 invoice source is confirmed at remote
`c8acc7b64c1bb8514710422e0de757bf18afd92c`, tree
`7f5f5dc3e0cebbba9540205d682382eb9abb47ba`, identical to preserved local checkpoint
`c74fe380301d66f80b1815e6af09b7270dd4e146`. A fresh Git fetch established delivery
to PR90 without CI inspection.024 and025 working source is outside that tree.


## Exact knowledge lifecycle and expiry · 2026-12-15

Prepared024 adds immutable original/chunk identity, exact citation reads beyond
the newest metadata page, author-reviewed retention/forget commands and bounded
physical expiry through existing maintenance. Durable knowledge checkpoints and
graph evidence release recheck current source identity/access before reuse.
Existing job leases, receipts and unresolved usage remain; separately approved
historical model/provider copies keep their independent retention. All retained
clients use explicit current revision/actor review and server-confirmed results.

Source paths, limits and boundaries:
[KNOWLEDGE_LIFECYCLE.md](KNOWLEDGE_LIFECYCLE.md). This bounded source unit is implemented;025
semantic artifact attestation and backup/recovery source continue independently.
Broad phase/AAI/technology source remains under reconciliation. Runtime
acceptance, external dependencies/activation and deployment remain pending.
No prohibited validation, CI, hosted migration or production operation occurred.

The preceding infrastructure frontend alignment is confirmed by fresh Git fetch
at remote `a10aea99d043c19d099cee8f45c79c2a507f9923`, tree
`1cc0ecb3e6e3b0ead0577398f726ed7601a99506`, identical to preserved local checkpoint
`856b6014f7723d422211451bcb6138e98b14ab41`.024/025 working source is separate from
that delivered tree. No CI was inspected.


## Artifact-bound semantic retrieval · 2026-12-15

Prepared025 binds the existing semantic service and knowledge worker to a reviewed
complete artifact manifest, exact runtime/model identity and request/source/lease
evidence. Python and PostgreSQL independently verify source hashes and float32
vector publication. New queries select the exact manifest-derived version;
migration does not relabel historical vectors, and explicit reindex/rollback
retains original source identity. Current workspace policy is checked before
embedding. Local infrastructure supplies read-only artifact files, explicit
digest bindings and bounded CPU/memory configuration.

Details: [SEMANTIC_ARTIFACT_ATTESTATION.md](SEMANTIC_ARTIFACT_ATTESTATION.md). The same source increment
corrects local TLS invitation-preview origin handling without sending mail or
permitting hosted database preview. This bounded source unit is implemented;
hard embedding-process cancellation, native audit activity and backup/recovery
remain independent continuation units. Broad source scope is still under
reconciliation. Runtime acceptance, actual approved artifacts, external
activation and deployment remain pending. No prohibited validation or CI
operation was performed.

The024 lifecycle source is confirmed by fresh Git fetch at remote
`b012fa8c65c7cbc70b74426d2d417cc1fd879a8e`, tree
`5dd3a3c54caf56a5188ecee314214461f5c2eddf`, identical to preserved local checkpoint
`cdca0aa4f5ac1ac888475b8f2bb529413bc5e905`.025 and concurrent operational/native
working source are separate from that delivery. No CI was inspected.


## Native audit activity continuation · 2026-12-15

Tauri, SwiftUI and Compose now consume the existing authenticated workspace and
organization audit reads with current owner/admin scope, precise timestamp/UUID
pagination, bounded filters and explicit private page export. Scope is checked
again before display/export; stale-session and foreground changes discard
responses. The page is content-free event metadata and is not a complete audit
archive or a new execution receipt. Details and source paths:
[NATIVE_AUDIT_ACTIVITY.md](NATIVE_AUDIT_ACTIVITY.md).

This unit adds no migration or native privilege. Hard semantic-process
cancellation, operational backup/recovery and streamed PCM continuation remain
separate implementation units. Runtime acceptance and external activation,
native builds/distribution and production deployment remain pending. Broad
phase/AAI/technology completion is not asserted; prohibited validation and CI
operations were not performed.

The preceding025 semantic attestation unit is confirmed by fresh Git fetch at
remote `d84342094619f84e3e490f7ced05af700bb18668`, tree
`7a7b6813fecc555084d0b17ae8eb46b7e818eeb8`, identical to preserved local checkpoint
`9ee59ad5e9fe63bf2f5524f89742c418f6560091`. The current native and operational
working source was preserved outside that delivery. No CI was inspected.


## Cataloged backup and recovery continuation · 2026-12-15

The existing backup/archival entrypoints now publish exact immutable catalogs,
cover the current private Storage buckets, verify complete remote ciphertext
readback and support reviewed local-retention plans with interrupted-intent
recovery. Disposable restore remains isolated and separately authorized.
The source runbook connects draining, original reservations, erasure constraints,
migration reconciliation and schema-compatible immutable-image rollback.
Implementation paths and concrete bounds:
[BACKUP_RECOVERY_SOURCE.md](BACKUP_RECOVERY_SOURCE.md).

This Phase21 unit adds no migration and performs no backup, restore, deletion,
transfer or service operation. Runtime acceptance, external archive/key/export
dependencies, activation and production deployment remain pending. Semantic
process cancellation and streamed PCM continuation are still independent source
work. Broad completion is not asserted; prohibited validation and manual CI were
not performed.

The preceding native audit unit is confirmed by fresh Git fetch at remote
`3611148c3a60db14d8fb375abc29ebb2ce9024e2`, tree
`5684c659287da7648a1738f51beb17485ae55a5b`, identical to preserved local checkpoint
`464a54c24cbb440e49ed20b20dd852099a7e604a`. Concurrent semantic and media source
remains outside that delivered tree. No CI was inspected.


## Bounded semantic process continuation · 2026-12-15

Private semantic computation now uses a fresh attested CPU child per request,
bounded IPC/process resources and one admission slot retained through confirmed
group reaping. Disconnect, shutdown and deadlines stop the child; uncertainty
blocks replacement admission. The existing025 artifact/source/vector evidence
and database contracts remain unchanged. Selected knowledge/local/Gemini context
deadlines are aligned across Core, Go/gRPC and all retained clients. Source,
limits, affected files and the local HTTPS availability correction:
[SEMANTIC_PROCESS_LIFECYCLE.md](SEMANTIC_PROCESS_LIFECYCLE.md).

No migration or model artifact is added. Runtime acceptance, actual approved
artifacts, external activation and deployment remain pending. Streamed PCM026
and controller outcome/recovery027 are independent unfinished source increments.
Broad completion is not asserted. No prohibited validation, manual CI or runtime
activation occurred.

The preceding backup/recovery source is confirmed by fresh Git fetch at remote
`4fab5be1a35625fe1795ad3d57e22c9f6ef390aa`, tree
`3e0630bdf02369ecbf7a63bd5bb4255cc5ccc56e`, identical to preserved local checkpoint
`70e152857b9c025085f7a8cc7ee74877f5fbbe7c`. Concurrent process/media/controller
working changes were preserved outside that delivered tree. No CI was inspected.

## Graph draft and exact-operation discovery policy · 2026-12-15

The existing Python graph planner now filters proposed tool, knowledge, media and Gemini capability hints through current actor/workspace discovery restrictions. Busy but policy-eligible registered media remains a proposal candidate, not an admission or grant. Exact tool, knowledge and media previews reject the matching feature restrictions before constructing an eligible operation review. Local and Gemini model previews for both graph drafts and retained graph nodes respect the agents restriction; disabled local inference does not invoke the tokenizer. Existing grant reads, cancellation, receipts, strict-free readiness, PostgreSQL admission and worker fencing are unchanged. This is an AAI-03/06/09, Phases 11/13/19 and S5 discovery-policy source increment in `apps/core-api/graph_routing.py` and `apps/core-api/hybrid_routes.py`; it adds no migration or new authorization authority. Runtime acceptance remains pending. No validation, CI operation, activation or deployment was performed.

Recovery provenance: original prepared commit `5bbf72688c5699e587cc6305621d2d922b6513ae`, common ancestor `a10aea99d043c19d099cee8f45c79c2a507f9923`, reconciled parent `623fcd2893bad8cb2e1db97e61f758c62f2cd603`. Both Python source blobs were unchanged from the common ancestor; the exact prepared blobs are retained. All concurrent knowledge024, semantic025, native audit, backup/recovery and semantic containment source is preserved. The commit containing this record is the reconciled source revision; independently confirm branch delivery. No new migration. Remaining source gaps include streamed PCM and broader phase/AAI/stack work. Runtime acceptance remains pending.

## Semantic in-flight source fencing and shutdown · 2026-12-15

The existing semantic worker now uses the current fenced knowledge-ingest read before computation, every five seconds during the bounded private embedding request, and again before atomic publication. A changed source or unavailable authority cancels the pending HTTP computation and suppresses publication; an unavailable authority leaves the lease for durable recovery rather than immediately retrying a possibly revoked operation. The concurrent guard takes precedence over a completed response. Semantic worker shutdown disconnects active private requests without treating coroutine cancellation as native process release. The existing single-slot process supervisor still owns hard termination, confirmed reaping and conservative retention when release is uncertain. Existing024/025 source, artifact, vector and atomic publication contracts remain authoritative; no new migration, ledger or execution grant is introduced. Applies to Phase12/17, AAI-06/07/09 and S5/S6. Source paths: `apps/core-api/knowledge_worker.py`, `apps/core-api/semantic_worker.py`. Runtime acceptance remains pending. No prohibited validation, CI activity, model activation or production operation was performed.

Entitlement recovery is independently confirmed at remote `2d0c9a32fbdcf46c9154da9985dc4c8171015d22` (parent `623fcd2893bad8cb2e1db97e61f758c62f2cd603`); both Python blobs exactly match prepared `5bbf72688c5699e587cc6305621d2d922b6513ae`. Native audit, backup/recovery, semantic process containment and forward024/025 are retained. Streamed PCM026 and controller outcome/recovery027 remain separate concurrent continuation units. Broad phase, AAI and stack completion is not asserted.

## Exact context-aware local planning and evidence packing · 2026-12-15

The local objective engine now selects prospective planner slots from the existing output budget and role policy, measures the complete planner prompt with the loaded tokenizer before any inference reservation, and uses a direct answer only when that prospective planner is known not to fit. Other measurement/route/authorization failures fail closed. Existing positional checkpoint reservations preserve the historical slot allocation on resume; older snapshots without these grants retain their legacy rule. Specialist and synthesis preparation preserves the previous packing when eligible, can use the full bounded transport envelope for a longer required objective, and performs at most four exact non-generative measurements while reducing only optional reference/evidence excerpts after a context overflow. Required objectives, system instructions, tool evidence and existing model identity are not shortened or changed. A pre-dispatch specialist context limit leaves that task incomplete while independent branches can continue. The final measured payload is bound to the single existing inference reservation and independently rechecked on dispatch; outer exact-authorized graph model calls retain their original single-call prompt unchanged. No provider transfer, second scheduler, ledger or migration is introduced. Source: `apps/core-api/local_agent.py`. Applies to AAI-02/03/05/07, Phases08/10/13/17 and S5/S6. This does not remove existing API byte limits or enable arbitrary long-context execution. Runtime acceptance remains pending; no prohibited validation, CI activity, activation or deployment was performed.

The semantic in-flight fencing/shutdown unit is confirmed on PR90 at `d28c2624db6706ead719a733220b7945222c6179`. All earlier migrations, including knowledge024 and semantic025, and their source contracts are preserved. Streamed PCM026, graph outcome/recovery027 and broader source requirements remain distinct continuations; no whole phase or sprint is marked complete.

### Workspace audit category parity — 2026-12-15

After confirmed head `96b52af6b32e39e4a6999b2883134edbb732ce1b`, extend the existing owner/admin workspace audit read with an optional lowercase event category (one letter followed by up to 31 lowercase letters or digits). Python applies the exact category prefix before bounded pagination and rejects mismatched returned events. The official Next.js activity page and private BFF preserve workspace/category in paging links. Tauri, SwiftUI and Compose use the same category for workspace and organization scopes, confirm returned event prefixes, invalidate changed filters, and retain the existing reviewed export. Existing RLS, current membership checks, fixed native origins, event metadata minimization and pagination remain unchanged. No new audit ledger, producer, migration, privilege or activation. Graph authorization/revision event production and broader audit reconciliation remain open; a filtered read is not proof of complete event coverage. Source only; runtime acceptance pending. No validation or deployment performed.

Changed source: `apps/core-api/workspaces.py`, `apps/core-api/main.py`, `apps/web/src/server/workspaces/python-activity.ts`, `apps/web/src/app/app/activity/page.tsx`, `native/desktop/src-tauri/src/session.rs`, `native/desktop/src/audit-activity-contracts.ts`, `native/desktop/src/workspace-audit-activity.ts`, `native/apple/Sources/AuditActivityModels.swift`, `native/apple/Sources/AuditActivity.swift`, `native/android/app/src/main/java/com/thinkframe/mobile/AuditActivityContracts.kt`, `native/android/app/src/main/java/com/thinkframe/mobile/AuditActivity.kt`.

### Confirmed continuation — workspace audit category parity, 2026-12-15

Remote PR #90 source commit `63ac6e02adc0f8a44792eb2f33fdca30f44874a5` (parent `96b52af6b32e39e4a6999b2883134edbb732ce1b`) adds scoped exact category filtering to the existing Python workspace audit endpoint, Next.js activity page/BFF, Tauri/Rust, SwiftUI and Compose. Existing workspace RLS, current owner/admin checks, category-bound paging and reviewed native export remain authoritative. See `docs/migration/NATIVE_AUDIT_ACTIVITY.md` and the integration implementation record for the changed files. No new migration, producer, permission, activation or runtime acceptance. Graph authorization/revision event production, broader audit reconciliation and the remaining roadmap work stay open. The previous prepared entitlement commit `5bbf72688c5699e587cc6305621d2d922b6513ae` was recovered at `2d0c9a32fbdcf46c9154da9985dc4c8171015d22`; knowledge/semantic worker source is confirmed at `d28c2624db6706ead719a733220b7945222c6179`; exact local planning at `96b52af6b32e39e4a6999b2883134edbb732ce1b`. Preserve all earlier migrations and concurrent work. No validation, CI inspection, migration application or deployment performed.

### Local recovery-status projection — 2026-12-15

Extend `infra/backup/backup_catalog.py` with an operator-invoked `recovery-status DIRECTORY [--limit 1..128] [--approved-sha256 DIGEST]` command. It reads the existing bounded catalog inventory under the catalog lock, distinguishes immutable catalog evidence, local member presence/size, invalid catalogs, unsealed ciphertext, incomplete temporary entries, historical archive receipts and interrupted retention intents. Optional exact digest selection measures only the selected local ciphertext and reports nonzero exit on missing/failed verification. No network, decryption, database access, restore, deletion, retention replay or service activation. The report labels source context operator-declared, never treats size checks as integrity proof or historical receipts as current remote durability, and leaves recovery approval and managed-platform acceptance separate. Scope: Phase 21 / AAI-09 / operational source; broad source and runtime acceptance remain open. `infra/backup/README.md`, `docs/operations/BACKUP_RECOVERY_RUNBOOK.md` and `docs/migration/BACKUP_RECOVERY_SOURCE.md` document the existing catalog extension. No command, backup, restore, migration or validation was executed.

## Confirmed continuation checkpoint · 2026-12-15

PR #90 remote source HEAD was independently read as `b43717eb69f8755661f24ec78b2b8adf6a711727`, tree `eb8f69c3ab4e8f32ab4e7aa663aedc3b31d7ee59`. The recovery-status source unit adds no migration. Entitlement recovery `2d0c9a32fbdcf46c9154da9985dc4c8171015d22`, semantic worker fencing `d28c2624db6706ead719a733220b7945222c6179`, local planning `96b52af6b32e39e4a6999b2883134edbb732ce1b`, workspace audit filters `63ac6e02adc0f8a44792eb2f33fdca30f44874a5` and audit documentation `816a74666f87a7226a9adf048c0e1d8fd154a781` remain ancestors. Preserve all concurrent work. Source gaps: streamed PCM026 and graph outcome/recovery027 (separate recorded continuation units), graph authorization/revision audit-event production and the outstanding broader phase/AAI/technology requirements. Do not allocate conflicting migration identities, interpret prior source as runtime acceptance, or reconstruct erased data. Runtime, external dependencies, activation and production deployment remain independently pending. No prohibited validation, CI inspection, migrations or operational actions occurred.


## Streamed PCM caption continuation · 2026-12-15

The exact `captions-stream` graph operation extends finite uncompressed PCM
WAV/AIFF captioning to at most 600 seconds and 32 MiB using an authenticated,
unlinked bounded spool and at most 30 immutable sample ranges. Each range has
one fenced generator attempt, a durable private checkpoint and independently
verified input/output bytes. The existing neural worker and root resource
ledger remain authoritative. The reviewed completion window, deployment,
source version/SHA, ranges, generation limits and private destination all stay
inside the independent exact media authorization; root expiry is never extended.

Next.js, retained Python compatibility, Tauri, SwiftUI and Compose expose exact
review, progress, partial export and 32-cue pages for larger caption histories.
Per-parent limits distinguish legacy 128-cue/16-KiB tracks from the streamed
2,048-cue/256-KiB profile. Generated-track adoption and user text edits preserve
source/timing/receipt identity and require explicit confirmation. Bounded
caption-append transport and temporary container storage are integrated.

Prepared forward migration 026 preserves all original SQL and staging identities.
Source contracts and concrete limits: [STREAMING_PCM_CAPTIONS.md](STREAMING_PCM_CAPTIONS.md). This unit does not enable
compressed long-form audio or continuous video understanding. Controller
outcome/recovery 027 and remaining project/native dependencies are separate
source work. Source implementation, external dependencies, runtime acceptance,
activation and production deployment remain distinct. No prohibited validation,
manual CI, migration application, model activation or deployment was performed.

The preceding semantic-process source is confirmed by fresh Git fetch at remote
`623fcd2893bad8cb2e1db97e61f758c62f2cd603`, tree
`3fe1f884c57fdee5dc1d67ad839a1c9801620dad`, identical to preserved local checkpoint
`0dd79eeae8a050351b235e85eba951aa72a3b369`. The026 client snapshot is staged
separately from concurrent project-board work. Actual 026 delivery identities
will be recorded after confirmed remote delivery; no commit SHA is inferred.

Next source unit: finish 027 cancellation-aware dependency folding, active versus
uncertain attempt classification, retained erasure history and bounded fair
observation-only scans. Continue project task dependencies and retained native
project controls, then remaining media/phase requirements against actual source.


### Concurrent source reconciliation for026

Local source commit `11e86ad9b9dbe5664bb2f9f302e9a4cfc038c892` records the026
implementation before reconciliation. The actual remote branch advanced to
`c7b91bcc30e70c4d4f6cbb3e529aca660e42c008`. Its seven concurrent commits add graph
entitlement discovery restrictions, semantic in-flight source cancellation,
exact local planner/evidence measurement, native workspace audit categories and
bounded local backup recovery-status evidence. All of those source changes and
their continuation records are retained. Graph/media fields and the Rust
caption-append exception merge with the concurrent policy/audit changes.
Uncommitted027 and Tauri project-board files remain outside this026 snapshot.
This is source reconciliation; no runtime acceptance or CI operation occurred.


## Graph outcome and retained attempt continuation · 2026-12-15

Prepared migration027 corrects the existing graph dependency projection, root
outcomes and fair controller scan. Current fenced work remains running;
uncertain local, Gemini and media effects remain blocked for reconciliation,
including after cancellation or expiry. Cancellation markers participate in
partial fan-in readiness. Content-free, append-only attempt tombstones prevent
erased jobs from appearing unadmitted and being replayed under an old grant.
Retained independent provider receipts can still resolve their exact requests;
missing local/media proof does not become a refund or manufactured success.

Bound roots without operation grants may receive the existing bounded advisory
observation. This confers no execution consent. Per-root subtransactions isolate
projection errors while advancing the existing fairness cursor. The018 outer
capability-policy observation filter is preserved. Existing workers, ledgers,
quotas, dispatch fences and human authorization remain authoritative.

Contract, affected files and remaining erased-proof limits: [GRAPH_OUTCOME_RECOVERY.md](GRAPH_OUTCOME_RECOVERY.md).
Source implementation of this unit does not establish runtime acceptance.
Project task dependencies028 and immutable final-synthesis successors029 remain
separate source increments, along with remaining native/data and long-form
compressed-media work. External model/provider dependencies, acceptance,
activation and production deployment stay separate. No tests, verification
builds, lint/type/format checks, browser/database validation, migration replay,
manual CI operations, service activation or deployment were performed.

The026 source delivery is confirmed by actual Git fetch at remote
`e36bfeca365cfd33f3b68684a315992321d7c125`, tree
`39e4207b78c17c86cda0accb642bd73be775a618`, identical to preserved local merge
checkpoint `1a2e80099d7e7c1c8c08ab2c16caf4f0e1d2db98`. Its original local source
checkpoint is `11e86ad9b9dbe5664bb2f9f302e9a4cfc038c892`. The delivery descends
from actual remote `c7b91bcc30e70c4d4f6cbb3e529aca660e42c008` and preserves all
seven concurrent policy, semantic, planner, audit and recovery-source commits.
The current027 snapshot is separate from028/029 and Tauri project/data edits.

Exact next unit: deliver the already written Tauri project board; finish028
backend task dependencies with every retained board client, and029 final-synthesis
successor identity with independent exact model authorization. No whole phase,
AAI follow-up or technology sprint is marked accepted by this source commit.


## Retained desktop project-board continuation · 2026-12-15

Tauri now exposes the existing15 project-board actions through typed native
controls and the fixed Rust-owned library bridge. Explicit reviews bind actor,
workspace, board revision, participants and exact shared artifact content.
Server-returned changes are checked before confirmation; unconfirmed mutations
are not replayed. Private version selection, author-approved replacement,
membership, assignees, due dates, state changes and deletion reuse existing backend
contracts. Visibility and scope changes clear private state and pending reviews.

Source paths, limits and receipt distinctions: [TAURI_PROJECT_BOARDS.md](TAURI_PROJECT_BOARDS.md).
This interface adds no migration or execution authority. Task dependency028 and
Tauri deterministic Data Studio integration remain separate source increments.
Runtime acceptance, native builds/distribution, external activation and deployment
remain pending. No tests, verification builds, checks, browser/database validation,
manual CI operation or runtime activation occurred.

The preceding027 controller delivery is confirmed by actual Git fetch at remote
`efb5817b64417e7fa2a3973410d2f184f7fa3ab0`, tree
`6e0805370b0976d1391f1e9a0e8703c49368c2e0`, identical to preserved local checkpoint
`1912e1ed4bcfd64eab60e5e07804b314a3d1c4f6`. Current project-board source is a
frozen snapshot separate from concurrent028/029 and Tauri Data edits. The next
source units remain project dependency integration, exact final-synthesis
successors and the existing deterministic Data Studio native operation.


## Retained desktop Data Studio continuation · 2026-12-15

Tauri now exposes the existing deterministic CSV profile and local interpretation
through a dedicated fixed Rust bridge selector. Explicit review captures the
complete bounded CSV/question, actor/workspace and output ceiling. The UI displays
the server's profile, exact decimal strings, local output and incomplete task/
usage evidence; visibility and scope changes discard private state and stale
results. The existing artifact draft and version lifecycle handle chosen output.
No native statistics implementation, new backend, grant, importer or provider is
introduced. [Source contract and files](TAURI_DATA_STUDIO.md).

This source increment adds no migration or model artifact. Actual model
availability, runtime acceptance, native build/distribution, activation and
production deployment remain pending. Task dependency028, synthesis successor029,
governance audit030 and remaining source reconciliation continue independently.
No prohibited validation, CI activity, model request or operational action ran.

The preceding Tauri board source is confirmed by actual Git fetch at remote
`db954bd47ed4d2ecb3ee7a565f612f402db4d905`, tree
`4e7e7f7ab9d8f34ce9359c916122e50016555fb9`, identical to preserved local checkpoint
`0baa4996ab2b1bd75585e2414bf81785077fc9b1`. The current Data Studio snapshot is
separate from028 dependency clients and029 graph changes. Board operation count
is15 existing actions;028 adds the sixteenth action `set_dependencies`.


## Project task dependency continuation · 2026-12-15

Prepared migration `20261215002800_project_task_dependencies.sql` adds bounded
prerequisite sets to the existing project tasks and board revision contract.
The authenticated backend derives readiness, unavailable prerequisites, allowed
transitions, dependency-edit permission and discard permission. Exact command
UUIDs bind actor, workspace, board, task, revision, complete prerequisite set and
explicit consent in existing immutable audit history. Changed sets advance the
board once; exact no-ops and idempotent replays have distinct confirmed receipts.
No task edge authorizes agent execution or an external effect.

Next.js, retained Python compatibility forms, Tauri, SwiftUI and Compose now
present those authoritative facts and exact prerequisite reviews. The response
receipt is kept separate from a potentially newer board snapshot. Scope changes
clear private state; native and browser clients fence or cancel stale requests.
Python forms retain CSRF and current-user binding. Source contracts, affected
files and retained limits: [PROJECT_TASK_DEPENDENCIES.md](PROJECT_TASK_DEPENDENCIES.md).

This unit is source implemented; overall source requirements remain incomplete.
Runtime acceptance, external activation, native signing/distribution and
production deployment remain pending. Approved model artifacts and live provider
eligibility remain external dependencies. No tests, builds, checks, browser or
database validation, migration replay, manual CI inspection or runtime activation
were performed. Historical migrations and both66000 originals are unchanged.
Next units: immutable final-synthesis successor029 clients, graph governance
audit030, and bounded neural process supervision with conservative resource release.

The preceding Tauri Data Studio source is confirmed by actual Git fetch at remote
`c82938c32b58de3211e72c52d2391221a3ca3b97`, tree
`99e3c480744d6cee2f59f38ff9ccb2a194145e1e`, identical to preserved local checkpoint
`65f44084cc4e0d8789f48d26e18addaf0d8a7b84`. The current028 commit uses frozen
backend and client snapshots; concurrent029/030 and neural process edits are
separate. The exact next coherent source unit is029 final-synthesis successor
presentation, proposal acceptance, terminal identity and independent fresh model
review across all retained graph clients.

## In-flight source authority for streaming PCM · 2026-12-15

Extend the delivered026 source without changing any reviewed operation, range, resource or database contract. The existing private source resolver is re-read before, every five seconds during, and after the bounded source transfer; current actor/workspace/source version and worker fence must still match. The same existing fenced neural context read guards each consumed PCM socket invocation. On lost or unavailable authority, computation is disconnected, publication is suppressed, and a consumed attempt is conservatively left for existing durable reconciliation rather than replay. Concurrent observed authority loss takes precedence over completed work. The outer guard remains within the exact original grant and job deadlines. Anonymous spools close after the transfer task is cancelled and joined; no native release is inferred from coroutine/socket cancellation. Source files: `apps/core-api/streaming_pcm.py`, `apps/core-api/graph_media_authorization.py`, `apps/core-api/streaming_caption_worker.py`. Applies to Phase16/17, AAI-06/07/09 and S5/S6. Existing026/027/028 and prior source units are preserved. Separate concurrently recorded029 final-synthesis successors and030 governance audit identities remain reserved; no competing migration is introduced. Runtime acceptance and external activation remain pending. No tests, validation commands, CI inspection, migration application or operational actions were performed.

## Graph recovery observability · 2026-12-15

Forward migration `20261215003100_graph_recovery_observability.sql` extends the existing 020 service-only observer using 027's authoritative root uncertainty predicate and retained attempt tombstones. Counts are derived in one statement snapshot. Older roots with unresolved historical proof, receipt uncertainty or retained provider holds remain in the complete candidate population. The v3 identity-free response adds complete reconciliation-required, older reconciliation-required and explicit history-unresolved counts; detailed node states and erased-attempt counts remain bounded samples. Erased historical execution is not treated as current execution or released evidence. The workflow exporter validates the v3 contract and the private operations dashboard shows a separate complete reconciliation alert. Older observer schemas fail closed rather than report missing coverage as zero. Source files: `apps/core-api/graph_observability.py`, `apps/core-api/ops_dashboard.py`. Applies to Phases 13/21, AAI-07/09 and S5/S8. No new execution ledger, scheduler, privilege, data disclosure, or authorization. Preserve 029 and 030 as independently recorded concurrent continuations; 031 follows 027 and does not replace those changes. Runtime acceptance and deployment pending; no verification commands, tests, builds, CI inspection or migration application performed.

## Retained graph outcome presentation · 2026-12-15

Extend 027 and 031 without changing execution authority. The existing Python graph projection distinguishes an erased attempt from a live job: its current execution state is history-erased, its historical state remains separate, and unresolved effects still take precedence. An erased attempt cannot appear ready or have a current job identity. The shared projection is also used by the identity-free operator observer. Next.js, Python compatibility, Tauri, SwiftUI and Compose present authoritative reconciliation reasons, omitted work and historical-attempt evidence separately from live execution. New node approval/preview and single-node cancellation controls are suppressed for erased attempts; branch cancellation and grant revocation remain available under the existing backend contracts. No erased data is reconstructed, no new grant is created and no migration is added. Source: `apps/core-api/graph_routing.py`, `apps/core-api/graph_observability.py`, `apps/web/src/components/app-shell/route-chooser.tsx`, `native/desktop/src/workspace.ts`, `native/apple/Sources/ObjectiveRouting.swift`, `native/android/app/src/main/java/com/thinkframe/mobile/ObjectiveRouting.kt`, `apps/core-api/web_ai.py`. Phase13/20/21, AAI-07/08/09, S5/S7/S8. Concurrent029/030 remain reserved. Runtime acceptance, activation and deployment remain pending. No prohibited validation was run.

### Current objective wait presentation (2026-12-15)

The shared graph read projection exposes bounded, overlapping `objective_waits` derived from authoritative current node states: dependencies, authorization, resources, and released-evidence waits. It does not replace `objective_state`, alter a grant, introduce a durable ledger, or infer eligibility. Settled and expired roots do not acquire new waiting states. Reconciliation still takes precedence for the root; separately waiting branches remain visible. The official Next.js dashboard, Python compatibility profile, Tauri, SwiftUI and Compose consume the same backend facts. Operator metrics expose per-reason **sampled** root counts, which can overlap and must not be summed as a complete candidate count. Source implementation only; no validation, migration application, or runtime acceptance. No migration required; concurrent 029/030 remain reserved.

## Confirmed source continuation checkpoint · 2026-12-15

The current continuation started after the already delivered 026 streamed PCM,
027 graph outcome recovery and 028 project-dependency source at
`49fe04f91849388c7b25c3960b84ab1df322f47d`. Those migrations, the prior
entitlement, semantic, native audit and backup/recovery source, and concurrent
Tauri project/data work are retained.

Independently confirmed on PR #90:

| Commit | Increment |
| --- | --- |
| `f163450315cec09bce556d6e3bf841d0a1411892` | In-flight private PCM transfer and consumed chunk authority fencing, original deadlines and conservative reconciliation. |
| `e4c8d561a8c7e343e0ceb32b273b3426220edc94` | Migration 031, complete retained reconciliation counts, historical uncertainty and identity-free observer v3 with bounded samples. |
| `e5bee59c7cc6c8981914d566e46a1f2c680d0c06` | Retained erased-attempt and root reconciliation presentation across the official Next.js, compatibility Python, Tauri, Apple, Android and operator clients. |
| `74cba88b401ed9a49f6c3d18693cff9a34bc30da` | Shared overlapping current objective waits and sampled per-reason operator counts across those same clients; canonical durable outcomes unchanged. |

The confirmed functional-source head before this documentation checkpoint is
`74cba88b401ed9a49f6c3d18693cff9a34bc30da`, tree
`e4c56c71d4c62f4dd5a05034f0a5e11dc401d5dc`. This checkpoint changes
documentation only. Verify its resulting remote head separately. No historical
acceptance boxes or derived verified-task counts are changed.

029 final-synthesis successor and 030 graph governance audit were already
recorded as separate concurrent working units. Their prepared working source
was not available in this execution, and their delivery was not established.
Do not allocate their identities to another migration or infer their completion.
Reconcile those exact units against the live branch before publication, including
independent final model review, graph authorization/revision audit producers,
and retained native presentation. The 031 observer extends 027, not either
reserved migration. Maintain numerical migration ordering and do not apply or
replay migrations as part of this source continuation.

The overall Phase 04–21, AAI-01–09 and mandatory technology-stack source program
remains incomplete. Continue from the actual branch head with outstanding
neural process supervision/release and remaining phase/AAI/stack requirements
after reconciling the concurrent units. No new testing phase or runtime
acceptance claim is introduced. No tests, builds, lint, formatting or type
checks, browser/database verification, migration application/replay, CI
inspection or triggering, deployment, operations or external activation were
performed. PR #90 remains open, draft, and unmerged.


## Offline neural generator process containment

Source for Phases 16/17/21, AAI-06/07/09 and S5-07/S6-02/S6-03/S8-01/S8-04 now
supervises the bounded image, audio, video and PCM child through process-group
exit and reaping. Complete output frames require confirmed local collection;
uncertain collection prevents new admission on that supervisor. The broker
requires the capability in its private readiness check. Source and limits:
[neural process lifecycle](../operations/NEURAL_PROCESS_LIFECYCLE.md). Runtime acceptance, activation and deployment
remain pending. The next independent checkpoint is a durable single-invocation
barrier and attempt-bound release settlement. Reserved 029/030 are absent from
the fetched branch and no prepared source was present in this workspace. Their
recorded concurrent source still requires reconciliation.

## Attempt-bound neural invocation settlement · source Unit 032

Forward migration `20261215003200_neural_invocation_settlement.sql` and
`apps/core-api/neural_worker.py` fence the ordinary single-invocation generator
path before private socket transfer. The immutable job attempt, worker fence,
route and exact request digest consume one dispatch identity. Any interruption
afterward remains reconciliation-required instead of becoming a retryable
duplicate. Publication uses that same identity and requires the existing
compute allocation plus confirmed local process reaping before atomic artifact
and durable-job settlement. Existing neural-job reads expose bounded dispatch,
release and settlement state. The 026 streaming, video-interval and long-form
paths retain their own checkpoint contracts. Reserved 029/030 remain absent and
unmodified. Source delivery does not establish migration application, runtime
acceptance, activation or production readiness.
