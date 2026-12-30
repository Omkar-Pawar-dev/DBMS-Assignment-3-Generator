# Build Progress

## Summary Table

| Step | Feature / Task | Branch | Commit SHA | Verification | Push / Deploy Status |
|------|----------------|--------|------------|--------------|----------------------|
| 0 | Baseline README revision | `main` | `bbde8a2` | Existing baseline | Pushed to `origin/main` |
| 1 | `.gitignore`, Railway config (`railway.toml`), dynamic `${PORT:-8000}` in `Dockerfile`, optional TLS in `app/sql_executor.py` | `main` | `8be8ac3` | `py_compile` passed | Pushed to `origin/main`; deployed on Railway (web live; needs MySQL env vars on Railway) |
| 2 | GitHub Actions CI/CD workflow (`.github/workflows/ci-cd.yml`) for `dev` and `main` | `feat/cicd-pipeline` -> `dev` | `f237be1` (merge `26d864c`) | YAML valid; `compileall -q app` passed (`0`) | Local on `dev` (awaiting explicit push approval) |
| 3 | Add `dev`-only handover logs (`PROGRESS.md`, `DECISIONS.md`, `USER_FLOWS.md`) | `docs/handover-logs` -> `dev` | *pending commit* | Markdown review | Local-only on `dev` (excluded from public `main`) |

## Standing Policies

- **Branching:** Never commit feature work directly to `dev` or `main`. Branch `feat/...`, `fix/...`, or `docs/...` off `dev`, verify, commit, and merge `--no-ff` back into `dev`.
- **Push safety:** Never push to `origin` without explicit user permission. Push one step at a time so any CI/CD failure maps to one step.
- **Public `main` cleanliness:** Keep `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` local on `dev` only (do not merge them into public `main`).
- **Deployment:** Railway native GitHub integration + **Wait for CI** toggle (no `RAILWAY_TOKEN` secret required).
- **Environment:** Windows PowerShell 5.1 commands (no `&&`/`||` chaining or assumed POSIX flags).

## Detailed Step Logs

### Step 1 — Railway Deployment Configuration (`8be8ac3`)
- Added `.gitignore` to ignore `__pycache__/`, `*.py[cod]`, and `*$py.class`.
- Updated `Dockerfile` `CMD` to bind uvicorn to `${PORT:-8000}` (fixed Railway 502 Bad Gateway caused by hardcoded `--port 8000`).
- Added `railway.toml` specifying Docker builder and `/health` healthcheck.
- Added optional `MYSQL_SSL_CA` and `MYSQL_SSL_VERIFY_CERT` support in `app/sql_executor.py` (no-op unless `MYSQL_SSL_CA` is set).
- **Verified:** `python -m py_compile app/sql_executor.py` exited `0`.
- **Status:** Pushed to `origin/main` before `dev` branch was created.

### Step 2 — GitHub Actions CI/CD Workflow (`f237be1`, merged as `26d864c`)
- Created `dev` branch from `main` (`8be8ac3`) and branched `feat/cicd-pipeline` off `dev`.
- Added `.github/workflows/ci-cd.yml` triggered on pushes and pull requests to `dev` and `main`.
- Jobs:
  1. `lint-and-build`: Python 3.12, Graphviz + fonts, `pip install -r requirements.txt`, `python -m compileall -q app`, import check for `app.main:app`.
  2. `integration-test`: MySQL 8.0 service container, starts uvicorn, validates `/health`, `/`, and `POST /generate` returns a ZIP containing non-empty `.pdf` and `.svg`.
  3. `docker-build`: Buildx build verification of `Dockerfile` with GitHub Actions cache (`push: false`).
- **Verified:** `yaml.safe_load` returned `YAML_VALID`; `python -m compileall -q app` exited `0`.
- **Status:** Merged `--no-ff` into local `dev`. Not yet pushed to `origin`.

### Step 3 — Handover Logs on `dev`
- Created `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` on `docs/handover-logs` and merged `--no-ff` into `dev`.
- Audited git history against `main` (`8be8ac3`, `bbde8a2`).

## Future Evolution Agenda

- `[ACTIVE]` **Railway MySQL wiring:** Add `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` variable references from the Railway MySQL service to the web service, and confirm `POST /generate` succeeds on the live URL (currently returns `Pipeline error: 2003 (HY000): Can't connect to MySQL server on 'localhost:3306' (111)` until those variables are set).
- `[ACTIVE]` **Enable Railway "Wait for CI":** In Railway web service Settings -> Deploy, enable **Wait for CI** so `main` deploys only after GitHub Actions passes.
- `[ACTIVE]` **Promote `.github/workflows/ci-cd.yml` to `main`:** After `dev` CI passes, promote only the workflow file (without `PROGRESS.md`, `DECISIONS.md`, `USER_FLOWS.md`) to `main` via cherry-pick or PR.
