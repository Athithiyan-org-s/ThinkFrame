# Terraform local environment

This is real Docker resource configuration for development/staging, not a cloud hosting decision. A distinct Linux VM/daemon and local Supabase project are required per environment because the existing preview uses fixed host-loopback ports. Select a matching Terraform workspace, provide immutable image digests and a public key, and review a saved plan. Do not apply or start services without explicit owner approval. No production environment, cloud account, public port, privileged credential or paid service is provisioned by the source.

Optional Redis and tools containers have no network and mount only their dedicated socket directories. Provision mode-0700 directories for UID 65532 and approved matching images. Metrics read only a mounted token file. No file contents or privileged secrets are interpolated into Terraform state. Protect state and plans outside Git. Supabase lifecycle, remote infrastructure, image signing, state-backend selection and cloud network/firewall provisioning require a separate hosting decision. This module was not initialized, planned or applied.

## Optional service graph

The HCL module now supports explicit CPU local model selection (GGUF or
Transformers), durable local runs and LangGraph, semantic embeddings and
knowledge ingestion, pure-tool workflows and schedules, exact-content
approval, and private mTLS gRPC. Enable only the needed options. Supply
immutable image digests under their exact service names: local-model,
local-worker, workflow-worker, embeddings, knowledge-worker, grpc-bridge.
Select the appropriate core/worker images with Redis and LangGraph extras
when those options are enabled, and a gRPC-enabled gateway when grpc_tls
is configured. Do not mix a GGUF image with a torch model configuration.
Explicit CUDA placement is available through the accelerator map and the
matching Compose overlays for separately approved NVIDIA hosts.

Use worker_secret_files entries for each selected worker. The file must be
readable only by the appropriate service identity and contain its service-role
JWT; the public core, web and gateway receive no worker secret mount.
Do not put token contents, DSNs or hosted provider credentials in tfvars.
Apply/start still requires a separate owner decision, dedicated local Docker
host, pre-provisioned Supabase and model artifacts. Startup order is not a
readiness guarantee; allow the explicitly selected services to become ready
before submitting work. No Terraform initialization, plan, apply, image
build, deployment or runtime verification was performed.

## Python-primary account integration

Both the Python core and standalone web receive the same caller-authorized read switches and explicit workspace/avatar write settings. The optional `enable_invitations` setting (default false) requires `enable_workspace_writes` and selects loopback manual links only. No hosted mail, inference, privileged credential or external ingress is enabled by these settings. The default stopped-container and separate approval requirements remain unchanged.

### Browser and speech profiles

For the optional browser, set enable_browser and supply an immutable browser image built from the standalone Next source. Its public build variables must match the configured loopback Supabase origin, publishable key and http://127.0.0.1:3010. The separate compatibility web service keeps port 8010. Use a private Linux Docker host.

The optional speech object configures one disposable workspace UUID, approved model manifest SHA-256, model directory, manifest file and dedicated private socket directory. Supply speech-worker and speech-recognizer image digests. The worker uses the core image with Redis support and a worker_secret_files entry named speech-worker. The recognizer uses the isolated CPU inference image with speech.py. The socket directory must be empty at first start, owned by 65532 and isolated from secrets and other services. Configure workflows, tools and the existing private media storage migration before use. See the private speech activation section of the integration record. Worker metrics use the existing secret file on loopback port 8065.

### Private media and Research Studio

Set media_storage to true alongside tools and workflows to use private media without a speech model. The speech profile includes media. The Python web and optional browser clients both receive the storage setting. Use only a disposable Supabase project with private Storage policies.

The citation_workspaces map accepts independent crossref and datacite entries. Each value is one lower-case workspace UUID. Enable these only after the corresponding journal migrations and outbound network and provider terms approval. Each lookup still needs a fresh user grant.

For loopback HTTPS configure enable_browser, the browser-edge image digest and browser_tls. Use a dedicated name such as studio.localhost resolving to 127.0.0.1. Supply absolute host paths for infra/edge/local-browser.cfg and a trusted certificate chain plus private key for that name in one restricted PEM file. The browser image must be built for the exact HTTPS origin on port 9443. Register the corresponding Supabase redirect URLs. Port 3010 is the private upstream. Keep both listeners loopback-only. The production edge configuration binds differently and is unsuitable for this profile.

The optional orcid object needs the separate identity migration, an approved broker login and the registered client ID. Supply dedicated client_secret_file, broker_dsn_file and cursor_secret_file references readable only by the intended service identity. The cursor secret must be 43–128 URL-safe random characters and signs actor-, workspace-, identity-revision- and public-snapshot-bound pagination cursors with a 15-minute lifetime. Each issued cursor is recorded as a one-use digest in the private database. Register the browser origin plus /api/ai/orcid/callback exactly. If the identity service does not accept a local callback, leave orcid unset. The browser and gRPC bridge receive enable flags only. No client secrets are compiled into images. Disable the integration before withdrawing the credentials. Preserve identity history and existing data.

