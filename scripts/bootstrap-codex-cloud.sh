#!/usr/bin/env bash
# Explicit development environment setup for Linux x86-64 or ARM64.
# No services, tests, migrations, deployments or GPU workloads are started.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
thinkframe_python="${THINKFRAME_SETUP_PYTHON:-python3.13}"
"$thinkframe_python" -m venv .venv
.venv/bin/python -m pip install -r apps/core-api/requirements-web.txt
if command -v corepack >/dev/null 2>&1; then
    corepack pnpm install --frozen-lockfile
else
    npm exec --yes --package pnpm@10.22.0 -- pnpm install --frozen-lockfile
fi
