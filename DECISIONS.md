# Architectural & Workflow Decisions

## 2026-12-30 — Hosting: Railway over Render
- **Decision:** Deploy on Railway (Docker web service + MySQL 8.0 service in the same project).
- **Why:** The assignment pipeline in `app/pipeline.py` runs `DROP DATABASE` / `CREATE DATABASE` per submission, which requires server-level MySQL privileges (`root` on Railway). Railway also avoids Render free-tier cold starts and keeps MySQL on a private network without extra SSL setup.
- **Note:** `render.yaml` was removed when switching to `railway.toml`. Optional `MYSQL_SSL_CA` / `MYSQL_SSL_VERIFY_CERT` handling was kept in `app/sql_executor.py` since it is harmless and strictly opt-in.

## 2026-12-30 — Branch Strategy: `dev` -> `main`
- **Decision:** Introduced a `dev` branch off `main` (`8be8ac3`). All feature/fix/docs work branches off `dev` and merges `--no-ff` back into `dev`.
- **Why:** Follows the `coding-with-omkar` workflow so `main` stays clean and deployable.

## 2026-12-30 — Handover Docs Kept Local on `dev`
- **Decision:** Keep `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` on `dev` only, excluded from public `main`.
- **Why:** Keeps the public repository focused on application code while preserving full cross-chat handover context on `dev`.

## 2026-12-30 — CD Mechanism: Railway Native GitHub Integration + Wait for CI
- **Decision:** Use Railway's built-in GitHub auto-deploy gated by **Wait for CI** instead of a `RAILWAY_TOKEN` CLI deploy step in GitHub Actions.
- **Why:** Avoids managing extra secrets while ensuring broken commits never deploy to production.
