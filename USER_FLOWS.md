# User Flows

## 1. Submit Student Details & Generate Assignment ZIP
- **Entry:** `GET /` renders `app/templates/index.html` styled by standalone `app/static/styles.css` (Warm Ivory & Forest Sage editorial hero above a floating white card with subtle 3D cube badge, dynamic `{{ domains|length }}` eyebrow pill, and gentle pointer tilt/glare).
- **Primary Inputs:** `student_name` (min 2 chars), `roll_number` (2–25 alphanumeric/`_`/`-`/space), and `student_class` (min 2 chars). Validation errors appear only after interaction (`:user-invalid` + synced `aria-invalid` / `aria-describedby` + polite live announcer).
- **Customize Disclosure:** A compact config bar shows the active `Seed`, `Domain`, and format, and expands smoothly to reveal the **Seed** field (with **Copy** and **Randomize** buttons), optional **Domain** dropdown (`Random (from seed)`, `Custom schema…`, or any built-in domain), and **Download format** selector (`Single ZIP archive (.zip)` or `Two separate files (.pdf + .svg)`).
- **Custom Schema Modal:** Choosing `Custom schema…` (or clicking **Edit schema**) opens a wide `<dialog>` with **Builder | JSON | SQL** tabs, plain-English column type dropdowns, visual **Links to** FK pickers, sample loaders, `.json` upload, an unsaved-draft guard (**Keep editing / Discard**), and the **Save your schema to the public repository** checkbox.
- **Randomization:** Only `seed` determines the mock data, connection ID, and (when `domain_key` is blank) the chosen domain via SHA-256. Name, roll number, and class never affect generation.
- **Queue & Submit:** A quiet status line inside the card polls `GET /queue/status` while idle (`Ready · ~4s generation` / `N waiting`). Submitting via `fetch("POST /generate")` attaches `client_ticket_id`, shows live queue position (`In queue (#N)`) and ETA if busy, transitions to the SQL/PDF/SVG progress bar once running, downloads either the `.zip` or both extracted `.pdf` + `.svg` files client-side, and transitions to a **Receipt** view with one-click **Download PDF**, **Download ER SVG**, **Download ZIP**, **Copy seed**, and **Generate another** buttons.
- **Error path:** Queue overflow returns `503` (`Retry-After: 15`), queue timeout returns `504`, and server HTML errors (`400`/`500`) are parsed from `#server-error` and shown inline with `role="alert"`.
- **Guide & Motion:** Clicking **How it works** below the card opens a native `<dialog>` guide modal featuring a sample **Terminal PDF preview**, **ER Diagram SVG preview**, and ZIP tree. Top-right pill toggles motion pause/play (defaults to paused under `prefers-reduced-motion: reduce`).

## 2. Health Check
- **Entry:** `GET /health` returns `{"status": "ok"}`.
- **Used by:** Docker Compose, Railway deploy healthcheck (`railway.toml`), and GitHub Actions smoke test (`.github/workflows/ci-cd.yml`).
