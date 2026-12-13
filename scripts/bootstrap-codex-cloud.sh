#!/usr/bin/env bash
# Explicit development environment setup for Linux x86-64 or ARM64.
# No services, tests, migrations, deployments, hosted linking or GPU workloads are started.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

thinkframe_python="${THINKFRAME_SETUP_PYTHON:-python3.13}"
if ! command -v "$thinkframe_python" >/dev/null 2>&1; then
    echo "Python 3.13 is required by the ThinkFrame development container." >&2
    exit 1
fi

"$thinkframe_python" -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r apps/core-api/requirements-web.txt

if command -v corepack >/dev/null 2>&1; then
    corepack enable
    corepack prepare pnpm@10.22.0 --activate
else
    npm install --global pnpm@10.22.0
fi
pnpm install --frozen-lockfile

# The Supabase CLI is project-scoped when installed through npm. Keep the
# wrapper outside the repository and invoke the stable v2 CLI through npx.
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/supabase" <<'SUPABASE_WRAPPER'
#!/usr/bin/env bash
set -euo pipefail
exec npx --yes supabase@2 "$@"
SUPABASE_WRAPPER
chmod 0755 "$HOME/.local/bin/supabase"
"$HOME/.local/bin/supabase" --version

printf '\nThinkFrame development toolchain:\n'
python3.13 --version
node --version
pnpm --version
go version
rustc --version
cargo --version
terraform version
docker --version
docker compose version

printf '\nBootstrap complete. Start local Supabase explicitly with: supabase start\n'
