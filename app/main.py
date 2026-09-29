"""
DBMS Assignment Generator — FastAPI application.
Server-rendered Jinja2 templates with JWT cookie auth and Razorpay payments.
"""

from __future__ import annotations

import io
import os
import re
import zipfile
from typing import Optional

from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app.models import User, Domain, GenerationHistory, Payment, RoleEnum
from app.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.payment_service import payment_service
from app.pipeline import run_pipeline
from app.pdf_generator import generate_pdf
from app.er_diagram import generate_er_diagram_svg
from app.domains import DOMAIN_SCHEMAS

import jwt
from datetime import timedelta

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(title="DBMS Assignment Generator", docs_url=None, redoc_url=None)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Create static dir if it doesn't exist
static_dir = os.path.join(BASE_DIR, "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_current_user_from_cookie(request: Request, db: Session) -> Optional[User]:
    """Extract user from JWT cookie. Returns None if not logged in."""
    token = request.cookies.get("access_token")
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return db.query(User).filter(User.id == int(user_id)).first()
    except (jwt.PyJWTError, ValueError):
        return None


def _require_login(request: Request, db: Session) -> User:
    """Get current user or raise redirect to login."""
    user = _get_current_user_from_cookie(request, db)
    if not user:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def _flash_context(request: Request, db: Session, **extra) -> dict:
    """Build common template context."""
    user = _get_current_user_from_cookie(request, db)
    return {"request": request, "user": user, **extra}


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def landing(request: Request, db: Session = Depends(get_db)):
    ctx = _flash_context(request, db)
    return templates.TemplateResponse("index.html", ctx)


@app.get("/privacy", response_class=HTMLResponse)
def privacy(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("privacy.html", _flash_context(request, db))


@app.get("/terms", response_class=HTMLResponse)
def terms(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("terms.html", _flash_context(request, db))


@app.get("/refund", response_class=HTMLResponse)
def refund(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("refund.html", _flash_context(request, db))


# ---------------------------------------------------------------------------
# Auth: Register
# ---------------------------------------------------------------------------
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("register.html", _flash_context(request, db))


@app.post("/register", response_class=HTMLResponse)
def register_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    ctx = _flash_context(request, db)

    if password != confirm_password:
        ctx["error"] = "Passwords do not match."
        return templates.TemplateResponse("register.html", ctx)

    if len(password) < 6:
        ctx["error"] = "Password must be at least 6 characters."
        return templates.TemplateResponse("register.html", ctx)

    existing = db.query(User).filter(User.email == email.lower().strip()).first()
    if existing:
        ctx["error"] = "An account with this email already exists."
        return templates.TemplateResponse("register.html", ctx)

    user = User(
        email=email.lower().strip(),
        hashed_password=get_password_hash(password),
        role=RoleEnum.user,
    )
    db.add(user)
    db.commit()

    # Auto-login after registration
    token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    response = RedirectResponse(url="/generator", status_code=303)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
    )
    return response


# ---------------------------------------------------------------------------
# Auth: Login / Logout
# ---------------------------------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse("login.html", _flash_context(request, db))


@app.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    ctx = _flash_context(request, db)
    user = db.query(User).filter(User.email == email.lower().strip()).first()
    if not user or not verify_password(password, user.hashed_password):
        ctx["error"] = "Invalid email or password."
        return templates.TemplateResponse("login.html", ctx)

    token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    response = RedirectResponse(url="/generator", status_code=303)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
    )
    return response


@app.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response


# ---------------------------------------------------------------------------
# Generator page (requires login)
# ---------------------------------------------------------------------------
@app.get("/generator", response_class=HTMLResponse)
def generator_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    domains = list(DOMAIN_SCHEMAS.items())  # (key, schema) pairs
    ctx = _flash_context(request, db, domains=domains, price=payment_service.price_inr)
    return templates.TemplateResponse("generator.html", ctx)


# ---------------------------------------------------------------------------
# Payment: Create Razorpay order
# ---------------------------------------------------------------------------
@app.post("/create-order")
def create_order(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return JSONResponse({"error": "Not authenticated"}, status_code=401)

    order = payment_service.create_order()

    # Record payment in DB
    payment = Payment(
        user_id=user.id,
        amount=payment_service.price_inr,
        currency="INR",
        razorpay_order_id=order["id"],
        status="created",
    )
    db.add(payment)
    db.commit()

    return JSONResponse({
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": payment_service.key_id,
        "payment_db_id": payment.id,
    })


# ---------------------------------------------------------------------------
# Generate: runs pipeline after payment verification
# ---------------------------------------------------------------------------
@app.post("/generate", response_class=HTMLResponse)
def generate(
    request: Request,
    student_name: str = Form(...),
    roll_number: str = Form(...),
    student_class: str = Form(...),
    domain_key: str = Form(...),
    num_tables: int = Form(4),
    num_rows: int = Form(10),
    razorpay_order_id: str = Form(""),
    razorpay_payment_id: str = Form(""),
    razorpay_signature: str = Form(""),
    payment_db_id: int = Form(0),
    db: Session = Depends(get_db),
):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    ctx = _flash_context(request, db)

    # --- Backend payment verification ---
    if razorpay_order_id and razorpay_payment_id and razorpay_signature:
        verified = payment_service.verify_payment(
            razorpay_order_id, razorpay_payment_id, razorpay_signature
        )
        if not verified:
            ctx["error"] = "Payment verification failed. Please try again."
            return templates.TemplateResponse("generator.html", {
                **ctx,
                "domains": list(DOMAIN_SCHEMAS.items()),
                "price": payment_service.price_inr,
            })

        # Update payment record
        if payment_db_id:
            payment = db.query(Payment).filter(Payment.id == payment_db_id).first()
            if payment and payment.user_id == user.id:
                payment.razorpay_payment_id = razorpay_payment_id
                payment.razorpay_signature = razorpay_signature
                payment.status = "paid"
                db.commit()

    # --- Clamp values ---
    num_tables = max(4, min(num_tables, 8))
    num_rows = max(5, min(num_rows, 100))

    # --- Run pipeline ---
    try:
        output = run_pipeline(
            student_name=student_name,
            roll_number=roll_number,
            student_class=student_class,
            domain_key=domain_key if domain_key in DOMAIN_SCHEMAS else None,
            num_rows=num_rows,
            num_tables=num_tables,
        )
    except Exception as e:
        ctx["error"] = f"Generation failed: {str(e)}"
        return templates.TemplateResponse("generator.html", {
            **ctx,
            "domains": list(DOMAIN_SCHEMAS.items()),
            "price": payment_service.price_inr,
        })

    # --- Build output files ---
    safe_roll = re.sub(r"[^a-zA-Z0-9_-]", "_", roll_number)

    # PDF
    pdf_bytes = generate_pdf(
        student_name, roll_number, student_class,
        output.domain_name, output.results, output.connection_id,
    )

    # ER Diagram SVG
    try:
        svg_content = generate_er_diagram_svg(output.domain)
        svg_bytes = svg_content.encode("utf-8")
    except Exception:
        svg_bytes = b"<svg><text>ER diagram generation requires Graphviz</text></svg>"

    # Raw SQL text
    raw_sql = "\n\n".join([res.sql for res in output.results if res.show_in_pdf])

    # ZIP everything
    zip_name = f"{safe_roll}_lab_assignment.zip"
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{safe_roll}_mysql_lab.pdf", pdf_bytes)
        zf.writestr(f"{safe_roll}_er_diagram.svg", svg_bytes)
        zf.writestr(f"{safe_roll}_raw_queries.txt", raw_sql.encode("utf-8"))
    zip_bytes = zip_buffer.getvalue()

    # --- Save to history ---
    domain_obj = db.query(Domain).filter(Domain.name == output.domain_key).first()
    history = GenerationHistory(
        user_id=user.id,
        domain_id=domain_obj.id if domain_obj else None,
        domain_key=output.domain_key,
        student_name=student_name,
        roll_number=roll_number,
        student_class=student_class,
        num_tables=num_tables,
        num_rows=num_rows,
        filename=zip_name,
        file_data=zip_bytes,
        payment_id=payment_db_id if payment_db_id else None,
        status="completed",
    )
    db.add(history)
    db.commit()
    db.refresh(history)

    return RedirectResponse(url=f"/result/{history.id}", status_code=303)


# ---------------------------------------------------------------------------
# Result page
# ---------------------------------------------------------------------------
@app.get("/result/{history_id}", response_class=HTMLResponse)
def result_page(history_id: int, request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    history = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == user.id,
    ).first()

    if not history:
        raise HTTPException(status_code=404, detail="Generation not found")

    ctx = _flash_context(request, db, history=history)
    return templates.TemplateResponse("result.html", ctx)


# ---------------------------------------------------------------------------
# Download file
# ---------------------------------------------------------------------------
@app.get("/download/{history_id}")
def download_file(history_id: int, request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    history = db.query(GenerationHistory).filter(
        GenerationHistory.id == history_id,
        GenerationHistory.user_id == user.id,
    ).first()

    if not history or not history.file_data:
        raise HTTPException(status_code=404, detail="File not found")

    return StreamingResponse(
        io.BytesIO(history.file_data),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={history.filename}"},
    )


# ---------------------------------------------------------------------------
# History page
# ---------------------------------------------------------------------------
@app.get("/history", response_class=HTMLResponse)
def history_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    histories = (
        db.query(GenerationHistory)
        .filter(GenerationHistory.user_id == user.id)
        .order_by(GenerationHistory.timestamp.desc())
        .all()
    )

    ctx = _flash_context(request, db, histories=histories)
    return templates.TemplateResponse("history.html", ctx)


# ---------------------------------------------------------------------------
# Admin page
# ---------------------------------------------------------------------------
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user_from_cookie(request, db)
    if not user or user.role != RoleEnum.admin:
        return RedirectResponse(url="/", status_code=303)

    users_count = db.query(User).count()
    generations_count = db.query(GenerationHistory).count()
    total_revenue = db.query(Payment).filter(Payment.status == "paid").with_entities(
        db.query(Payment.amount).filter(Payment.status == "paid")
    ).all()
    revenue = sum(p[0] for p in db.query(Payment.amount).filter(Payment.status == "paid").all())

    ctx = _flash_context(
        request, db,
        users_count=users_count,
        generations_count=generations_count,
        total_revenue=revenue,
    )
    return templates.TemplateResponse("admin.html", ctx)
