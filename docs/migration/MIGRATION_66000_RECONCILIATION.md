# Migration 66000 identity reconciliation

## Source baseline and evidence

Baseline: PR #90, branch `feat/thinkframe-autonomous-integration`, commit `e82383acc7eaaba6ed1a12d354d519f2846a06b9`. It is 32 commits ahead of `bf280224b434f05db0568f661a42fd1647701acb`. Preserve the merged PR #92 repair work.

Two distinct implementations have the historical version `20261214066000`:

| Source | Original Git blob | Dependencies |
| --- | --- | --- |
| `20261214066000_graph_media_nodes.sql` | `a6077c874408bfb8053f8fb7f4a29bd499733b0a` | Existing graph, neural media and provenance contracts through 65100 |
| `20261214066000_gemini_credential_verification.sql` | `cc5eac2b6037067887adce0dbd8c8312468af42f` | Existing Gemini owner connection, Vault binding, account and dedicated BYOK writer role |

The credential migration was introduced by `e82383a`. Its implementation record says prepared-only. A read-only listing of the owner's known AI Agent hosted project on 2026-12-15 returned 16 historical migrations, ending at `20261202162929`; neither 66000 implementation is recorded there. This does not establish the history of a local Supabase instance, another database, or unrecorded manual SQL. No local checkout or local database history is available in this execution environment.

**Do not blindly rename either historical source.** Both original files and all SQL remain unchanged. A canonical repository-wide identity assignment remains blocked on the applicable local history. The offline staging mechanism now resolves the collision only for an explicitly declared empty target or an evidence-identified existing target. Direct replay from the unresolved original directory is not authorized by this record.

## Offline preparation contract

`scripts/stage_migrations.py` performs no database or network operations. It does not apply SQL, repair database history, reset a database, or activate a service. The commands below describe the future operator preparation interface; they were not run during this implementation.

For an independently established empty first-replay target:

```sh
python scripts/stage_migrations.py /path/outside/checkout/staged --empty-database
```

For an existing target with current, complete authorized history evidence:

```sh
python scripts/stage_migrations.py /path/outside/checkout/staged --history /private/path/history.json
```

The modes are mutually exclusive. Without either mode, the known duplicate causes preparation to fail before creating the destination. Unknown collisions, changed collision SQL, occupied output versions, contradictory history and stale evidence also fail closed. No existing destination is overwritten.

The history document uses this shape. Replace the example values with actual evidence; the example is not a history attestation:

```json
{
  "schema": "thinkframe.migration-history.v1",
  "target": "operator-owned target label",
  "observed_at": "CURRENT_UTC_TIMESTAMP_WITH_TIMEZONE",
  "complete": true,
  "migrations": [
    {
      "version": "20261214066000",
      "name": "ORIGINAL_RECORDED_MIGRATION_NAME",
      "source_git_blob_sha": "INDEPENDENTLY_ESTABLISHED_ORIGINAL_SQL_BLOB"
    }
  ]
}
```

The snapshot must include all recorded versions, not only the collision row, and be no more than 24 hours old. For an applied collision, a filename alone does not prove which SQL ran: establish the original source identity from retained deployment evidence or the authorized recorded SQL. Do not manufacture a blob hash merely to satisfy the input schema. The tool checks consistency; it does not independently authenticate the operator's history export.

## Identity mapping

For a declared empty target, or complete history showing no 66000 entry, the offline copy retains graph media at `20261214066000` and stages the credential SQL unchanged at `20261215000100_gemini_credential_verification.sql`.

For a history-proven applied 66000 identity, that implementation keeps its version and SQL. The other, pending implementation is staged unchanged at the reserved unused output version `20261215000100`, using its own suffix. An already recorded forward identity must match the same source. A pending remap cannot be inserted behind a newer applied version without separate reconciliation.

`20261215000100` is reserved for this target-specific staging mapping; do not add an unrelated source migration at that identifier. Dependent forward migrations must follow both implementations in the selected staged inventory. No shared-history rewrite or migration-history repair command is part of this workflow.

The generated `MIGRATION_SOURCE_MANIFEST.json` records each original filename, staged filename, original Git blob, any historical repair source, staged Git blob and raw SHA-256. The historical 28000/29000 repair mechanism and the 40000/42000 forward repairs are retained. An already recorded original is not replaced during staging. A `PREPARATION_INCOMPLETE` sentinel remains if file preparation is interrupted; do not use such a directory.

## Status

Source: history-aware collision preparation implemented; original SQL preserved. Applicable local history: unavailable. Canonical identity reconciliation: pending that evidence. Runtime/migration acceptance: not run. External activation and deployment: pending separate authorization.

No tests, builds, formatting, lint, type checks, migration replay, manual CI inspection, hosted migrations, production changes or paid operations were performed.
