# PR 90 continuation files

Source changes after 714ee61. The [integration record](INTEGRATION_IMPLEMENTATION.md) explains each commit.


## b689f86 Bind saved objectives to visible document revisions and memory digests at worker authorization

- `apps/core-api/local_api.py`
- `apps/core-api/local_run_api.py`
- `apps/core-api/local_run_contracts.py`
- `apps/core-api/offline_api.py`
- `apps/web/src/app/api/ai/local/route.ts`
- `apps/web/src/components/app-shell/local-workspace.tsx`
- `apps/web/src/lib/local-ai.ts`
- `supabase/migrations/20261213105000_local_knowledge_references.sql`

## 179974e Fence local specialist claims and recover committed replies across coordinator leases

- `apps/core-api/.dockerignore`
- `apps/core-api/Dockerfile`
- `apps/core-api/local_agent.py`
- `apps/core-api/local_run_worker.py`
- `apps/core-api/specialist_worker.py`
- `compose.specialists.yaml`
- `supabase/migrations/20261213104000_local_specialist_leases.sql`

## e2f8e66 Bind optional GitHub public profile OAuth to workspace, verified actor and private Vault broker

- `apps/core-api/.dockerignore`
- `apps/core-api/Dockerfile`
- `apps/core-api/github_profile.py`
- `apps/core-api/grpc_bridge.py`
- `apps/core-api/main.py`
- `apps/web/src/app/api/ai/github/callback/route.ts`
- `apps/web/src/app/api/ai/github/route.ts`
- `apps/web/src/app/app/[module]/page.tsx`
- `apps/web/src/components/app-shell/github-profile.tsx`
- `apps/web/src/components/app-shell/integrations-workspace.tsx`
- `apps/web/src/server/ai/github-profile.ts`
- `services/api-gateway/gateway.go`
- `supabase/migrations/20261213103000_github_profile_connections.sql`

## 428f8c4 Coordinate CUDA workloads and isolate service secrets, logs and backup scheduling

- `apps/core-api/gemini_byok.py`
- `apps/core-api/gemini_live_worker.py`
- `apps/core-api/runtime_vault.py`
- `compose.gemini-secrets.yaml`
- `compose.gpu-lock.yaml`
- `compose.production-ops.yaml`
- `compose.training-lock.yaml`
- `infra/systemd/thinkframe-backup.service`
- `infra/systemd/thinkframe-backup.timer`
- `services/local-inference/Dockerfile`
- `services/local-inference/entrypoint.sh`
- `services/model-training/.dockerignore`
- `services/model-training/Dockerfile`
- `services/model-training/Dockerfile.inference`
- `services/model-training/admission.py`
- `services/model-training/serve.py`
- `services/model-training/train.py`

## f488bd1 Carry authorized workflow evidence into local objectives and add on-device media operations

- `apps/core-api/local_run_api.py`
- `apps/core-api/local_run_contracts.py`
- `apps/core-api/tool_registry.py`
- `apps/web/src/app/api/ai/local/route.ts`
- `apps/web/src/app/app/[module]/page.tsx`
- `apps/web/src/components/app-shell/media-editor.tsx`
- `apps/web/src/components/app-shell/workflow-workspace.tsx`
- `apps/web/src/lib/local-ai.ts`
- `native/desktop/index.html`
- `native/desktop/src-tauri/src/main.rs`
- `native/desktop/src/main.ts`
- `services/tool-sandbox/src/media.rs`

## 727792e Apply workspace daily admissions atomically and report retained job outcomes

- `apps/core-api/grpc_bridge.py`
- `apps/core-api/main.py`
- `apps/core-api/offline_api.py`
- `apps/core-api/usage.py`
- `apps/web/src/app/api/ai/execution-policy/route.ts`
- `apps/web/src/components/app-shell/execution-budget.tsx`
- `apps/web/src/components/app-shell/workspace-usage.tsx`
- `apps/web/src/lib/execution-policy.ts`
- `services/api-gateway/gateway.go`
- `supabase/migrations/20261213102000_workspace_execution_limits.sql`

## 0789608 Version private project assets and support workspace template publication and installation

- `apps/core-api/.dockerignore`
- `apps/core-api/Dockerfile`
- `apps/core-api/grpc_bridge.py`
- `apps/core-api/library_api.py`
- `apps/core-api/main.py`
- `apps/core-api/offline_api.py`
- `apps/web/src/app/api/ai/library/route.ts`
- `apps/web/src/components/app-shell/local-workspace.tsx`
- `apps/web/src/components/app-shell/productivity-workspace.tsx`
- `apps/web/src/components/app-shell/project-library.tsx`
- `apps/web/src/components/app-shell/workflow-workspace.tsx`
- `apps/web/src/lib/library.ts`
- `services/api-gateway/gateway.go`
- `supabase/migrations/20261213101000_workspace_library.sql`

## 5e99911 Index bounded CSV and JSON documents and show live task states on Apple and Android

- `apps/core-api/knowledge_api.py`
- `apps/core-api/knowledge_ingestion.py`
- `apps/core-api/web_ai.py`
- `apps/web/src/components/app-shell/knowledge-workspace.tsx`
- `native/android/app/src/main/java/com/thinkframe/mobile/MainActivity.kt`
- `native/android/app/src/main/java/com/thinkframe/mobile/NativeApi.kt`
- `native/apple/Sources/NativeAPI.swift`
- `native/apple/Sources/ThinkFrameApp.swift`
- `packages/contracts/src/knowledge.ts`

