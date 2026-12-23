# DBMS Assignment 3 Generator

<div align="center">

**Generate complete, terminal-style MySQL lab assignments from a simple web form.**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

DBMS Assignment 3 Generator is a self-contained, local compilation pipeline that turns student details into a unique MySQL laboratory assignment. It creates a database schema, inserts deterministic sample data, executes SQL operations, formats a MySQL-style PDF, and exports an ER diagram in an SVG.

The result is downloaded as a ZIP archive containing both files.

## Why It Stands Out

| | |
|:--|:--|
| **30 database domains** | University, banking, healthcare, e-commerce, travel, and more |
| **18 SQL tasks** | DDL, DML, joins, views, subqueries, aggregates, and sorting |
| **Deterministic output** | The student details determine the selected domain and generated records |
| **MySQL-style PDF** | Courier-formatted, paginated output that resembles a terminal session |
| **Automatic ER diagram** | A Graphviz-generated SVG for all four main tables |
| **One-command setup** | Docker Compose handles MySQL, FastAPI, Graphviz, and dependencies |

## Download Contents

Submitting a student form produces:

```text
<roll-number>_lab_assignment.zip
├── <roll-number>_mysql_lab.pdf
└── <roll-number>_er_diagram.svg
```

Filenames are sanitized so roll numbers remain suitable for use on Windows, Linux, and macOS.

## Quick Start

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
- Docker Compose

### Run the Application

```bash
git clone https://github.com/Omkar-Pawar-dev/DBMS-Assignment-3-Generator.git
cd DBMS-Assignment-3-Generator

docker compose up --build
```

Open **http://localhost:8000** and enter:

- Student name
- Roll number
- Class

Then select **Generate Lab Assignment** to download the result archive.

> Docker Compose waits for MySQL to become healthy before starting the web application.

## Assignment Pipeline

```mermaid
flowchart LR
    A[Student Details] --> B[Deterministic Seed]
    B --> C[Select a Domain]
    C --> D[Create MySQL Database]
    D --> E[Build 4 Tables + Dummy Table]
    E --> F[Insert 10+ Records]
    F --> G[Execute 18 SQL Tasks]
    G --> H[Render Terminal-style PDF]
    G --> I[Render ER SVG]
    H --> J[Download ZIP]
    I --> J
```

Each domain contains at least four linked main tables and a dummy table for schema alteration and removal demonstrations. The pipeline recreates a database for every submission to prevent state from leaking between generations.

## SQL Coverage

| Task | Area |
|:--|:--|
| 1 | Table creation with primary and foreign keys |
| 2 | Record insertion |
| 3 | `ALTER TABLE` operations |
| 4 | `DROP TABLE` |
| 5 | Insert, select, update, and delete |
| 6 | Index creation and removal |
| 7 | Relational operators |
| 8 | `AND`, `OR`, and `NOT` |
| 9 | `LIKE` pattern matching |
| 10 | Arithmetic operators |
| 11 | Aggregate functions |
| 12 | `GROUP BY` and `HAVING` |
| 13 | Set operations |
| 14 | `IN` and `NOT IN` |
| 15 | Subqueries |
| 16 | View creation and DDL |
| 17 | DML operations through views |
| 18 | `ORDER BY` ascending and descending |

## Architecture

```text
.
├── app/
│   ├── main.py          # FastAPI routes and ZIP response
│   ├── pipeline.py      # 18-task SQL orchestration
│   ├── domains.py       # 30 database domain schemas
│   ├── schema_builder.py
│   ├── faker_data.py    # Deterministic sample data
│   ├── sql_executor.py  # SQL execution and terminal formatting
│   ├── pdf_generator.py # A4 MySQL-style PDF rendering
│   ├── er_diagram.py    # Graphviz SVG generation
│   └── templates/
│       └── index.html    # Submission form
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── LICENSE
```

## Technology Stack

| Component | Technology |
|:--|:--|
| Web framework | FastAPI |
| Database | MySQL 8.0 |
| Data generation | Faker |
| PDF rendering | FPDF2 |
| ER diagrams | Graphviz |
| Templates | Jinja2 |
| Containerization | Docker and Docker Compose |

## Development Commands

### Start services

```bash
docker compose up --build
```

### Start in the background

```bash
docker compose up --build -d
```

### View logs

```bash
docker compose logs -f
```

### Check application health

```bash
curl http://localhost:8000/health
```

### Stop containers

```bash
docker compose down
```

### Complete cleanup

This removes containers, networks, the MySQL volume, and locally built images:

```bash
docker compose down -v --rmi local --remove-orphans
```

## Configuration

The default Compose configuration exposes:

| Service | Host address | Container address |
|:--|:--|:--|
| Web application | `localhost:8000` | `8000:8000` |
| MySQL | `localhost:3307` | `3306:3306` |

MySQL credentials for the local development environment are:

```text
Host: db
User: root
Password: rootpass
Database: dbms_lab
```

## License

This project is licensed under the [MIT License](LICENSE).
