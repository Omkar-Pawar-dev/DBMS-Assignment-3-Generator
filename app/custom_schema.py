"""
Custom user-defined database schema parsing, validation, and optional
GitHub Actions repository submission.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from app.domains import DOMAIN_SCHEMAS, validate_domain

CUSTOM_DOMAIN_OPTION = "__custom__"
_DOMAIN_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{1,48}$")
_SQL_COMMENT_LINE_RE = re.compile(r"--[^\n]*")
_SQL_COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_CREATE_TABLE_RE = re.compile(
    r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\((.*?)\)\s*(?:ENGINE\s*=[^;]*)?;",
    re.IGNORECASE | re.DOTALL,
)
_TABLE_FK_RE = re.compile(
    r"(?:CONSTRAINT\s+`?[A-Za-z0-9_]+`?\s+)?FOREIGN\s+KEY\s*\(\s*`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\)\s*"
    r"REFERENCES\s+`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\(\s*`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\)",
    re.IGNORECASE,
)
_TABLE_PK_RE = re.compile(
    r"PRIMARY\s+KEY\s*\(([^)]+)\)",
    re.IGNORECASE,
)
_INLINE_FK_RE = re.compile(
    r"REFERENCES\s+`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\(\s*`?([A-Za-z_][A-Za-z0-9_]*)`?\s*\)",
    re.IGNORECASE,
)
_DEFAULT_RE = re.compile(
    r"\bDEFAULT\s+('(?:[^']|'')*'|\"[^\"]*\"|[^\s,]+)",
    re.IGNORECASE,
)


def slugify_domain_key(name: str) -> str:
    """Convert a human-readable display name into a safe domain file key."""
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    if not slug:
        slug = "custom_domain"
    if not slug[0].isalpha():
        slug = f"d_{slug}"
    slug = slug[:48].rstrip("_")
    if len(slug) < 2:
        slug = f"{slug}_db"
    return slug


def _split_top_level_commas(body: str) -> list[str]:
    """Split SQL CREATE TABLE body by commas outside parentheses and quotes."""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    quote: str | None = None
    for ch in body:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == "," and depth == 0:
            item = "".join(buf).strip()
            if item:
                parts.append(item)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _normalize_column(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": str(raw.get("name", "")).strip(),
        "type": str(raw.get("type", "")).strip().upper(),
        "primary_key": bool(raw.get("primary_key", False)),
        "auto_increment": bool(raw.get("auto_increment", False)),
        "not_null": bool(raw.get("not_null", False)),
        "unique": bool(raw.get("unique", False)),
        "default": raw.get("default", None),
    }


def _normalize_table(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("Each table entry must be a JSON object.")
    cols = raw.get("columns", [])
    if not isinstance(cols, list):
        raise ValueError("Each table's 'columns' field must be a list.")
    fks = raw.get("foreign_keys", [])
    if fks is None:
        fks = []
    if not isinstance(fks, list):
        raise ValueError("Each table's 'foreign_keys' field must be a list.")
    return {
        "name": str(raw.get("name", "")).strip(),
        "columns": [_normalize_column(c) for c in cols if isinstance(c, dict)],
        "foreign_keys": [
            {
                "column": str(fk.get("column", "")).strip(),
                "references_table": str(fk.get("references_table", "")).strip(),
                "references_column": str(fk.get("references_column", "")).strip(),
            }
            for fk in fks
            if isinstance(fk, dict)
        ],
    }


def _make_default_dummy(domain_key: str) -> dict[str, Any]:
    prefix = re.sub(r"[^a-z0-9_]", "_", domain_key.lower()).strip("_") or "custom"
    return {
        "name": f"{prefix}_notes",
        "columns": [
            _normalize_column({"name": "note_id", "type": "INT"}),
            _normalize_column({"name": "note_text", "type": "VARCHAR(200)"}),
            _normalize_column({"name": "noted_on", "type": "DATE"}),
        ],
        "foreign_keys": [],
    }


def _normalize_domain(raw: Any, fallback_name: str = "") -> tuple[str, dict[str, Any]]:
    if not isinstance(raw, dict):
        raise ValueError("Custom schema JSON must be an object.")
    display_name = str(raw.get("display_name") or fallback_name or "").strip()
    if not display_name:
        raise ValueError("Please provide a schema name (display_name).")
    main_tables = raw.get("main_tables")
    if not isinstance(main_tables, list) or len(main_tables) < 4:
        raise ValueError("Schema must define at least 4 tables in 'main_tables'.")

    domain_key = slugify_domain_key(str(raw.get("key") or display_name))
    normalized_main = [_normalize_table(t) for t in main_tables]
    dummy_raw = raw.get("dummy_table")
    dummy_table = (
        _normalize_table(dummy_raw)
        if isinstance(dummy_raw, dict)
        else _make_default_dummy(domain_key)
    )
    schema = {
        "display_name": display_name,
        "main_tables": normalized_main,
        "dummy_table": dummy_table,
    }
    return domain_key, schema


def parse_sql_schema(sql_text: str, display_name: str = "") -> tuple[str, dict[str, Any]]:
    """Parse MySQL CREATE TABLE statements into a normalized domain schema dict."""
    cleaned = _SQL_COMMENT_BLOCK_RE.sub(" ", sql_text)
    cleaned = _SQL_COMMENT_LINE_RE.sub("", cleaned)

    matches = list(_CREATE_TABLE_RE.finditer(cleaned))
    if len(matches) < 4:
        raise ValueError(
            f"Found {len(matches)} CREATE TABLE statement(s). Please provide at least 4 tables ending with ';'."
        )

    tables: list[dict[str, Any]] = []
    for match in matches:
        tname = match.group(1)
        body = match.group(2)
        columns: list[dict[str, Any]] = []
        foreign_keys: list[dict[str, str]] = []
        pk_names: set[str] = set()

        for raw_item in _split_top_level_commas(body):
            upper = raw_item.upper()

            fk_match = _TABLE_FK_RE.match(raw_item)
            if fk_match:
                foreign_keys.append(
                    {
                        "column": fk_match.group(1),
                        "references_table": fk_match.group(2),
                        "references_column": fk_match.group(3),
                    }
                )
                continue

            if upper.startswith(("CONSTRAINT ", "UNIQUE ", "INDEX ", "KEY ", "CHECK ")):
                continue

            if upper.startswith("PRIMARY KEY"):
                pk_m = _TABLE_PK_RE.match(raw_item)
                if pk_m:
                    for col_tok in pk_m.group(1).split(","):
                        pk_names.add(col_tok.strip().strip("`"))
                continue

            col_m = re.match(
                r"^`?([A-Za-z_][A-Za-z0-9_]*)`?\s+([A-Za-z]+(?:\s*\(\s*\d+(?:\s*,\s*\d+)?\s*\))?)(.*)$",
                raw_item,
                re.DOTALL,
            )
            if not col_m:
                raise ValueError(f"Could not parse SQL line in table '{tname}': {raw_item}")

            col_name = col_m.group(1)
            col_type = re.sub(r"\s+", "", col_m.group(2)).upper()
            rest = col_m.group(3)
            rest_upper = rest.upper()

            default_val: str | None = None
            def_m = _DEFAULT_RE.search(rest)
            if def_m:
                default_val = def_m.group(1).strip().strip("'\"")

            inline_fk = _INLINE_FK_RE.search(rest)
            if inline_fk:
                foreign_keys.append(
                    {
                        "column": col_name,
                        "references_table": inline_fk.group(1),
                        "references_column": inline_fk.group(2),
                    }
                )

            columns.append(
                _normalize_column(
                    {
                        "name": col_name,
                        "type": col_type,
                        "primary_key": "PRIMARY KEY" in rest_upper,
                        "auto_increment": "AUTO_INCREMENT" in rest_upper,
                        "not_null": "NOT NULL" in rest_upper,
                        "unique": "UNIQUE" in rest_upper,
                        "default": default_val,
                    }
                )
            )

        for col in columns:
            if col["name"] in pk_names:
                col["primary_key"] = True

        tables.append(
            {
                "name": tname,
                "columns": columns,
                "foreign_keys": foreign_keys,
            }
        )

    effective_name = display_name.strip() or f"{tables[0]['name'].replace('_', ' ').title()} Custom"
    domain_key = slugify_domain_key(effective_name)
    main_tables = tables[:4]
    dummy_table = tables[4] if len(tables) >= 5 else _make_default_dummy(domain_key)

    return domain_key, {
        "display_name": effective_name,
        "main_tables": main_tables,
        "dummy_table": dummy_table,
    }


def parse_custom_schema(
    raw_input: str,
    mode: str = "json",
    display_name: str = "",
) -> tuple[str, dict[str, Any]]:
    """Parse and validate a user-submitted schema in json/builder/sql mode."""
    raw_input = (raw_input or "").strip()
    if not raw_input:
        raise ValueError("Custom schema content cannot be empty.")

    normalized_mode = (mode or "json").strip().lower()
    if normalized_mode == "sql":
        domain_key, schema = parse_sql_schema(raw_input, display_name=display_name)
    else:
        try:
            parsed = json.loads(raw_input)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON syntax: {exc.msg} (line {exc.lineno}).") from exc
        domain_key, schema = _normalize_domain(parsed, fallback_name=display_name)

    if not _DOMAIN_KEY_RE.match(domain_key):
        raise ValueError(f"Invalid derived domain key: '{domain_key}'.")

    errors = validate_domain(domain_key, schema)
    if errors:
        raise ValueError("Invalid schema:\n" + "\n".join(f"• {e}" for e in errors[:5]))

    return domain_key, schema


def dispatch_save_schema_workflow(domain_key: str, schema: dict[str, Any]) -> str:
    """
    Trigger the `save-schema.yml` GitHub Actions workflow on `dev` to validate,
    convert to JSON, and commit the custom schema to the repository.

    Requires server-side `GITHUB_TOKEN` (fine-grained PAT with Actions: write).
    Optional: `GITHUB_REPO` (owner/name) and `GITHUB_REF` (defaults to `dev`).
    """
    if domain_key in DOMAIN_SCHEMAS:
        return "already_exists"

    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        return "skipped_no_token"

    repo = os.getenv("GITHUB_REPO", "Omkar-Pawar-dev/DBMS-Assignment-3-Generator").strip()
    ref = os.getenv("GITHUB_REF", "dev").strip()
    url = f"https://api.github.com/repos/{repo}/actions/workflows/save-schema.yml/dispatches"

    payload = json.dumps(
        {
            "ref": ref,
            "inputs": {
                "domain_key": domain_key,
                "schema_json": json.dumps(schema, ensure_ascii=False),
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "DBMS-Assignment-3-Generator",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status in (200, 201, 204):
                return "dispatched"
            return f"error_http_{resp.status}"
    except urllib.error.HTTPError as exc:
        return f"error_http_{exc.code}"
    except Exception:
        return "error_network"
