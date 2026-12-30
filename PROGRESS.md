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
| 7 | Upgrade UI/UX with 3D animations, transitions, interactive guide, and accessible form validation | `feat/ui-ux-3d-guide` -> `dev` | `f256970` (merge `90e12b5`) | `NO_FALLBACK_LEAK`; `node --check` passed | Local on `dev` (superseded by Step 8) |
| 8 | Declutter UI to minimal centered 3D card + on-demand `<dialog>` guide + refined charcoal/emerald palette | `fix/minimal-3d-ui` -> `dev` | `480dc36` (merge `a618254`) | `NO_FALLBACK_LEAK`; `node --check` passed | Pushed to `origin/dev` (promoted to `main` as `fea368e`) |
| 9 | Expand domains 30 -> 50 and switch randomization strictly to customizable SHA-256 `seed` + Randomize button | `feat/custom-seed-and-50-domains` -> `dev` | `5de2b83` (merge `8c23c26`) | `compileall`, 50-domain schema check, `node --check` | Local on `dev` (awaiting push) |
| 10 | Add optional specific Domain selector alongside seed randomization | `feat/optional-domain-selector` -> `dev` | `1744116` (merge `82c2d70`) | `compileall`, `app.main:app` import, `node --check` | Pushed to `origin/dev` |
| 11 | Split 50 domains into auto-discovered `app/domains_data/*.json` + built-in validator (`python -m app.domains`) wired into CI | `refactor/domain-json-registry` -> `dev` | `baa772e` (merge `3106822`) | `compileall`, `python -m app.domains` (50/50 valid), YAML valid, fallback scan | Local on `dev` (awaiting push approval) |
| 12 | Custom schema option (Builder / JSON / SQL) + optional "Save your schema to the public repository" checkbox triggering `save-schema.yml` on `dev` | `feat/custom-schema-and-save` -> `dev` | `0a80623` (merge `a7f8199`) | `compileall`, `python -m app.domains`, custom schema parser tests, workflow YAML, `node --check`, fallback scan | Local on `dev` (awaiting push approval) |
| 13 | Light-theme landing page redesign (Warm Ivory & Forest Sage editorial hero + floating white card) | `fix/light-ivory-theme` -> `dev` | `23ff312` (merge `929cd9c`) | `node --check`, Jinja render check, ID/fallback check | Local on `dev` (awaiting push approval) |
| 14 | Refresh `README.md` with updated features, 50 JSON domains, custom schemas, seed-only randomization, CI/CD, and Railway env vars | `docs/readme-refresh` -> `dev` | `8e2a617` (merge `24f768e`) | Markdown link/content audit | Local on `dev` (awaiting push approval) |
| 15 | Add in-process FIFO generation queue (`MAX_CONCURRENT_JOBS=1`) + `GET /queue/status` + live UI queue position | `feat/generation-queue` -> `dev` | `5000b9c` (merge `042d41b`) | `compileall`, FIFO/overflow/cancel async tests, `node --check`, fallback scan | Pushed to `origin/dev` |
| 16 | Full UX polish: standalone CSS (no Tailwind CDN), streamlined card + collapsible customize panel, Copy Seed, live idle queue status, post-download receipt, roomy custom schema `<dialog>` with plain-English builder/FK picker/draft guard, and PDF/ER preview in guide modal | `feat/ux-polish-complete` -> `dev` | `bbe24c3` (merge `2e0139f`) | `compileall`, `python -m app.domains` (51/51), `node --check`, CSS brace check, Jinja render, fallback scan | Local on `dev` (awaiting push approval) |
| 17 | Add client-side option to download as single `.zip` or two individual files (`.pdf` + `.svg`) + receipt download buttons | `feat/download-zip-or-individual` -> `dev` | `05c610d` (merge `afb1a62`) | `node --check`, real Python `ZIP_DEFLATED` extraction test via Node, Jinja render | Local on `dev` (awaiting push approval) |
| 18 | Move "How it works" to top-right header pill and add understated footer "Privacy & Terms" modal (data privacy + responsible use disclaimer) | `feat/privacy-and-header-guide` -> `dev` | `bf19a56` (merge `deed1d5`) | `node --check`, header/footer separation & Jinja render check | Local on `dev` (awaiting push approval) |
| 19 | Add live pre-download PDF & ER Diagram preview modal (wide `<dialog>` with Blob URL iframe/SVG tabs + zero extra server runs) | `feat/pdf-preview-modal` -> `dev` | *pending commit* | `node --check`, all 78 `getElementById` checks & Jinja render | Local on `dev` (awaiting push approval) |

