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

## 2026-12-30 — CD Mechanism: Automated `dev` -> `main` Production Promotion + Railway CD
- **Decision:** On `push` to `dev`, after `lint-and-build`, `integration-test`, and `docker-build` all pass, the `promote-to-main` job copies the tree from `origin/dev` onto `main`, strips dev-only paths (`PROGRESS.md`, `DECISIONS.md`, `USER_FLOWS.md`, `SPEC.md`, `.cursor`, `tests`, local helper scripts), commits only when production files differ, and pushes `origin main`.
- **Why:** Keeps all dev/agent docs intact on local & online `dev`, keeps `main` strictly production-ready, and automates promotion with zero manual cherry-picking.
- **Note on `GITHUB_TOKEN`:** GitHub Actions does not trigger a second workflow run when `GITHUB_TOKEN` pushes to `main`. By default Railway deploys `main` immediately because `dev` CI already gated the promotion; adding an optional `PROMOTE_TOKEN` secret (fine-grained PAT with `contents: write`) enables a second Actions run on `main` as well.

## 2026-12-30 — No Localhost / Default Credential Fallbacks on `main`
- **Decision:** Keep local dev defaults (`localhost`, `3306`, `root`, `rootpass`) in `app/sql_executor.py` and `docker-compose.yml` on `dev` only. During `promote-to-main`, strip `docker-compose.yml`, rewrite `app/sql_executor.py` on `main` to require `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_PASSWORD` (raising `RuntimeError` if missing), compile-check, and fail promotion if `localhost`, `rootpass`, or `127.0.0.1` appears anywhere in `app/`.
- **Why:** Local development stays zero-friction on Omkar's device while production `main` fails loudly and securely instead of silently falling back to `localhost` or default credentials.

## 2026-12-30 — Seed-Only Deterministic Randomization (SHA-256)
- **Decision:** Replace `hash(name|roll|class|timestamp)` with `SHA-256(seed_key)` so only the customizable `seed` controls domain selection (50 domains), mock data, and connection ID.
- **Why:** Python's built-in `hash()` is randomized per process and timestamps prevented replication. SHA-256 guarantees identical seeds produce identical outputs across restarts while fresh random seeds default on every page load for uniqueness.

## 2026-12-30 — Data-Driven Domain Registry (`app/domains_data/*.json`)
- **Decision:** Split the 2,095-line monolithic `app/domains.py` into per-domain JSON files under `app/domains_data/<key>.json`, auto-loaded and validated at startup and via `python -m app.domains` in CI.
- **Why:** Adding a new domain now only requires dropping in one small JSON file (no touching Python code or hardcoded `== 50` assertions), while keeping `DOMAIN_SCHEMAS` and all helper APIs unchanged for the rest of the app.

## 2026-12-30 — Custom User Schemas & Direct-to-`dev` GitHub Actions Save
- **Decision:** Add `Custom schema…` in the existing Domain dropdown supporting visual Builder, JSON paste/upload, and SQL `CREATE TABLE` paste—all normalized/validated server-side without mutating global `DOMAIN_SCHEMAS`. When the user ticks **Save your schema to the public repository**, the backend triggers `.github/workflows/save-schema.yml` (`workflow_dispatch`) using a server-side `GITHUB_TOKEN` (fine-grained PAT with `Actions: Read and write`), committing valid new schemas directly to `dev` (never overwriting existing domains).
- **Why:** Keeps the main screen uncluttered, avoids exposing credentials to the browser, degrades gracefully (`skipped_no_token`) when `GITHUB_TOKEN` isn't configured, and uses `dev` as the single gated source of truth before promotion to `main`.

## 2026-12-30 — Light Theme: Warm Ivory & Forest Sage
- **Decision:** Replace the dark charcoal UI with a light editorial palette (sunlit `#faf9f6` paper background, crisp white card, `#0f766e` forest-sage accents, `Instrument Serif` + `Plus Jakarta Sans` + `JetBrains Mono`).
- **Why:** User preferred a bright, refined aesthetic over the dark theme while keeping the single-column centered layout uncluttered.

## 2026-12-30 — In-Process FIFO Queue for Low-RAM/CPU Deployment
- **Decision:** Throttle `POST /generate` through an async in-process FIFO queue (`MAX_CONCURRENT_JOBS=1`, `MAX_QUEUE_SIZE=20`, `QUEUE_WAIT_TIMEOUT_SECONDS=180`), run the heavy sync pipeline in `asyncio.to_thread(...)`, and expose `GET /queue/status?ticket_id=...` for live UI position/ETA updates.
- **Why:** Prevents concurrent MySQL/Faker/Graphviz/FPDF2 runs from spiking RAM/CPU on constrained hosting without adding Redis or extra worker services. Over-capacity requests return `503` with `Retry-After: 15` instead of crashing the container.

## 2026-12-30 — Full UX Polish & Removing Runtime Tailwind CDN
- **Decision:** Replace `cdn.tailwindcss.com` with a standalone Warm Ivory & Forest Sage CSS file (`app/static/styles.css` mounted at `/static`), tuck Seed/Domain inside a collapsible **Customize** disclosure, move Custom Schema editing into a wide `<dialog>` with plain-English types, visual FK dropdowns, and an unsaved-draft guard, add a post-download receipt state, and preview the PDF/ER outputs inside **How it works**.
- **Why:** Follows `coding-with-omkar` §5 (uncluttered primary screen, plain-English controls, draft guards) and eliminates runtime JS CSS compilation on slow campus/mobile networks.

## 2026-12-30 — Client-Side ZIP Splitting (No Extra Server Runs)
- **Decision:** Let users choose **Single ZIP archive (.zip)** or **Two separate files (.pdf + .svg)** entirely client-side via `DataView` + `DecompressionStream("deflate-raw")`, and offer one-click **Download PDF / ER SVG / ZIP** buttons on the Receipt screen.
- **Why:** Keeps low-RAM/CPU hosting untouched—never runs MySQL twice or stores extra artifacts server-side. Falls back cleanly to `.zip` on older browsers.
