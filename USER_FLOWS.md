# User Flows

## 1. Submit Student Details & Generate Assignment ZIP
- **Entry:** `GET /` renders `app/templates/index.html` (minimal centered charcoal-graphite card with subtle emerald 3D cube mark and gentle pointer tilt).
- **Inputs:** `student_name` (min 2 chars), `roll_number` (2–25 alphanumeric/`_`/`-`/space), `student_class` (min 2 chars), `seed` (auto-populated with a fresh random hex token on load, customizable, with a **Randomize** button and replication note), and optional `domain_key` dropdown (`Random (from seed)` or any of the 50 domains). Validation errors appear only after interaction (`:user-invalid` + synced `aria-invalid` / `aria-describedby` + polite live announcer).
- **Randomization:** Only `seed` determines the mock data, connection ID, and (when `domain_key` is blank) the chosen domain via SHA-256. Name, roll number, and class never affect generation.
- **Action:** Submitting via `fetch("POST /generate")` trims inputs, shows a spinner and minimal progress bar, downloads `<safe_roll>_lab_assignment.zip` via Blob URL, and displays a compact confirmation message with the seed used (`X-Generation-Seed`).
- **Error path:** Server HTML errors (`400`/`500`) are parsed from `#server-error` and shown inline with `role="alert"`.
- **Guide & Motion:** Clicking **How it works** below the card opens a native `<dialog>` guide modal (3-step overview + ZIP tree) so the primary screen stays uncluttered. Top-right button toggles motion pause/play (defaults to paused under `prefers-reduced-motion: reduce`).

## 2. Health Check
- **Entry:** `GET /health` returns `{"status": "ok"}`.
- **Used by:** Docker Compose, Railway deploy healthcheck (`railway.toml`), and GitHub Actions smoke test (`.github/workflows/ci-cd.yml`).