## Standing Policies

- **Branching:** Never commit feature work directly to `dev` or `main`. Branch `feat/...`, `fix/...`, or `docs/...` off `dev`, verify, commit, and merge `--no-ff` back into `dev`.
- **Push safety:** Never push to `origin` without explicit user permission. Push one step at a time so any CI/CD failure maps to one step.
- **Public `main` cleanliness:** Keep `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` local on `dev` only (do not merge them into public `main`).
- **Deployment:** Railway native GitHub integration + **Wait for CI** toggle (no `RAILWAY_TOKEN` secret required).
- **Log updates:** Update `PROGRESS.md`, `DECISIONS.md`, and `USER_FLOWS.md` proactively without asking first (while keeping them `dev`-only).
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

### Step 7 — UI/UX Upgrade with 3D Animations & Guide (`f256970`, merged as `90e12b5`)
- Redesigned `app/templates/index.html` with a two-column layout, 3D background grid, floating orbs, tilt card, and accordion guide.
- **Feedback:** Too cluttered and generic slate/blue palette; superseded by Step 8.

### Step 8 — Minimal 3D UI & Refined Charcoal/Emerald Palette (`480dc36`, merged as `a618254`)
- Decluttered `app/templates/index.html` to a single centered glass card with generous breathing room.
- Replaced noisy background orbs/grid/two-column layout with a refined deep charcoal-obsidian canvas (`#0b0d10` -> `#12151b`), hairline graphite card, warm ivory text, and crisp emerald accents (`#10b981` / `#34d399`).
- Kept subtle 3D polish: delicate spinning wireframe cube mark, gentle pointer tilt (`±6deg`), and tactile 3D emerald button.
- Moved the guide into a clean on-demand native `<dialog>` modal opened from **How it works** below the card.
- Kept accessible `:user-invalid` validation, polite live region announcer, motion pause/play toggle, and `fetch("/generate")` blob download progress bar.
- Updated `USER_FLOWS.md` to reflect the new layout.
- **Pushed:** `a618254` -> `origin/dev` (auto-promoted to `origin/main` as `fea368e`).

### Step 9 — 50 Domains & Seed-Only Randomization (`5de2b83`, merged as `8c23c26`)
- Added 20 new distinct domains in `app/domains.py` (`sports_league`, `podcast`, `coworking`, `bakery`, `auto_repair`, `salon`, `railway`, `weather`, `gaming`, `charity`, `law_firm`, `dental`, `laundry`, `aquarium`, `solar`, `florist`, `coding_bootcamp`, `vineyard`, `astronomy`, `food_delivery`) -> **50 domains total**.
- Replaced timestamp + process-randomized `hash()` seeding in `app/faker_data.py` with deterministic `SHA-256` (`derive_seed_from_key` + `generate_random_seed_key`).
- Updated `run_pipeline` (`app/pipeline.py`) and `POST /generate` (`app/main.py`) so domain selection, mock data, and `connection_id` depend **strictly** on `seed` (name, roll number, and class never affect generation). Returns `X-Generation-Seed` response header.
- Updated `app/templates/index.html` with a **Seed** field defaulting to a fresh random seed (`crypto.getRandomValues`) on every page load, a **Randomize** button, the note *"Keep this seed if you want to replicate these results next time."*, and `50 domains · 18 SQL tasks`.

### Step 10 — Optional Specific Domain Selector (`1744116`, merged as `82c2d70`)
- Added `_domain_options()` helper in `app/main.py` passing all 50 sorted `(key, display_name)` domains to `index.html`.
- Added optional `domain_key: str = Form("")` to `POST /generate` (validates against `DOMAIN_SCHEMAS` returning `400` if invalid; passes `domain_key or None` to `run_pipeline`).
- Added a clean optional **Domain** `<select>` in `app/templates/index.html` defaulting to **Random (from seed)**.
- Also set local `dev` upstream tracking ref to `origin/dev`.
- **Pushed:** `82c2d70` -> `origin/dev`.

