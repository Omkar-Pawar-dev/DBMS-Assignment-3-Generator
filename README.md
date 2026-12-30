<div align="center">

# DBMS Assignment 3 Generator

**Generate complete, reproducible MySQL 8.0 lab assignments — terminal-style PDF + ER diagram — from a single web form.**

<p>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.12-0f766e?style=flat-square&logo=python&logoColor=white" alt="Python 3.12" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-0.115-059669?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="https://www.mysql.com/"><img src="https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="MySQL 8.0" /></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker Ready" /></a>
  <a href="https://railway.com/"><img src="https://img.shields.io/badge/Deploy-Railway-1c1917?style=flat-square&logo=railway&logoColor=white" alt="Railway" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-d97706?style=flat-square" alt="MIT License" /></a>
</p>

[Features](#-highlights) · [Quick Start](#-quick-start) · [Custom Schemas](#-custom-schemas--contributing-domains) · [Pipeline](#-how-the-pipeline-works) · [SQL Coverage](#-18-sql-tasks-covered) · [Deployment](#-deployment--environment-variables)

</div>

---

**DBMS Assignment 3 Generator** turns a short student form into a complete, ready-to-submit MySQL laboratory archive. Every submission spins up a fresh MySQL database, populates deterministic sample records, executes **18 SQL tasks**, renders a paginated **terminal-style PDF**, and draws a **Graphviz ER diagram (SVG)**.

```text
<roll-number>_lab_assignment.zip
├── <roll-number>_mysql_lab.pdf    # Paginated Courier-style MySQL session
└── <roll-number>_er_diagram.svg   # Graphviz ER diagram (4 main tables)
```

> Filenames are automatically sanitized so downloaded archives stay safe across Windows, macOS, and Linux.

---

## ✨ Highlights

| Feature | What It Does |
| :--- | :--- |
| **50 Built-In Domains** | Auto-discovered JSON schemas under `app/domains_data/` (agriculture, banking, healthcare, ecommerce, space astronomy, and more) |
| **Seed-Only Randomization** | Powered by `SHA-256(seed)` — **only the seed** controls domain selection (when random), sample rows, and connection ID; student name, roll number, and class never affect the output |
| **Optional Domain Picker** | Leave on **Random (from seed)** or pick any specific domain while keeping seed-driven mock data |
| **Custom Schemas** | Define your own schema right in the form via **Builder**, **JSON paste/upload**, or **SQL `CREATE TABLE`** statements |
| **Save to Repo via Actions** | Check **Save your schema to the public repository** to validate, convert to JSON, and commit new schemas to `dev` via GitHub Actions |
| **18 Executed SQL Tasks** | Real MySQL 8.0 execution covering DDL, DML, indexes, operators, aggregates, `GROUP BY`, subqueries, views, and sorting |
| **Clean Light UI** | Spacious Warm Ivory & Forest Sage interface with subtle motion, accessible inline validation, motion toggle, and an on-demand guide modal |

---

## 🚀 Quick Start

### With Docker Compose (Recommended)

**Prerequisites:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine + Compose)

```bash
git clone https://github.com/Omkar-Pawar-dev/DBMS-Assignment-3-Generator.git
cd DBMS-Assignment-3-Generator

docker compose up --build
```

Open **http://localhost:8000**, fill in:

1. **Student Name**, **Roll Number**, and **Class**
2. **Seed** — defaults to a fresh random hex token on every load (*keep it if you want to replicate the exact same output later*)
3. **Domain** *(optional)* — keep **Random (from seed)**, choose one of the **50 built-in domains**, or pick **Custom schema…**

Click **Generate Assignment** to download your `.zip`.

> Docker Compose waits for MySQL to pass its health check before starting the FastAPI server.

### Useful Commands

```bash
docker compose up --build -d                          # Run in background
docker compose logs -f                                # Tail container logs
curl http://localhost:8000/health                     # Check server health
python -m app.domains                                 # Validate all domain JSON files
docker compose down                                   # Stop containers
docker compose down -v --rmi local --remove-orphans   # Full cleanup (includes DB volume)
```

---

## 🧩 Custom Schemas & Contributing Domains

### Option 1: Directly in the Web App

Select **Custom schema…** in the **Domain** dropdown to open the built-in editor:

- **Builder** — tweak the 4 main tables and columns interactively (a dummy table is added automatically)
- **JSON** — paste or upload a `.json` file matching `app/domains_data/*.json`
- **SQL** — paste 4+ MySQL `CREATE TABLE` statements (supports `PRIMARY KEY`, `AUTO_INCREMENT`, `NOT NULL`, `UNIQUE`, `DEFAULT`, and inline or table-level `FOREIGN KEY`)

Optionally check **Save your schema to the public repository** to dispatch [`.github/workflows/save-schema.yml`](.github/workflows/save-schema.yml), which validates your schema with `python -m app.domains` and commits it to `dev` (without overwriting existing domains).

### Option 2: Add a Domain File Manually

Because domains are auto-discovered from `app/domains_data/`, adding a new built-in domain takes **one file and zero Python edits**:

1. Create `app/domains_data/<your_domain_key>.json` (copy any existing file as a template)
2. Validate it:

```bash
python -m app.domains
```

3. Open a PR against `dev`.

---

## 🔄 How the Pipeline Works

