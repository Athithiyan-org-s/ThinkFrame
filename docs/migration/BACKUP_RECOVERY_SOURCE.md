# Cataloged backup and recovery source

The existing encrypted PostgreSQL/Storage backup entrypoints now share a bounded
Python orchestration helper. This is source implementation only. No backup,
restore, archive transfer, retention deletion, service draining, infrastructure
provisioning or operational validation was performed.

## Implemented lifecycle

- A logical PostgreSQL dump streams directly into age over a verified TLS libpq
  connection. Exact ciphertext size and SHA-256 are recorded. File-backed
  configuration is checked; credential/proxy/loader environment overrides are not
  inherited by subprocesses.
- A private Storage snapshot can include all three current private buckets or the
  explicitly labeled legacy media-only scope. Version 2 preserves bucket
  coverage, exact object keys, lengths and hashes, with the paired database digest.
  Version 1 remains recoverable; historical files are not rewritten.
- A canonical immutable catalog is published last after file/directory sync.
  Operator-declared environment, recovery point, image identities, migration
  inventory digest and reconciliation reference remain distinct from measured
  ciphertext evidence. Unsealed/orphan files are preserved.
- Existing S3/SFTP archive definitions copy only exact catalog members and perform
  a complete ciphertext readback before an archive receipt. A historical receipt
  is not continuous remote-durability evidence. Retrieval requires an independently
  approved catalog digest and a dedicated private destination.
- Local retention uses a concrete 24-hour plan bound to inventory, policy,
  destination and exact removal set. Fresh remote readback precedes deletion.
  A durable intent fences interrupted work; only the same reviewed plan can
  resume. Remote files are never deleted.
- Disposable restoration requires exact loopback target confirmation, reviewed
  dump/key files, an isolated empty database and a fresh private directory.
  Recovery receipts distinguish logical data restoration from original roles,
  ownership, grants, managed platform settings and application activation.
- Child processes have parent-death termination, process-group cleanup,
  address-space/file/CPU limits and a bounded overall deadline. Existing systemd
  definitions add private credential files, task/resident limits and control-group
  termination. None is installed or started by this continuation.

## Limits and operational distinctions

The catalog is bounded to 2 MiB, 2,048 sets and 12,000 directory entries.
A database ciphertext is capped at 32 GiB; Storage is capped at 20,000 objects and
128 GiB, with each bucket's existing object-size ceiling. Retention is bounded by
both set count and bytes. Archive batches expose remaining backlog rather than
claiming a complete copy after only a selected batch.

The helper cannot establish a cross-service PostgreSQL/managed-Storage
transactional freeze, independent hash custody, actual host isolation or complete
managed Supabase recovery. The runbook records these external operational
dependencies. It also preserves erased-source obligations, unresolved provider
effects, original reservations, exact migration history and reviewed immutable
image rollback. Redis remains rebuildable coordination; PostgreSQL remains the
durable authority.

## Source paths and instructions

- `infra/backup/backup_catalog.py`
- `infra/backup/media_snapshot.py`
- `infra/backup/create-encrypted-pg-backup.sh`
- `infra/backup/replicate-encrypted.sh`
- `infra/backup/restore-disposable-pg-backup.sh`
- [Backup source instructions](../../infra/backup/README.md)
- `infra/systemd/thinkframe-backup.service`
- `infra/systemd/thinkframe-archive.service`
- [Drain, recovery and rollback runbook](../operations/BACKUP_RECOVERY_RUNBOOK.md)

This bounded Phase 21 source unit is implemented without a migration or hosted
change. Runtime acceptance, separately provisioned archive/keys/snapshot access,
operational activation and production deployment remain pending. Existing tests
and CI are preserved; no tests, verification builds, lint/format/type checks,
browser/database validation, migration replay or manual CI action was performed.
Semantic process cancellation and streamed PCM media continuation remain the
next independent source units; broad phase/AAI/stack completion is not asserted.

### Local recovery-status projection — 2026-12-15

Extend `infra/backup/backup_catalog.py` with an operator-invoked `recovery-status DIRECTORY [--limit 1..128] [--approved-sha256 DIGEST]` command. It reads the existing bounded catalog inventory under the catalog lock, distinguishes immutable catalog evidence, local member presence/size, invalid catalogs, unsealed ciphertext, incomplete temporary entries, historical archive receipts and interrupted retention intents. Optional exact digest selection measures only the selected local ciphertext and reports nonzero exit on missing/failed verification. No network, decryption, database access, restore, deletion, retention replay or service activation. The report labels source context operator-declared, never treats size checks as integrity proof or historical receipts as current remote durability, and leaves recovery approval and managed-platform acceptance separate. Scope: Phase 21 / AAI-09 / operational source; broad source and runtime acceptance remain open. `infra/backup/README.md`, `docs/operations/BACKUP_RECOVERY_RUNBOOK.md` and `docs/migration/BACKUP_RECOVERY_SOURCE.md` document the existing catalog extension. No command, backup, restore, migration or validation was executed.