### Step 11 — Data-Driven Domain Registry (`baa772e`, merged as `3106822`)
- Exported all 50 domain schemas from the 2,095-line monolithic `app/domains.py` into individual JSON files under `app/domains_data/<key>.json`.
- Replaced `app/domains.py` with a compact auto-discovery loader (`load_domains()`), full schema validator (`validate_domain()` / `validate_all_domains()`), and CLI entry point (`python -m app.domains`), preserving all existing public exports (`DOMAIN_SCHEMAS`, `get_all_tables`, `get_insert_order`, `get_delete_order`, `get_main_tables`, `get_domain_keys`).
- Removed the hardcoded `assert len(DOMAIN_SCHEMAS) == 50` and fixed stale `"Thirty"` / `"30 distinct logical databases"` comments so adding a new domain only requires dropping a single JSON file into `app/domains_data/`.
- Added `Validate domain JSON schemas` (`python -m app.domains`) to the `lint-and-build` job in `.github/workflows/ci-cd.yml`.

### Step 12 — Custom Schema Option & GitHub Actions Save (`0a80623`, merged as `a7f8199`)
- Added `app/custom_schema.py` supporting `builder`, `json`, and `sql` (`CREATE TABLE`) parsing/normalization into `app/domains_data/` format, strict `validate_domain()` checks, and server-side `dispatch_save_schema_workflow()` (via GitHub REST API `workflow_dispatch`, safely returning `skipped_no_token` if `GITHUB_TOKEN` is unset).
- Added optional `domain` parameter to `populate_all_tables()` (`app/faker_data.py`) and `custom_domain` parameter to `run_pipeline()` (`app/pipeline.py`) so custom schemas run in isolation without mutating global `DOMAIN_SCHEMAS`.
- Updated `POST /generate` (`app/main.py`) to handle `domain_key="__custom__"`, accept `custom_schema`, `custom_schema_mode`, `custom_schema_name`, and `save_schema`, and return `X-Domain-Key` and `X-Schema-Save-Status` headers.
- Added `.github/workflows/save-schema.yml` (`workflow_dispatch`) to validate the domain key & JSON via `python -m app.domains`, write `app/domains_data/<domain_key>.json` (no overwrites), and commit/push directly to `dev`.
- Updated `app/templates/index.html` to add `Custom schema…` in the **Domain** selector, revealing a compact **Builder | JSON | SQL** editor (with sample loaders & `.json` file upload) plus the **Save your schema to the public repository** checkbox.
- Updated `USER_FLOWS.md` and `DECISIONS.md`.

### Step 13 — Warm Ivory & Forest Sage Light Theme (`23ff312`, merged as `929cd9c`)
- Replaced the dark charcoal theme in `app/templates/index.html` with a sunlit warm ivory paper background (`#faf9f6`, faint dot grid & soft ambient washes), crisp white elevated card, warm alabaster inputs, and deep forest-sage accents (`#0f766e` / `#047857`).
- Upgraded typography with `Instrument Serif` (editorial hero headline), `Plus Jakarta Sans` (body/UI), and `JetBrains Mono` (seed/schema fields).
- Kept a single spacious centered hero above the floating card with a refined 3D cube badge, dynamic `{{ domains|length }}` eyebrow pill, 2-column Roll Number/Class row, and full parity for validation, custom schemas, GitHub save checkbox, guide modal, and motion pause toggle.

### Step 14 — README Refresh (`8e2a617`, merged as `24f768e`)
- Redesigned `README.md` with centered hero/badges, quick-nav links, updated feature highlights (50 JSON domains, seed-only SHA-256 randomization, custom schemas via Builder/JSON/SQL, GitHub Actions save workflow, Warm Ivory & Forest Sage UI), Mermaid pipeline diagram, compact 2-column 18-task SQL table, project tree, Railway env vars table, and `dev` -> `main` CI/CD flow.

### Step 15 — In-Process FIFO Generation Queue (`5000b9c`, merged as `042d41b`)
- Added `app/job_queue.py` (`GenerationQueue`) with defaults tuned for low-RAM/CPU public deployment (`MAX_CONCURRENT_JOBS=1`, `MAX_QUEUE_SIZE=20`, `QUEUE_WAIT_TIMEOUT_SECONDS=180`), rolling ETA estimation, overflow rejection (`QueueFullError` -> `503` + `Retry-After: 15`), timeout (`504`), and cancellation cleanup.
- Updated `app/main.py` to run the synchronous MySQL/PDF/SVG/ZIP pipeline inside `asyncio.to_thread(...)` so `/health` and `GET /queue/status` stay responsive while a job is running; added `X-Queue-Wait-Seconds` header.
- Updated `app/templates/index.html` to attach a `client_ticket_id` and poll `/queue/status?ticket_id=...`, showing live queue position (`In queue (#N)`) and estimated wait time while waiting.
- Documented the optional queue env vars in `README.md` and updated `USER_FLOWS.md` and `DECISIONS.md`.
- **Pushed:** `042d41b` -> `origin/dev`.

