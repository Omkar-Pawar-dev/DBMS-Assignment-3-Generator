# User Flows

## 1. Submit Student Details & Generate Assignment ZIP
- **Entry:** `GET /` renders `app/templates/index.html`.
- **Inputs:** `student_name`, `roll_number`, `student_class` (all required).
- **Action:** `POST /generate` validates non-empty fields (`400` with inline error on missing fields), runs the 18-task MySQL pipeline, renders the terminal-style PDF (`fpdf2`) and ER diagram SVG (`graphviz`), and streams `<safe_roll>_lab_assignment.zip`.
- **Error path:** Pipeline exceptions return `500` and render `index.html` with `Pipeline error: <message>`.

## 2. Health Check
- **Entry:** `GET /health` returns `{"status": "ok"}`.
- **Used by:** Docker Compose, Railway deploy healthcheck (`railway.toml`), and GitHub Actions smoke test (`.github/workflows/ci-cd.yml`).
