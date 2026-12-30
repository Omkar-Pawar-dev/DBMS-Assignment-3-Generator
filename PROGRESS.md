# Build Progress

## Summary Table

| Step | Feature / Task | Branch | Commit SHA | Verification | Push / Deploy Status |
|------|----------------|--------|------------|--------------|----------------------|
| 0 | Baseline README revision | `main` | `bbde8a2` | Existing baseline | Pushed to `origin/main` |
| 1 | `.gitignore`, Railway config (`railway.toml`), dynamic `${PORT:-8000}` in `Dockerfile`, optional TLS in `app/sql_executor.py` | `main` | `8be8ac3` | `py_compile` passed | Pushed to `origin/main`; deployed on Railway (web live; needs MySQL env vars on Railway) |
| 2 | GitHub Actions CI/CD workflow (`.github/workflows/ci-cd.yml`) for `dev` and `main` | `feat/cicd-pipeline` -> `dev` | `f237be1` (merge `26d864c`) | YAML valid; `compileall -q app` passed (`0`) | Local on `dev` (awaiting explicit push approval) |
| 3 | Add `dev`-only handover logs (`PROGRESS.md`, `DECISIONS.md`, `USER_FLOWS.md`) | `docs/handover-logs` -> `dev` | `6266954` (merge `4e0b2fc`) | Markdown audit | Local-only on `dev` (excluded from public `main`) |
| 4 | Auto-promote production-only files from `origin/dev` to `main` after CI passes | `feat/auto-promote-dev-to-main` -> `dev` | `3682447` (merge `d3b6da9`) | YAML valid; `test-and-merge.ps1` passed | Pushed to `origin/dev` |
| 5 | Strip local `localhost`/`rootpass` fallbacks & `docker-compose.yml` during promotion to `main` | `fix/strip-prod-fallbacks` -> `dev` | `cac37bb` (merge `a92ad8a`) | YAML valid; patcher dry-run passed | Local on `dev` (awaiting push) |
| 6 | Remove `--no-cache-dir` in CI so `actions/setup-python` pip cache populates cleanly | `fix/ci-pip-cache` -> `dev` | `61e56a5` (merge `7c71af9`) | YAML valid | Local on `dev` (awaiting push) |
| 7 | Upgrade UI/UX with 3D animations, transitions, interactive guide, and accessible form validation | `feat/ui-ux-3d-guide` -> `dev` | *pending commit* | HTML/JS syntax & fallback guard check | Local on `dev` (awaiting explicit push approval) |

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

### Step 3 — Handover Logs on `dev` (`6266954`, merged as `4e0b2fc`)
- Created `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` on `docs/handover-logs` and merged `--no-ff` into `dev`.
- Audited git history against `main` (`8be8ac3`, `bbde8a2`).

### Step 4 — Auto-Promote Production Files (`dev` -> `main`) (`3682447`, merged as `d3b6da9`)
- Added `promote-to-main` job to `.github/workflows/ci-cd.yml` (plus `concurrency` group).
- Runs only on `push` to `dev` after `lint-and-build`, `integration-test`, and `docker-build` all pass.
- Syncs the tracked tree from `origin/dev` onto `main`, removes dev-only paths (`PROGRESS.md`, `DECISIONS.md`, `USER_FLOWS.md`, `SPEC.md`, `.cursor`, `tests`, `scripts/test-and-merge.ps1`, `scripts/push-dev.ps1`), commits only if production files changed, and pushes `origin/main`.
- Uses `secrets.PROMOTE_TOKEN || github.token` so it works immediately without extra secrets and upgrades cleanly if a PAT is added to trigger a separate Actions run on `main`.
- Local offline helper `scripts/test-and-merge.ps1` stays excluded via `.git/info/exclude`.
- **Pushed:** `d3b6da9` -> `origin/dev`.

### Step 5 — Strip Local Fallbacks on `main` (`cac37bb`, merged as `a92ad8a`)
- Updated `promote-to-main` in `.github/workflows/ci-cd.yml` to:
  1. Remove `docker-compose.yml` from `main` (local `rootpass`/`localhost` config stays on `dev` only).
  2. Replace `localhost`/`3306`/`root`/`rootpass` defaults in `app/sql_executor.py` on `main` with strict required environment variable checks raising `RuntimeError` if any of `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` is missing.
  3. Compile `app/sql_executor.py` and fail promotion if `localhost`, `rootpass`, or `127.0.0.1` appears anywhere in `app/`.
- `dev` keeps the local fallbacks and `docker-compose.yml` untouched so running locally on Omkar's device still works out of the box.

### Step 6 — Fix CI pip cache warning (`61e56a5`, merged as `7c71af9`)
- Removed `--no-cache-dir` from both `pip install` steps in `.github/workflows/ci-cd.yml` so `/home/runner/.cache/pip` is populated and reused by `actions/setup-python@v5` (`cache: "pip"`).

### Step 7 — UI/UX Upgrade with 3D Animations & Guide
- Redesigned `app/templates/index.html` with:
  - Ambient 3D perspective grid floor, floating aurora orbs, and spinning 3D SQL/ER/DB cube emblem (`transform`/`opacity` only, wrapped in `@media (prefers-reduced-motion: no-preference)`).
  - Visible **Pause/Play 3D Motion** toggle in the header (WCAG 2.2.2) defaulting to paused when reduced motion is preferred.
  - Pointer-tracking 3D tilt form card with specular glare, tactile 3D submit button, entrance transitions, and 3D hover lift on guide step cards.
  - Accessible post-interaction form validation (`:user-invalid` / `:user-valid`, hints above inputs, synced `aria-invalid` + `aria-describedby` + polite live announcer).
  - `fetch("/generate")` blob download flow with animated stage progress bar and inline success/error banners.
  - Split-column guide featuring a 4-step pipeline timeline and smooth native `<details>`/`<summary>` accordion (ZIP structure, 18 SQL tasks, determinism, tips).
- Updated `USER_FLOWS.md` to match the new UI/UX flows.

## Future Evolution Agenda

- `[ACTIVE]` **Railway MySQL wiring:** Add `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` variable references from the Railway MySQL service to the web service, and confirm `POST /generate` succeeds on the live URL (currently returns `Pipeline error: 2003 (HY000): Can't connect to MySQL server on 'localhost:3306' (111)` until those variables are set).
- `[ACTIVE]` **Set GitHub Actions permissions:** Ensure **Settings → Actions → General → Workflow permissions** is set to **Read and write permissions** so `promote-to-main` can push to `main`.
- `[ACTIVE]` **Railway CD trigger:** Because pushes made by `github.token` do not re-trigger GitHub Actions on `main`, either keep **Wait for CI** OFF on Railway (since `dev` CI already gates every push to `main`) or add a `PROMOTE_TOKEN` fine-grained PAT secret if you also want a second CI run on `main`.
- `[ACTIVE]` **First `dev` push:** Run `.\scripts\test-and-merge.ps1` or approve pushing `dev` to `origin/dev` to trigger the full pipeline (`dev` CI -> promote to `main` -> Railway CD).
