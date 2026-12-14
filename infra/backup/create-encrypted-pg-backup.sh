#!/usr/bin/env bash
# Operator-invoked only. Read-only logical backup; never prints credentials.
set -euo pipefail
umask 077
if [[ $# != 3 ]]; then
  echo "Usage: $0 <approved-pg-service-name> <existing-private-output-dir> <age-public-recipient>" >&2
  exit 2
fi
service="$1"
directory="$2"
recipient="$3"
[[ "$service" =~ ^[A-Za-z0-9_-]{1,64}$ ]]
[[ -d "$directory" && ! -L "$directory" ]]
[[ "$recipient" =~ ^age1[a-z0-9]{20,100}$ ]]
: "${PGSERVICEFILE:?Use a private libpq service configuration}"
: "${PGPASSFILE:?Use a private libpq password file}"
[[ -f "$PGSERVICEFILE" && ! -L "$PGSERVICEFILE" && -f "$PGPASSFILE" && ! -L "$PGPASSFILE" ]]
unset PGPASSWORD
command -v pg_dump >/dev/null
command -v age >/dev/null
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
target="$directory/thinkframe-$service-$stamp.dump.age"
temp="$(mktemp "$directory/.backup.XXXXXXXX")"
trap 'rm -f -- "$temp"' EXIT
pg_dump --dbname="service=$service" --format=custom --no-password | age --encrypt --recipient "$recipient" --output "$temp"
[[ -s "$temp" ]]
# The caller supplies an immutable read-only export from the same recovery
# point. Publish the dump last so a missing media export cannot pass as a pair.
if [[ -n "${THINKFRAME_MEDIA_SNAPSHOT_DIR:-}" ]]; then
  dump_hash="$(sha256sum -- "$temp")"
  /usr/bin/python3 -I "$(dirname -- "$0")/media_snapshot.py" \
    --dump-sha256 "${dump_hash:0:64}" pack --source "$THINKFRAME_MEDIA_SNAPSHOT_DIR" \
    --output "${target%.dump.age}.media.age" --recipient "$recipient"
fi
# Atomic creation without overwriting a prior backup.
ln -- "$temp" "$target"
sha256sum -- "$target"
