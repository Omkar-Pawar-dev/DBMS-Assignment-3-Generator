# User Flows

## 1. Submit Student Details & Generate Assignment ZIP
- **Entry:** `GET /` renders `app/templates/index.html` (light Warm Ivory & Forest Sage editorial hero above a crisp floating white card with subtle 3D cube badge, dynamic `{{ domains|length }}` eyebrow pill, and gentle pointer tilt/glare).
- **Inputs:** `student_name` (min 2 chars), `roll_number` (2–25 alphanumeric/`_`/`-`/space), `student_class` (min 2 chars), `seed` (auto-populated with a fresh random hex token on load, customizable, with a **Randomize** button and replication note), and optional `domain_key` dropdown (`Random (from seed)`, `Custom schema…`, or any of the 50 built-in domains). Validation errors appear only after interaction (`:user-invalid` + synced `aria-invalid` / `aria-describedby` + polite live announcer).
- **Custom Schema Flow:** Selecting `Custom schema…` reveals a compact panel with **Builder | JSON | SQL** tabs (plus **Load sample** and **Upload `.json`** helpers) and an optional **Save your schema to the public repository** checkbox. On submit, the server validates and runs the schema in isolation without mutating built-in domains; if saving is checked, it triggers `.github/workflows/save-schema.yml` (`workflow_dispatch`) to validate and commit the JSON to `dev`, reporting status in the confirmation banner (`X-Schema-Save-Status`).
- **Randomization:** Only `seed` determines the mock data, connection ID, and (when `domain_key` is blank) the chosen domain via SHA-256. Name, roll number, and class never affect generation.
- **Action:** Submitting via `fetch("POST /generate")` trims inputs, attaches a generated `client_ticket_id`, polls `GET /queue/status?ticket_id=...`, shows live queue position and ETA if another user's job is active (`In queue (#N)`), transitions to the SQL/PDF/SVG progress bar once running, downloads `<safe_roll>_lab_assignment.zip` via Blob URL, and displays a compact confirmation message with the seed used (`X-Generation-Seed`) and queue wait time if waited (`X-Queue-Wait-Seconds`).
- **Error path:** Queue overflow returns `503` (`Retry-After: 15`), queue timeout returns `504`, and server HTML errors (`400`/`500`) are parsed from `#server-error` and shown inline with `role="alert"`.
- **Guide & Motion:** Clicking **How it works** below the card opens a native `<dialog>` guide modal (3-step overview + ZIP tree) so the primary screen stays uncluttered. Top-right button toggles motion pause/play (defaults to paused under `prefers-reduced-motion: reduce`).

## 2. Health Check
- **Entry:** `GET /health` returns `{"status": "ok"}`.
- **Used by:** Docker Compose, Railway deploy healthcheck (`railway.toml`), and GitHub Actions smoke test (`.github/workflows/ci-cd.yml`).
