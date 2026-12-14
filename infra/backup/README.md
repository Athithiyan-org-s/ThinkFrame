# Backup and recovery boundary

Use the encrypted logical-backup script only against a separately approved PostgreSQL service and with a least-privilege backup identity. Keep the age decryption key separate from the encrypted backup. The script does not create or change a database; it streams the logical dump directly into encryption. Record environment, schema version, image digest and encrypted artifact hash. Supabase managed backups, Auth, Storage object bytes, Vault encryption material and project-level settings require their own owner-approved recovery procedures; a logical database dump is not a complete managed-platform backup.

For restoration, choose a disposable isolated environment, provision the matching extensions/auth roles and use the approved encrypted artifact and verified operator identity. Never restore onto production or run a destructive clean/overwrite without explicit approval. Review tenant isolation, storage references, credential rotation, job reconciliation, and retention before activation. Roll back application services by selecting the previous immutable image set; never automatically reverse a destructive schema migration. No backup or restore has been executed.

## Local disposable restore command

`restore-disposable-pg-backup.sh` is an explicit, Linux-only logical recovery
helper. It accepts only 127.0.0.1, a named `thinkframe_restore_...` database,
the exact confirmation string, a separately recorded encrypted SHA-256,
an operator-owned age identity, a private temporary directory and a private
libpq password file. It refuses nonempty or shared target databases and
restores in one transaction without create, clean, ownership or ACL changes.
It does not create a database or execute against the original service.
Provision a separate exclusive local PostgreSQL cluster/database with the
required roles and extension binaries, and prevent all other clients during
the rehearsal. A loopback port can still be a tunnel: the operator must
confirm that it reaches the disposable instance, not a production server.
The decrypted temporary dump is removed on normal shell exit, but a hard
kill, filesystem snapshots or disk recovery may retain bytes; use encrypted
private storage and manage its lifecycle. Source only; no backup, restore,
database mutation or recovery verification has been performed.

The original grants, role ownership, Supabase Auth/Storage/Vault services
and hosted control plane are not recovered by this helper. They require
separate authorized recovery procedures and acceptance.

## Optional private media pairing

For an approved self-managed recovery point, set THINKFRAME_MEDIA_SNAPSHOT_DIR in the backup service's restricted environment file to an immutable, read-only export of the thinkframe-media bucket. Use the logical key layout workspace UUID / actor UUID / file UUID with the original extension. The backup user needs read access only. Supply a local snapshot with object writes quiesced and coordinate the same recovery point with the database. Do not point the helper at an active store, symlink, database, provider's internal storage layout or arbitrary user directories.

The backup helper uses Linux Python 3.13 and /usr/bin/age. It streams a second encrypted artifact with the encrypted database dump hash inside. It publishes the logical dump only after the companion archive has been created. Maximum 20,000 objects, 32 MiB each and 128 GiB total. The archive timer copies both encrypted suffixes without overwriting existing objects. Record both ciphertext hashes in an independently protected catalog. An interruption may leave an orphaned companion. Never use an unpaired artifact as a complete recovery point.

On a separately approved isolated Linux host, run as an unprivileged user with a private 0700 output directory and a separate 0600 noninteractive age identity. Use the following command only for disposable filesystem recovery.

```bash
python3 -I media_snapshot.py --dump-sha256 "$APPROVED_DUMP_HASH" unpack \
  --archive "$MEDIA_CIPHERTEXT" --media-sha256 "$APPROVED_MEDIA_HASH" \
  --identity "$PRIVATE_AGE_KEY_PATH" --destination "$DISPOSABLE_DIRECTORY" --confirm-disposable
```

Only output containing a RECOVERED receipt is complete. Interrupted recovery can leave private plaintext in the isolated destination. Quarantine it according to the approved retention policy. No object is uploaded, activated or restored into an existing bucket. Managed exports, consistency, catalog custody, secure disposal, quotas and database-to-object reconciliation remain operator responsibilities.

## Optional timer freshness

On an approved Linux backup host install thinkframe-backup-status.conf as a tmpfiles.d rule and each selected freshness.conf under its matching service drop-in directory. The backup account owns a separate 0711 status directory. Only empty timestamps belong there. Keep dumps, credentials and recovery keys elsewhere. Install the drop-ins after provisioning that directory. Use a host filesystem with high-resolution timestamps.

Enable compose.backup-metrics.yaml with the private metrics or production operations overlay. Only enable THINKFRAME_ARCHIVE_MARKERS when also using the archive timer. In Terraform production select backup_monitoring equal to backup or backup-and-archive on the same host. The core sees only the status directory mounted read-only. It reports the most recent local completion time, running state, failure, stale completion, overdue work and invalid marker state through its existing loopback bearer endpoint. The private dashboard flags a missing completion within 27 hours or an operation exceeding two hours. Until the first completed run a missing marker is expected. Clock drift and service interruptions can make timestamps inconclusive. The archive marker reflects the local copy command exit only. It cannot establish remote durability, coverage, authenticity or restorability. Disable monitoring and unmount the directory before removing the optional drop-ins.
