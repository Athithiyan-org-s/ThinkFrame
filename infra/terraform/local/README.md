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
The CUDA profiles remain the explicit Compose path for approved NVIDIA hosts.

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