The optional `gemini_objective_plan_ledger` flag is false by default. Enable it only after applying `20261214013000_gemini_objective_plans.sql` through the authorized migration workflow. It stores validated plan revisions separately from planner responses; `durable_jobs` remains the sole execution ledger. It does not relax one-in-flight admission or child consent.

### External artifact consumer

The artifact_delivery object is disabled by default. Activation requires prior authorization for the external destination, local studios, enable_approvals, the artifact-delivery immutable image and the 20261213135000 schema. Configure one workspace UUID, hostname and globally routable pinned IPv4. The worker rejects non-global and multicast addresses. Restrict host egress to the approved database and destination. Provision a dedicated thinkframe_delivery_login role with membership in thinkframe_delivery and a certificate-valid database hostname. Supply its URL in dsn_file and an independent random ASCII signing secret of at least 32 bytes in signing_key_file. The application receives neither secret.

Provision the matching private destination separately. A saved artifact requires exact content review by a different administrator and a subsequent release by the author. The receiver should deduplicate Idempotency-Key and validate the timestamp and HMAC over timestamp, a dot, the delivery ID, a dot and the raw JSON bytes. A 2xx response only records HTTP acceptance. Do not replay a sending or unknown attempt. Revoke pending approvals and stop new author releases before retiring this worker. An existing network request cannot be recalled.

The optional `gemini_parallel_siblings` flag is false by default. Setting it only exposes the two-sibling objective path; admission additionally requires a live operator-configured sibling policy, all five Gemini effect-capacity scopes and separate consent for each exact child. Keep it disabled until migrations `20261214018000` and `20261214020000` have been accepted in a disposable environment and the operator policy is independently configured. Normal hosted execution remains one-in-flight. No hosted migration or activation was performed.

### Dedicated GPU placement

Leave `accelerators` empty for CPU. On a separately approved Linux host with the NVIDIA container runtime registered as `nvidia`, map a selected service name (`local-model`, `neural-generator`, `speech-recognizer` or `training-supervisor`) to the approved full physical `uuid`, `memory_mib` and `lock_file`. Use a pre-existing, read-only regular file named after the UUID with suffix `.lock`. Use the same inode in all external workloads on that device. The module requires a different physical GPU per resident service. Supply immutable CUDA images and independently reviewed device-compatible artifact manifests. GGUF requires explicit positive `layers`. Other models use zero. The runtime limits visibility and the workloads check the device UUID. Memory admission and cooperative process locks provide no hardware VRAM partition. No host setup, runtime registration or activation is automatic.

Offline CUDA training requires the additional Compose training lock overlay and a full physical UUID. New optimizer checkpoints include the UUID and memory ceiling in runtime identity. Earlier CUDA checkpoints without this identity require independent review before any new training. CPU operation is unchanged.

### Managed training source profile

`training` is optional and defaults to null. It selects the existing durable
training broker and an isolated supervisor; it never activates a trained model.
Supply approved immutable image digests named `training-worker` and
`training-supervisor`, an independent `worker_secret_files["training-worker"]`,
and the exact training registry file and its SHA-256. The registry contains at
most sixteen independently reviewed actor/workspace profiles. See
[MANAGED_TRAINING.md](../../../docs/migration/MANAGED_TRAINING.md).

The `profiles`, `socket_dir` and `outputs` entries must be separate pre-existing
private absolute directories for UID65532. Profiles and the inventory are
mounted read-only; only the no-network supervisor can write output and socket
state. The broker has its own database credential and reads the supervisor
socket. Secret values never enter Terraform state. `memory_mib` bounds host
memory from512 through32768MiB, and `storage_bytes` bounds retained trainer
files from1MiB through128GiB. The supervisor reserves profile storage against
this shared root budget and observes actual space; an operator filesystem
quota remains a separate host control. Container CPU time is bounded to four
cores using the provider's documented `cpu_period`/`cpu_quota` settings. See the
[Docker container resource schema](https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs/resources/container).

CPU is the default. A separately selected `training-supervisor` accelerator
publishes the exact UUID and explicit GPU memory ceiling, using the same
pre-existing physical-device lock inode. The profile must fit that ceiling;
allocation is cooperative and does not establish hardware VRAM partitioning.
Private worker metrics use port8068 and the existing operator scrape token.
Training profiles are excluded from inference candidate lists. Keep the exact
registry, input versions and output root while any attempt or retention hold is
unsettled; missing storage never establishes that an execution did not happen.
No Terraform initialization, plan, apply, build, activation or runtime acceptance
was performed for this source addition.
