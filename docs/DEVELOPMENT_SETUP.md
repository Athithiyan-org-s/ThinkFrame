# Development setup

The recommended development environment is GitHub Codespaces using the checked-in
`.devcontainer` configuration. It provides the repository's current toolchain:

- Python 3.13 and the pinned Python web/runtime dependencies.
- Node.js 22 and pnpm 10.22.0.
- Go 1.23.2, matching the Go Gateway CI workflow.
- Rust 1.94.0, matching the optional native/polyglot build workflow.
- Terraform 1.11.4 and GitHub CLI.
- Docker Engine and Docker Compose v2 for local Supabase and isolated containers.
- Linux build dependencies for the Tauri desktop target.

The Codespaces bootstrap installs dependencies but does not start services,
run tests, apply migrations, link a hosted Supabase project, download model
weights, provision infrastructure, or deploy anything. GPU training and large
local-model dependencies are intentionally excluded from the default image.

## GitHub Codespaces

1. Open [ThinkFrame-Agent](https://github.com/Athithiyan-org-s/ThinkFrame-Agent).
2. Select **Code → Codespaces → Create codespace** and choose the branch you
   want to work on.
3. Wait for the dev container and `scripts/bootstrap-codex-cloud.sh` to finish.
4. Confirm the installed tools in the terminal:

   ```bash
   python3.13 --version
   node --version
   pnpm --version
   go version
   rustc --version
   terraform version
   docker compose version
   supabase --version
   ```

The bootstrap creates the local `.venv`, installs
`apps/core-api/requirements-web.txt`, installs the frozen pnpm workspace
dependencies, and makes the Supabase CLI available through a Codespaces-local
wrapper. The wrapper uses the npm-supported `npx supabase@2` invocation; it
does not add a dependency or generated credential to the repository.

## Start the local Supabase stack

Codespaces uses Docker-in-Docker. Start the repository's local Supabase project
from the repository root:

```bash
supabase start
supabase status
```

The local ports follow `supabase/config.toml`:

| Service         |  Port |
| --------------- | ----: |
| PostgreSQL      | 55432 |
| Supabase API    | 55433 |
| Supabase Studio | 55434 |
| Mailpit         | 55435 |
| Local SMTP      | 55436 |

Only local Supabase ports are forwarded, and they are configured as private.
Do not change them to public visibility.

The Python-first launcher reads configuration from its parent process
environment. It intentionally rejects Next.js local dotenv files that could
reintroduce credentials into the retained client. Export only the local public
API URL and anon key into the current terminal:

```bash
eval "$(supabase status -o env | grep -E '^(API_URL|ANON_KEY)=')"
export NEXT_PUBLIC_SUPABASE_URL="$API_URL"
export NEXT_PUBLIC_SUPABASE_ANON_KEY="$ANON_KEY"
export SUPABASE_URL="$API_URL"
export SUPABASE_PUBLIC_KEY="$ANON_KEY"
unset API_URL ANON_KEY
```

The command selects only `API_URL` and `ANON_KEY`; it does not import the
local service-role key. Do not paste CLI output, credentials, or terminal
environment dumps into issues, pull requests, logs, or chat.

## Development commands

Application and local runtime:

- `pnpm dev` — Python-first backend with the retained Next.js client.
- `pnpm dev:python` — standalone Python web runtime.
- `pnpm dev:python:client` — Python backend with the retained Next.js client.
- `pnpm dev:legacy` — retained compatibility launcher.

Local database only:

- `pnpm db:start` / `pnpm db:stop` — start or stop local Supabase.
- `pnpm db:reset` — reset the local disposable database and replay local migrations.
- `pnpm db:test` — run local pgTAP tests.
- `pnpm db:lint` — lint the local database.
- `pnpm db:types` — generate local TypeScript database types.

`pnpm db:reset` destroys data in the local Supabase database. It does not
apply migrations to the hosted project. Do not run remote migration or
deployment commands as part of ordinary Codespaces setup.

For the optional GitHub Actions environments and their protection settings,
see [GitHub environments](GITHUB_ENVIRONMENTS.md). For credential handling,
see [environment variables](ENVIRONMENT_VARIABLES.md).

## Existing Codespaces

After pulling a change to `.devcontainer/devcontainer.json` or its Dockerfile,
run **Codespaces: Rebuild Container** from the VS Code command palette. This
rebuilds the environment with the updated toolchain and features.
