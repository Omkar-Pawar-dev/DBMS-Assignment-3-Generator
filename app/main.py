"""
FastAPI application — DBMS Lab Assignment Generator.
Serves the form UI and orchestrates the full compilation pipeline.
"""

from __future__ import annotations

import asyncio
import io
import re
import time
import zipfile
from pathlib import Path

from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.custom_schema import (
    CUSTOM_DOMAIN_OPTION,
    dispatch_save_schema_workflow,
    parse_custom_schema,
)
from app.domains import DOMAIN_SCHEMAS
from app.er_diagram import generate_er_diagram_svg
from app.job_queue import QueueFullError, QueueTimeoutError, generation_queue
from app.pdf_generator import generate_pdf
from app.pipeline import run_pipeline

app = FastAPI(title="DBMS Lab Assignment Generator")
_STATIC_DIR = Path(__file__).parent / "static"
if _STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")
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


def _build_assignment_zip(
    student_name: str,
    roll_number: str,
    student_class: str,
    domain_key: str | None,
    seed: str,
    custom_domain: dict | None,
) -> tuple[bytes, str, str, str]:
    """Run synchronous MySQL + PDF + SVG generation (executed in a worker thread)."""
    output = run_pipeline(
        student_name,
        roll_number,
        student_class,
        domain_key=domain_key,
        seed_key=seed,
        custom_domain=custom_domain,
    )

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

    return zip_buffer.getvalue(), zip_name, output.seed_key, output.domain_key


@app.get("/queue/status")
async def queue_status(ticket_id: str | None = Query(default=None)):
    """Return live queue depth and optional position/ETA for a waiting ticket."""
    return JSONResponse(await generation_queue.snapshot(ticket_id=ticket_id))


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
    client_ticket_id: str = Form(""),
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
        ticket, wait_seconds = await generation_queue.acquire(ticket_id=client_ticket_id or None)
    except QueueFullError as exc:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": str(exc), "domains": _domain_options()},
            status_code=503,
            headers={"Retry-After": "15"},
        )
    except QueueTimeoutError as exc:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": str(exc), "domains": _domain_options()},
            status_code=504,
        )

    started = time.monotonic()
    duration: float | None = None
    try:
        zip_bytes, zip_name, used_seed, used_domain_key = await asyncio.to_thread(
            _build_assignment_zip,
            student_name,
            roll_number,
            student_class,
            effective_domain_key,
            seed,
            custom_domain,
        )
        duration = time.monotonic() - started

        if custom_domain is not None and should_save and effective_domain_key:
            save_status = await asyncio.to_thread(
                dispatch_save_schema_workflow,
                effective_domain_key,
                custom_domain,
            )

        headers = {
            "Content-Disposition": f'attachment; filename="{zip_name}"',
            "X-Generation-Seed": used_seed,
            "X-Domain-Key": used_domain_key,
            "X-Queue-Wait-Seconds": f"{wait_seconds:.1f}",
        }
        if save_status:
            headers["X-Schema-Save-Status"] = save_status

        return StreamingResponse(
            io.BytesIO(zip_bytes),
            media_type="application/zip",
            headers=headers,
        )

    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": f"Pipeline error: {exc}", "domains": _domain_options()},
            status_code=500,
        )
    finally:
        await generation_queue.release(ticket, duration_seconds=duration)


@app.get("/health")
async def health():
    """Health check endpoint for Docker."""
    return {"status": "ok"}
