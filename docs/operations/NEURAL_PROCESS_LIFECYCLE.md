# Offline neural generator process lifecycle

The network-disconnected neural generator admits one child at a time. The
regular image, audio and video profiles and the streamed PCM child share the
same Linux supervisor. It launches only the fixed service entrypoints in their
own process groups and installs parent-death protection before computation.
The video encoder inherits that process group and uses the existing pinned
FFmpeg binary. CPU, CUDA, model, artifact and media limits still come from the
registered deployment and approved operation.

IPC input remains capped at 5,700,000 bytes. Child output is read incrementally
and capped at 524,288 bytes, or 16,384 bytes for PCM. The five-second spawn
ceiling and five-second cleanup interval fit within the existing 230-second
single-invocation or 100-second PCM envelope. The existing broker can close
sooner when its own job deadline or grant expires. Disconnect and shutdown stop
the child, with a bounded SIGTERM interval followed by SIGKILL if necessary.
The Linux supervisor reaps adopted descendants and confirms the process group
is gone before it returns a complete output frame or takes another request.

A spawn that cannot be attributed or a process group whose release cannot be
confirmed poisons this supervisor. Its private status advertises uncertainty
and its broker stops claiming work against that inventory. Late spawn cleanup
keeps the original process handle. A supervisor restart, socket failure or
cancelled broker request alone provides no evidence about a prior attempt.
For delegated speech, only a successful reply on the existing separately
supervised CPU speech protocol supplies its own release evidence.

Deploy the new broker and generator images together during separately approved
activation. The broker requires the supervisor capability in the existing
readiness handshake. This source increment changes process containment and
preserves the current artifact publication interfaces and existing 026 attempt
receipts. Durable single-invocation dispatch and settlement, recovery for
ambiguous attempts and user/operator presentation remain open. No migration,
model activation, service startup, runtime validation or deployment was required
for the implementation.
