"""
Auto-discovered database domain schemas for DBMS lab assignments.

Each domain lives as its own JSON file under ``app/domains_data/<key>.json``
with at least 4 main tables plus 1 dummy table for ALTER/DROP tasks.
To add a new domain, drop a new JSON file into ``app/domains_data/`` and run
``python -m app.domains`` to validate it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

DOMAINS_DATA_DIR = Path(__file__).resolve().parent / "domains_data"

_REQUIRED_COLUMN_KEYS = (
    "name",
    "type",
    "primary_key",
    "auto_increment",
    "not_null",
    "unique",
    "default",
)


def _validate_table(key: str, table: Any, *, require_pk: bool) -> list[str]:
    errors: list[str] = []
    if not isinstance(table, dict):
        return [f"{key}: table definition must be an object"]

    name = table.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{key}: table is missing a valid 'name'")
        name = "<unnamed>"

    columns = table.get("columns")
    if not isinstance(columns, list) or not columns:
        errors.append(f"{key}.{name}: 'columns' must be a non-empty list")
        return errors

    col_names: set[str] = set()
    has_pk = False
    for col in columns:
        if not isinstance(col, dict):
            errors.append(f"{key}.{name}: column entry must be an object")
            continue
        missing = [k for k in _REQUIRED_COLUMN_KEYS if k not in col]
        if missing:
            errors.append(f"{key}.{name}: column missing keys {missing}")
            continue
        col_name = col["name"]
        if not isinstance(col_name, str) or not col_name.strip():
            errors.append(f"{key}.{name}: column has invalid 'name'")
            continue
        if col_name in col_names:
            errors.append(f"{key}.{name}: duplicate column '{col_name}'")
        col_names.add(col_name)
        if col.get("primary_key"):
            has_pk = True

    if require_pk and not has_pk:
        errors.append(f"{key}.{name}: main table must define a primary key")

    if not isinstance(table.get("foreign_keys", []), list):
        errors.append(f"{key}.{name}: 'foreign_keys' must be a list")

    return errors


def validate_domain(key: str, domain: Any) -> list[str]:
    """Validate a single domain schema dict and return a list of error strings."""
    if not isinstance(domain, dict):
        return [f"{key}: domain JSON root must be an object"]

    errors: list[str] = []
    display_name = domain.get("display_name")
    if not isinstance(display_name, str) or not display_name.strip():
        errors.append(f"{key}: missing or empty 'display_name'")

    main_tables = domain.get("main_tables")
    if not isinstance(main_tables, list) or len(main_tables) < 4:
        errors.append(f"{key}: 'main_tables' must contain at least 4 tables")
        return errors

    dummy_table = domain.get("dummy_table")
    if not isinstance(dummy_table, dict):
        errors.append(f"{key}: missing 'dummy_table' object")
        return errors

    for table in main_tables:
        errors.extend(_validate_table(key, table, require_pk=True))
    errors.extend(_validate_table(key, dummy_table, require_pk=False))

    if errors:
        return errors

    all_tables = main_tables + [dummy_table]
    table_cols: dict[str, set[str]] = {}
    for table in all_tables:
        tname = table["name"]
        if tname in table_cols:
            errors.append(f"{key}: duplicate table name '{tname}'")
        table_cols[tname] = {col["name"] for col in table["columns"]}

    if errors:
        return errors

    for table in all_tables:
        tname = table["name"]
        for fk in table.get("foreign_keys", []):
            fk_col = fk.get("column")
            ref_table = fk.get("references_table")
            ref_col = fk.get("references_column")
            if fk_col not in table_cols[tname]:
                errors.append(f"{key}.{tname}: FK column '{fk_col}' not found in table")
            if ref_table not in table_cols:
                errors.append(f"{key}.{tname}: FK references unknown table '{ref_table}'")
            elif ref_col not in table_cols[ref_table]:
                errors.append(
                    f"{key}.{tname}: FK references unknown column '{ref_table}.{ref_col}'"
                )

    if errors:
        return errors

    ordered = get_insert_order(domain)
    if len(ordered) != len(all_tables):
        errors.append(f"{key}: circular foreign-key dependency detected")

    return errors


def validate_all_domains(schemas: dict[str, dict[str, Any]]) -> list[str]:
    """Validate every loaded domain schema and return all errors found."""
    if not schemas:
        return ["No domain JSON files found in app/domains_data/"]
    errors: list[str] = []
    for key, domain in sorted(schemas.items()):
        errors.extend(validate_domain(key, domain))
    return errors


def load_domains(data_dir: Path = DOMAINS_DATA_DIR) -> dict[str, dict[str, Any]]:
    """Load and return all ``*.json`` domain schemas sorted by domain key."""
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Domains directory not found: {data_dir}")

    schemas: dict[str, dict[str, Any]] = {}
    for json_path in sorted(data_dir.glob("*.json")):
        key = json_path.stem
        with json_path.open("r", encoding="utf-8") as fh:
            schemas[key] = json.load(fh)
    return schemas


def get_all_tables(domain: dict) -> list[dict]:
    """Return all tables (main tables + dummy) for a domain."""
    return domain["main_tables"] + [domain["dummy_table"]]


def get_insert_order(domain: dict) -> list[dict]:
    """
    Topologically sort tables so parent tables are inserted before children.
    Only considers the main tables plus dummy (dummy has no FKs).
    """
    tables = get_all_tables(domain)
    table_map = {t["name"]: t for t in tables}
    in_degree: dict[str, int] = {t["name"]: 0 for t in tables}
    dependents: dict[str, list[str]] = {t["name"]: [] for t in tables}

    for table in tables:
        for fk in table["foreign_keys"]:
            parent = fk["references_table"]
            if parent in table_map:
                in_degree[table["name"]] += 1
                dependents[parent].append(table["name"])

    queue = [name for name, deg in in_degree.items() if deg == 0]
    ordered_names: list[str] = []

    while queue:
        current = queue.pop(0)
        ordered_names.append(current)
        for child in dependents[current]:
            in_degree[child] -= 1
            if in_degree[child] == 0:
                queue.append(child)

    return [table_map[name] for name in ordered_names]


def get_delete_order(domain: dict) -> list[dict]:
    """Reverse of insert order — children deleted before parents."""
    return list(reversed(get_insert_order(domain)))


def get_main_tables(domain: dict) -> list[dict]:
    """Return only the main tables."""
    return domain["main_tables"]


def get_domain_keys() -> list[str]:
    """Return sorted list of all loaded domain keys."""
    return sorted(DOMAIN_SCHEMAS.keys())


DOMAIN_SCHEMAS: dict[str, dict[str, Any]] = load_domains()

_startup_errors = validate_all_domains(DOMAIN_SCHEMAS)
if _startup_errors:
    raise ValueError(
        "Invalid domain schema(s) detected:\n" + "\n".join(f" - {e}" for e in _startup_errors)
    )


if __name__ == "__main__":
    errors = validate_all_domains(DOMAIN_SCHEMAS)
    if errors:
        print(f"DOMAIN VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        sys.exit(1)
    print(f"DOMAINS_VALID {len(DOMAIN_SCHEMAS)} domains loaded from {DOMAINS_DATA_DIR}")