```mermaid
flowchart LR
    A[Web Form] --> B{Domain Mode}
    B -->|Random / Built-in| C["SHA-256 Seed"]
    B -->|Custom Schema| D["Parse & Validate"]
    C --> E[Fresh MySQL 8.0 DB]
    D --> E
    E --> F[4 Main Tables + Dummy Table]
    F --> G[Insert 10 Rows / Table]
    G --> H[Execute 18 SQL Tasks]
    H --> I[Terminal-style PDF]
    H --> J[Graphviz ER SVG]
    I --> K[Download ZIP]
    J --> K
    D -.->|Optional checkbox| L["GitHub Actions: save-schema.yml"]
```

Every submission creates and drops its own database so runs never bleed state into one another.

---

## 📋 18 SQL Tasks Covered

| # | Topic | # | Topic |
| :-: | :--- | :-: | :--- |
| **1** | `CREATE TABLE` with PK & FK | **10** | Arithmetic operators |
| **2** | `INSERT` sample records | **11** | Aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) |
| **3** | `ALTER TABLE` operations | **12** | `GROUP BY` and `HAVING` |
| **4** | `DROP TABLE` (dummy table) | **13** | Set operations |
| **5** | `INSERT`, `SELECT`, `UPDATE`, `DELETE` | **14** | `IN` and `NOT IN` |
| **6** | Index creation & removal | **15** | Subqueries |
| **7** | Relational operators | **16** | View creation & DDL |
| **8** | Logical operators (`AND`, `OR`, `NOT`) | **17** | DML operations through views |
| **9** | Pattern matching (`LIKE`) | **18** | `ORDER BY` (`ASC` / `DESC`) |

---

## 🗂️ Project Structure

```text
.
├── .github/workflows/
│   ├── ci-cd.yml          # Syntax check, domain validation, MySQL 8.0 smoke test, Docker build & dev → main promotion
│   └── save-schema.yml    # workflow_dispatch job that validates & commits community schemas to dev
├── app/
│   ├── main.py            # FastAPI routes, validation, ZIP streaming & response headers
│   ├── pipeline.py        # 18-task MySQL orchestration
│   ├── domains.py         # Auto-discovery loader & schema validator (`python -m app.domains`)
│   ├── domains_data/      # 50 standalone domain JSON schemas
│   ├── custom_schema.py   # Builder / JSON / SQL parser & GitHub Actions dispatcher
│   ├── schema_builder.py  # DDL generator
│   ├── faker_data.py      # Deterministic SHA-256 seeded mock data generator
│   ├── sql_executor.py    # MySQL runner & terminal output formatter
│   ├── pdf_generator.py   # A4 Courier-style PDF renderer (FPDF2)
│   ├── er_diagram.py      # Graphviz SVG ER diagram generator
│   └── templates/
│       └── index.html     # Warm Ivory & Forest Sage web UI
├── Dockerfile             # Production container (${PORT:-8000})
├── railway.toml           # Railway Docker builder & /health check config
├── docker-compose.yml     # Local dev stack (stripped on promotion to main)
├── requirements.txt
└── LICENSE
```

---

## ☁️ Deployment & Environment Variables

The app is configured for **Railway** (`railway.toml` + Docker web service + MySQL 8.0 service).

| Variable | Required in Prod | Description |
| :--- | :-: | :--- |
| `MYSQL_HOST` | Yes | MySQL host (e.g. `${{MySQL.MYSQLHOST}}` on Railway) |
| `MYSQL_PORT` | Yes | MySQL port (e.g. `${{MySQL.MYSQLPORT}}`) |
| `MYSQL_USER` | Yes | MySQL user with `CREATE DATABASE` / `DROP DATABASE` privileges |
| `MYSQL_PASSWORD` | Yes | MySQL password |
| `MYSQL_SSL_CA` | No | Optional CA cert path to enable TLS |
| `MYSQL_SSL_VERIFY_CERT` | No | Set `false` to skip cert hostname verification when using `MYSQL_SSL_CA` |
| `GITHUB_TOKEN` | No | Fine-grained PAT (`Actions: Read and write`) to enable saving custom schemas from the web UI |
| `GITHUB_REPO` | No | Target repository (defaults to `Omkar-Pawar-dev/DBMS-Assignment-3-Generator`) |
| `GITHUB_REF` | No | Target branch for `save-schema.yml` (defaults to `dev`) |
| `MAX_CONCURRENT_JOBS` | No | Max simultaneous generation jobs (defaults to `1` for low-RAM/CPU safety) |
| `MAX_QUEUE_SIZE` | No | Max waiting users before returning `503` (defaults to `20`) |
| `QUEUE_WAIT_TIMEOUT_SECONDS` | No | Max queue wait before returning `504` (defaults to `180`) |
| `PORT` | No | HTTP listen port (defaults to `8000`; automatically injected by Railway) |

> **Local vs Production safety:** On `dev`, `app/sql_executor.py` includes local Docker defaults (`localhost:3306`). When CI promotes `dev` → `main`, `docker-compose.yml`, internal dev logs, and local credential fallbacks are stripped automatically so production fails fast if any MySQL variable is missing.

### CI/CD Flow

```text
feature branch ──► dev ──► GitHub Actions CI ──► auto-promote production files ──► main ──► Railway Deploy
```

---

## 🛠️ Tech Stack

**Backend:** Python 3.12 · FastAPI · Uvicorn · Jinja2  
**Data & Output:** MySQL 8.0 · Faker · FPDF2 · Graphviz  
**Frontend:** Tailwind CSS · Instrument Serif · Plus Jakarta Sans · JetBrains Mono  
**DevOps:** Docker · Docker Compose · GitHub Actions · Railway

---

## 📄 License

Distributed under the [MIT License](LICENSE).
