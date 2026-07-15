
# DBMS Lab Assignment Generator

A deterministic, local compilation pipeline built to dynamically generate, execute, format, and typeset comprehensive MySQL database assignments. 

This system operates as a "virtual student." Given a student's details, it selects a random domain from 30 predefined schemas, generates deterministic mock data, executes 18 distinct SQL tasks inside a live MySQL container, and outputs a perfectly typeset PDF (mimicking a terminal session) alongside an auto-generated SVG Entity-Relationship (ER) diagram.

## Core Features

* **Deterministic Pipeline**: Ensures consistent, reproducible SQL query results utilizing a stateful database monitor and Python-driven execution.
* **Mathematical String-Slicing Engine**: Automatically intercepts wide MySQL terminal outputs and slices them vertically. Prevents table grid distortion and horizontal truncation on standard A4/Letter PDF layouts.
* **Dynamic Schema Generation**: Supports 30 distinct database domains (e.g., University, Hotel, E-commerce). Enforces a minimum of 4 tables and 10 rows of mock data per domain using `Faker`.
* **Automated PDF Typesetting**: Compiles raw SQL execution streams into a monospace-aligned (Courier, 10pt), paginated PDF document ready for academic review.
* **ER Diagram Engine**: Dynamically generates schema structure visualizations as SVG files using Graphviz.
* **Isolated Containerization**: Fully dockerized architecture eliminating environmental variables and OS-level dependencies.

## Tech Stack

* **Backend Framework**: FastAPI (Python 3.10+)
* **Database**: MySQL 8.0
* **Templating & UI**: Jinja2, HTML5
* **PDF Generation**: FPDF2
* **Data Mocking**: Faker
* **Graphing & Visualization**: Graphviz
* **Infrastructure**: Docker & Docker Compose

## Prerequisites

Ensure you have Docker installed on your host machine:
* [Docker](https://docs.docker.com/get-docker/)


*(Note: OS-level dependencies like `graphviz` are handled automatically inside the Docker container).*

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Omgp9308/DBMS-Assignment-3-Generator.git
   cd dbms-assignment-generator
    ```

2. **Build and start the containers:**
    ```bash
    docker-compose up --build

    ```


      *The `docker-compose.yml` file is configured with a healthcheck for the MySQL database (`dbms_mysql`). The FastAPI application (`dbms_web`) will automatically wait until the database is fully initialized before accepting traffic.*

3. **Access the Web UI:**
Open your browser and navigate to:
    ```
    http://localhost:8000
    ```

## 🧹 Teardown & Clean Wipe
To completely destroy the project's runtime footprint (including the database volume, cached data, networks, and local container images) without affecting your system's Docker installation or the source code, run the following command in the project root:
```Bash
docker-compose down -v --rmi all --remove-orphans
```
 Or you can just delete it from the Docker Desktop application that is active.

## Usage Flow

1. Access the local web portal at `http://localhost:8000`.
2. Input the target student's details: **Name**, **Roll Number**, and **Class**.
3. Click **Generate**.
4. The system will internally:
    * Drop any existing transient states.
    * Pick 1 of 30 domains and build a minimum 4-table schema.
    * Inject 10+ rows of sanitized Faker data per table.
    * Run 18 DDL/DML/DQL tasks (Joins, Views, Aggregations, Indexing).
    * Format the output and generate the PDF and SVG.


5. A `.zip` archive containing `{RollNumber}_mysql_lab.pdf` and `{RollNumber}_er_diagram.svg` will be downloaded automatically.

## Project Structure

```text
.
├── app/
│   ├── templates/          # Jinja2 HTML templates for the UI
│   ├── __init__.py
│   ├── main.py             # FastAPI entry point and routing
│   ├── pipeline.py         # Core execution orchestrator 
│   ├── domains.py          # Dictionary of 30 hardcoded schemas
│   ├── sql_executor.py     # String-slicing engine & MySQL cursor logic
│   ├── schema_builder.py   # DDL generation & query mapping
│   ├── faker_data.py       # Sanitized data injection
│   ├── pdf_generator.py    # FPDF2 typesetting and pagination logic
│   └── er_diagram.py       # Graphviz SVG generation
├── docker-compose.yml      # Service orchestration
├── Dockerfile              # Python environment & Graphviz installation
├── requirements.txt        # Python dependencies
└── README.md

```

## Architectural Notes & Edge Cases Handled

* **Data Sanitization**: All Faker-generated strings containing apostrophes (e.g., "O'Connor") are strictly escaped before SQL execution to prevent syntax crashing.
* **State Cleanup**: `DROP DATABASE IF EXISTS` runs prior to generation to ensure zero state leakage between distinct HTTP requests.
* **Pagination Control**: The PDF engine actively tracks `get_y()` coordinates to ensure ASCII tables are never broken horizontally across page limits.

## 📝 License
This project is licensed under the terms specified in the LICENSE file.
