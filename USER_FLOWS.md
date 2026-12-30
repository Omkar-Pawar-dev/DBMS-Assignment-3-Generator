# User Flows

## 1. Submit Student Details & Generate Assignment ZIP
- **Entry:** `GET /` renders `app/templates/index.html` (split two-column layout: 3D-tilt form card + interactive guide).
- **Inputs:** `student_name` (min 2 chars), `roll_number` (2–25 alphanumeric/`_`/`-`/space), `student_class` (min 2 chars). Hints sit above each input; validation feedback appears only after interaction (`:user-invalid` + synced `aria-invalid` / `aria-describedby` + polite live announcer).
- **Action:** Submitting via `fetch("POST /generate")` trims inputs, shows an animated loading spinner and staged progress bar (`Creating fresh MySQL database...` -> `Drawing Graphviz ER diagram SVG...`), downloads `<safe_roll>_lab_assignment.zip` via Blob URL, and displays a success status banner with the filename.
- **Error path:** Server HTML errors (`400`/`500`) are parsed from `#server-error` and shown inline with `role="alert"`.
- **Guide & Motion:** Right column provides a 4-step pipeline timeline and accessible `<details>`/`<summary>` FAQ accordion (ZIP contents, 18 SQL tasks, deterministic seeding, tips). Header includes a **Quick Guide** anchor and a **Pause/Play 3D Motion** toggle (defaulting to paused when `prefers-reduced-motion: reduce`).

## 2. Health Check
- **Entry:** `GET /health` returns `{"status": "ok"}`.
- **Used by:** Docker Compose, Railway deploy healthcheck (`railway.toml`), and GitHub Actions smoke test (`.github/workflows/ci-cd.yml`).