### Step 16 — Full UX Polish & Standalone Stylesheet (`bbe24c3`, merged as `2e0139f`)
- Mounted `/static` in `app/main.py` and extracted a standalone Warm Ivory & Forest Sage stylesheet (`app/static/styles.css`), removing the runtime `cdn.tailwindcss.com` Play compiler for faster first loads.
- Streamlined the primary card to Student Name, Roll Number, Class + compact active config bar (`Seed: … · Random domain`) with smooth CSS `grid-template-rows` **Customize** disclosure.
- Added one-click **Copy seed**, live idle queue status footer pill (`Ready · ~4s generation` / `N waiting`), and a crisp **post-download Receipt** view (`file`, `domain`, `seed`, optional wait/save status, **Copy seed**, **Generate another**).
- Moved the Custom Schema editor into a roomy wide `<dialog>` modal with **Builder | JSON | SQL** tabs, plain-English column type dropdowns, visual **Links to** FK pickers, and an unsaved-draft guard banner (**Keep editing / Discard**).
- Added a compact **Terminal PDF + ER Diagram SVG preview** strip inside the **How it works** guide modal.

### Step 17 — Download as ZIP or Two Individual Files (`05c610d`, merged as `afb1a62`)
- Added a **Download format** selector (`Single ZIP archive (.zip)` / `Two separate files (.pdf + .svg)`) inside the **Customize** disclosure in `app/templates/index.html` (and shows `· PDF+SVG` in the active config summary chip).
- Implemented a zero-dependency client-side ZIP extractor (`extractZipFiles`) using `DataView` + browser `DecompressionStream("deflate-raw")`, so splitting `.pdf` and `.svg` requires **zero extra MySQL runs or server RAM**. Gracefully falls back to downloading `.zip` if unsupported.
- Added **Download PDF**, **Download ER SVG**, and **Download ZIP** buttons directly on the post-download **Receipt** view so users can always grab any format immediately without re-running the pipeline.

### Step 18 — Header Guide Placement & Privacy / Responsible Use Modal (`bf19a56`, merged as `deed1d5`)
- Moved **How it works** out of the footer into a clean top-right pill button beside **Pause motion** in `app/templates/index.html`.
- Added an understated **Privacy & Terms** button in the footer (kept separate from **How it works**) opening a native `<dialog>` modal covering in-memory privacy, intended learning/reference use, and sole-user responsibility / liability disclaimer in approachable language.

### Step 19 — Live Pre-Download PDF & ER Diagram Preview
- Added a **Preview** button right beside **Generate Assignment** (and a **Preview PDF** button on the Receipt screen) in `app/templates/index.html`.
- Clicking **Preview** runs the exact same queued generation flow without auto-downloading, extracts the PDF and ER SVG client-side, and opens a wide `<dialog id="preview-modal">` with **PDF | ER Diagram** tabs (`<iframe>` Blob URL for the real PDF + `<img>` Blob URL for the SVG) and one-click **Download PDF**, **Download ER SVG**, and **Download ZIP** buttons.
- Revokes Blob URLs cleanly on regeneration and **Generate another** to prevent browser memory leaks.

## Future Evolution Agenda

- `[ACTIVE]` **Railway MySQL wiring:** Add `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` variable references from the Railway MySQL service to the web service, and confirm `POST /generate` succeeds on the live URL (currently returns `Pipeline error: 2003 (HY000): Can't connect to MySQL server on 'localhost:3306' (111)` until those variables are set).
- `[ACTIVE]` **Set GitHub Actions permissions:** Ensure **Settings → Actions → General → Workflow permissions** is set to **Read and write permissions** so `promote-to-main` can push to `main`.
- `[ACTIVE]` **Railway CD trigger:** Because pushes made by `github.token` do not re-trigger GitHub Actions on `main`, either keep **Wait for CI** OFF on Railway (since `dev` CI already gates every push to `main`) or add a `PROMOTE_TOKEN` fine-grained PAT secret if you also want a second CI run on `main`.
- `[ACTIVE]` **First `dev` push:** Run `.\scripts\test-and-merge.ps1` or approve pushing `dev` to `origin/dev` to trigger the full pipeline (`dev` CI -> promote to `main` -> Railway CD).
