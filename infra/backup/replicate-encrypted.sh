#!/usr/bin/env bash
# Only encrypted, atomically completed dumps. No sync, remote deletion or overwrite.
set -euo pipefail
umask 077
: "${RCLONE_CONFIG:?Supply a restricted archive credential file}"
: "${THINKFRAME_ARCHIVE_PREFIX:?Set a dedicated directory within the archive remote}"
[[ "$THINKFRAME_ARCHIVE_PREFIX" =~ ^[a-zA-Z0-9_-]{1,64}$ ]]
[[ -f "$RCLONE_CONFIG" && ! -L "$RCLONE_CONFIG" ]]
exec rclone copy /var/lib/thinkframe-backups "archive:$THINKFRAME_ARCHIVE_PREFIX" \
  --include '/thinkframe-*-????????T??????Z.media.age' \
  --include '/thinkframe-*-????????T??????Z.dump.age' --immutable --no-traverse \
  --transfers 1 --checkers 2 --retries 2 --low-level-retries 2 --timeout 2m \
  --contimeout 15s --log-level ERROR
