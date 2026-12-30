"""
FastAPI application — DBMS Lab Assignment Generator.
Serves the form UI and orchestrates the full compilation pipeline.
"""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates

from app.custom_schema import (
    CUSTOM_DOMAIN_OPTION,
    dispatch_save_schema_workflow,
    parse_custom_schema,
)
from app.domains import DOMAIN_SCHEMAS
from app.er_diagram import generate_er_diagram_svg
from app.pdf_generator import generate_pdf
from app.pipeline import run_pipeline

app = FastAPI(title="DBMS Lab Assignment Generator")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


def _domain_options() -> list[tuple[str, str]]:
    """Return sorted (key, display_name) pairs for the domain selector."""
    return sorted(
        ((key, schema["display_name"]) for key, schema in DOMAIN_SCHEMAS.items()),
        key=lambda item: item[1],
    )


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the student submission form."""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "error": None, "domains": _domain_options()},
    )


@app.post("/generate")
async def generate_assignment(
    request: Request,
    student_name: str = Form(...),
    roll_number: str = Form(...),
    student_class: str = Form(...),
    seed: str = Form(""),
    domain_key: str = Form(""),
    custom_schema: str = Form(""),
    custom_schema_mode: str = Form("json"),
    custom_schema_name: str = Form(""),
    save_schema: str = Form(""),
):
    """
    Run the full pipeline: SQL execution → PDF + SVG → ZIP download.
    Randomization is controlled strictly by `seed` (independent of student details).
    If `domain_key` is provided, uses that domain with seed-driven mock data.
    If `domain_key == "__custom__"`, parses/validates `custom_schema` and optionally
    dispatches the `save-schema.yml` GitHub Actions workflow.
    """
    student_name = student_name.strip()
    roll_number = roll_number.strip()
    student_class = student_class.strip()
    seed = seed.strip()
    domain_key = domain_key.strip()
    should_save = save_schema.lower() in ("1", "true", "on", "yes")

    if not student_name or not roll_number or not student_class:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": "All fields are required.", "domains": _domain_options()},
            status_code=400,
        )

    custom_domain: dict | None = None
    effective_domain_key: str | None = domain_key or None
    save_status = ""

    if domain_key == CUSTOM_DOMAIN_OPTION:
        try:
            effective_domain_key, custom_domain = parse_custom_schema(
                custom_schema,
                mode=custom_schema_mode,
                display_name=custom_schema_name,
            )
        except ValueError as exc:
            return templates.TemplateResponse(
                "index.html",
                {"request": request, "error": str(exc), "domains": _domain_options()},
                status_code=400,
            )
    elif domain_key and domain_key not in DOMAIN_SCHEMAS:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": "Selected domain is invalid.", "domains": _domain_options()},
            status_code=400,
        )

    try:
        output = run_pipeline(
            student_name,
            roll_number,
            student_class,
            domain_key=effective_domain_key,
            seed_key=seed,
            custom_domain=custom_domain,
        )

        if custom_domain is not None and should_save and effective_domain_key:
            save_status = dispatch_save_schema_workflow(effective_domain_key, custom_domain)

        pdf_bytes = generate_pdf(
            student_name=student_name,
            roll_number=roll_number,
            student_class=student_class,
            domain_name=output.domain_name,
            results=output.results,
            connection_id=output.connection_id,
        )

        svg_content = generate_er_diagram_svg(output.domain)

        safe_roll = re.sub(r"[^a-zA-Z0-9_-]", "_", roll_number)
        pdf_name = f"{safe_roll}_mysql_lab.pdf"
        svg_name = f"{safe_roll}_er_diagram.svg"
        zip_name = f"{safe_roll}_lab_assignment.zip"

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(pdf_name, pdf_bytes)
            zf.writestr(svg_name, svg_content)

        zip_buffer.seek(0)

        headers = {
            "Content-Disposition": f'attachment; filename="{zip_name}"',
            "X-Generation-Seed": output.seed_key,
            "X-Domain-Key": output.domain_key,
        }
        if save_status:
            headers["X-Schema-Save-Status"] = save_status

        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers=headers,
        )

    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": f"Pipeline error: {exc}", "domains": _domain_options()},
            status_code=500,
        )


@app.get("/health")
async def health():
    """Health check endpoint for Docker."""
    return {"status": "ok"}