## 172bda5 Permit bounded specialist delegation and one-shot local answer tool grants

- `apps/core-api/local_agent.py`
- `apps/core-api/local_api.py`
- `apps/web/src/app/api/ai/local/route.ts`
- `apps/web/src/components/app-shell/answer-tool.tsx`
- `apps/web/src/components/app-shell/local-workspace.tsx`
- `apps/web/src/components/app-shell/productivity-workspace.tsx`
- `apps/web/src/lib/local-ai.ts`

## 3322d5d Drive hosted objectives from receipt-gated Gemini jobs and shared adaptive plans

- `apps/core-api/.dockerignore`
- `apps/core-api/Dockerfile`
- `apps/core-api/gemini_chat_api.py`
- `apps/core-api/gemini_chat_contracts.py`
- `apps/core-api/gemini_objective.py`
- `apps/core-api/local_agent.py`
- `apps/core-api/offline_api.py`
- `apps/web/src/app/api/ai/gemini-chat/route.ts`
- `apps/web/src/app/app/[module]/page.tsx`
- `apps/web/src/components/app-shell/gemini-workspace.tsx`
- `apps/web/src/lib/gemini-chat.ts`
- `supabase/migrations/20261213100000_gemini_objective_dependencies.sql`

## ec63f1e Reserve private workspace media slots with RLS and manage uploads, exports and removal

- `apps/core-api/offline_api.py`
- `apps/core-api/workflow_api.py`
- `apps/web/src/app/app/[module]/page.tsx`
- `apps/web/src/components/app-shell/media-editor.tsx`
- `apps/web/src/components/app-shell/workflow-workspace.tsx`
- `apps/web/src/lib/workflows.ts`
- `apps/web/src/server/ai/python-workflows.ts`
- `supabase/migrations/20261213112000_private_media_storage.sql`

## f35ce8b Offer authorized local synthesis of released Gemini evidence and native knowledge selection

- `apps/core-api/local_run_api.py`
- `apps/core-api/local_run_contracts.py`
- `apps/web/src/app/api/ai/local/route.ts`
- `apps/web/src/app/app/[module]/page.tsx`
- `apps/web/src/components/app-shell/gemini-workspace.tsx`
- `apps/web/src/lib/local-ai.ts`
- `native/android/app/src/main/java/com/thinkframe/mobile/MainActivity.kt`
- `native/android/app/src/main/java/com/thinkframe/mobile/NativeApi.kt`
- `native/apple/Sources/NativeAPI.swift`
- `native/apple/Sources/ThinkFrameApp.swift`

## bc0b3a7 Provide opt-in monthly workspace statements backed by independent zero-cost receipts

- `apps/core-api/grpc_bridge.py`
- `apps/core-api/offline_api.py`
- `apps/core-api/usage.py`
- `apps/web/src/app/api/ai/workspace-statement/route.ts`
- `apps/web/src/components/app-shell/execution-budget.tsx`
- `apps/web/src/lib/execution-policy.ts`
- `services/api-gateway/gateway.go`
- `supabase/migrations/20261213111000_workspace_statements.sql`

## c87bce6 Organize retained Gemini requests and resume adaptive plans through the compatibility web UI

- `apps/core-api/gemini_chat_api.py`
- `apps/core-api/gemini_chat_contracts.py`
- `apps/core-api/offline_api.py`
- `apps/core-api/web_ai.py`
- `apps/web/src/app/api/ai/gemini-chat/route.ts`
- `apps/web/src/components/app-shell/gemini-workspace.tsx`
- `apps/web/src/lib/gemini-chat.ts`
- `supabase/migrations/20261213110000_gemini_history_index.sql`

## 9047fc0 Expose receipt-gated hosted objectives and per-step consent on SwiftUI and Compose

- `native/android/app/src/main/java/com/thinkframe/mobile/GeminiPanel.kt`
- `native/android/app/src/main/java/com/thinkframe/mobile/NativeApi.kt`
- `native/apple/Sources/GeminiView.swift`
- `native/apple/Sources/NativeAPI.swift`

## 83bd34c Scope full text, vector and agent retrieval to private knowledge collections under RLS

- `apps/core-api/knowledge_api.py`
- `apps/core-api/local_api.py`
- `apps/core-api/local_run_api.py`
- `apps/core-api/local_run_contracts.py`
- `apps/core-api/offline_api.py`
- `apps/web/src/components/app-shell/knowledge-workspace.tsx`
- `apps/web/src/components/app-shell/local-workspace.tsx`
- `apps/web/src/lib/local-ai.ts`
- `packages/contracts/src/knowledge.ts`
- `supabase/migrations/20261213114000_knowledge_collections.sql`

## e1edaea Share delegated plan expansion across released Gemini steps and local checkpoints

- `apps/core-api/gemini_objective.py`
- `apps/core-api/local_agent.py`

## 6ad6419 Lease opted-in GitHub profile reads and admit signed replay-bounded public push hints

- `apps/core-api/.dockerignore`
- `apps/core-api/Dockerfile`
- `apps/core-api/github_profile.py`
- `apps/core-api/github_sync.py`
- `apps/web/src/app/api/ai/github/push/route.ts`
- `apps/web/src/app/api/ai/github/route.ts`
- `apps/web/src/components/app-shell/github-profile.tsx`
- `apps/web/src/server/ai/github-profile.ts`
- `compose.github-profile.yaml`
- `supabase/migrations/20261213113000_github_profile_sync.sql`
