"""
Faker-based mock data generator with type-safe SQL value formatting.
Ensures uniqueness per submission via a composite seed.
"""

from __future__ import annotations

import hashlib
import random
import re
import secrets
from datetime import datetime, time, timedelta
from typing import Any

from faker import Faker

from app.domains import DOMAIN_SCHEMAS, get_insert_order


def _sanitize_string(value: str, max_len: int = 200) -> str:
    """Remove apostrophes and cap length to prevent SQL syntax errors."""
    cleaned = value.replace("'", "").replace("\\", "").replace('"', "")
    return cleaned[:max_len]


def _varchar_max(col_type: str) -> int:
    """Extract max length from VARCHAR(n) type string."""
    match = re.search(r"VARCHAR\((\d+)\)", col_type.upper())
    return int(match.group(1)) if match else 100


def _parse_decimal_precision(col_type: str) -> tuple[int, int]:
    """Extract precision and scale from DECIMAL(p,s)."""
    match = re.search(r"DECIMAL\((\d+),(\d+)\)", col_type.upper())
    if match:
        return int(match.group(1)), int(match.group(2))
    return 10, 2


def derive_seed_from_key(seed_key: str) -> int:
    """Deterministically convert a seed string into a 31-bit integer using SHA-256."""
    digest = hashlib.sha256(seed_key.strip().encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") % (2**31)


def generate_random_seed_key() -> str:
    """Generate a fresh, unpredictable short seed token."""
    return secrets.token_hex(4)


def create_unique_seed(seed_key: str | None = None) -> int:
    """Return a deterministic integer seed derived strictly from seed_key."""
    key = (seed_key or "").strip() or generate_random_seed_key()
    return derive_seed_from_key(key)


def build_faker(seed: int) -> Faker:
    """Create a seeded Faker instance."""
    fake = Faker()
    Faker.seed(seed)
    random.seed(seed)
    return fake


def generate_value(fake: Faker, col: dict, table_name: str, row_index: int) -> Any:
    """Generate a single column value matching the SQL data type."""
    col_type = col["type"].upper()
    base = col_type.split("(")[0].strip()
    name = col["name"].lower()

    if col.get("auto_increment"):
        return None  # handled by MySQL

    # --- Exact integer-family handling (TINYINT before INT substring match) ---
    if base == "TINYINT":
        if "rating" in name or "star" in name:
            return random.randint(1, 5)
        if "grade" in name or "level" in name or "screen" in name:
            return random.randint(1, 12)
        if "quantity" in name or "credits" in name or "seats" in name or "duration" in name:
            return random.randint(1, 30)
        return random.randint(1, 100)

    if base == "SMALLINT":
        if "year" in name:
            return random.randint(1990, 2025)
        if "duration" in name or "page" in name:
            return random.randint(60, 300)
        return random.randint(1, 1000)

    if base in ("INT", "INTEGER", "BIGINT", "MEDIUMINT"):
        if "rating" in name or "gpa" in name:
            return random.randint(1, 5)
        if "age" in name or "grade" in name or "level" in name:
            return random.randint(5, 65)
        if "year" in name:
            return random.randint(1990, 2025)
        if "hour" in name:
            return random.randint(6, 22)
        if "capacity" in name or "count" in name or "fleet" in name or "screens" in name:
            return random.randint(10, 500)
        if "credits" in name or "quantity" in name or "seats" in name or "duration" in name:
            return random.randint(1, 30)
        if "data_gb" in name:
            return random.choice([5, 10, 20, 50, 100])
        if "points" in name:
            return random.randint(0, 10000)
        if "page_count" in name:
            return random.randint(100, 800)
        if "equipment" in name:
            return random.randint(5, 50)
        return random.randint(1, 9999)

    if base in ("DECIMAL", "NUMERIC"):
        precision, scale = _parse_decimal_precision(col_type)
        int_digits = max(1, precision - scale)
        max_whole = max(1, min(10 ** int_digits - 1, 99999))
        # Keep ratings small
        if "rating" in name or "gpa" in name:
            return round(random.uniform(1.0, min(5.0, float(max_whole))), scale)
        val = round(random.uniform(1, max_whole), scale)
        return val

    if col_type == "DATE":
        return fake.date_between(start_date="-3y", end_date="today").isoformat()

    if col_type == "DATETIME":
        dt = fake.date_time_between(start_date="-2y", end_date="now")
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    if col_type == "TIME":
        t = time(hour=random.randint(8, 20), minute=random.choice([0, 15, 30, 45]))
        return t.strftime("%H:%M:%S")

    # VARCHAR and text-like columns
    max_len = _varchar_max(col_type)

    if "email" in name:
        return _sanitize_string(fake.unique.email(), max_len)
    if "phone" in name or "contact" in name:
        return _sanitize_string(fake.phone_number()[:max_len], max_len)
    if "isbn" in name:
        return _sanitize_string(fake.isbn13(), max_len)
    if "passport" in name:
        return _sanitize_string(fake.bothify("??#######").upper(), max_len)
    if "license" in name or "swift" in name or "tracking" in name or "national_id" in name:
        return _sanitize_string(fake.bothify("??########").upper(), max_len)
    if "url" in name:
        return _sanitize_string(fake.url(), max_len)
    if "address" in name:
        return _sanitize_string(fake.street_address(), max_len)
    if "city" in name or "location" in name or "country" in name or "destination" in name:
        return _sanitize_string(fake.city(), max_len)
    if "name" in name or "title" in name:
        return _sanitize_string(fake.catch_phrase() if "title" in name else fake.name(), max_len)
    if "type" in name or "category" in name or "genre" in name or "status" in name:
        options = ["Standard", "Premium", "Basic", "Active", "Pending", "Completed", "Fiction", "Drama"]
        return _sanitize_string(random.choice(options), max_len)
    if "number" in name or "no" in name or "code" in name or "plate" in name:
        return _sanitize_string(fake.bothify("###??"), max_len)
    if "make" in name:
        return _sanitize_string(random.choice(["Toyota", "Honda", "Ford", "BMW", "Tesla"]), max_len)
    if "model" in name:
        return _sanitize_string(random.choice(["Sedan", "SUV", "Hatch", "Coupe"]), max_len)
    if "species" in name:
        return _sanitize_string(random.choice(["Dog", "Cat", "Bird", "Rabbit"]), max_len)
    if "blood" in name:
        return random.choice(["A+", "B+", "O+", "AB+", "A-", "O-"])
    if "diagnosis" in name or "topic" in name or "description" in name or "note" in name or "message" in name or "info" in name or "data" in name or "text" in name or "reason" in name or "body" in name:
        return _sanitize_string(fake.sentence(nb_words=6), max_len)
    if "author" in name:
        return _sanitize_string(fake.name(), max_len)
    if "industry" in name or "trade" in name or "specialty" in name or "specialization" in name or "subject" in name or "cuisine" in name or "dosage" in name or "era" in name or "season" in name or "label" in name or "network" in name:
        return _sanitize_string(fake.word().capitalize(), max_len)
    if "nationality" in name:
        return _sanitize_string(fake.country(), max_len)
    if "company" in name:
        return _sanitize_string(fake.company(), max_len)

    return _sanitize_string(fake.word(), max_len)


def generate_insert_rows(
    fake: Faker,
    table: dict,
    count: int = 10,
    fk_pools: dict[str, list[int]] | None = None,
) -> list[dict[str, Any]]:
    """
    Generate `count` rows for a table.
    fk_pools maps referenced_table -> list of valid PK values.
    """
    fk_pools = fk_pools or {}
    rows: list[dict[str, Any]] = []

    for i in range(count):
        row: dict[str, Any] = {}
        for col in table["columns"]:
            if col.get("auto_increment"):
                continue
            if any(fk["column"] == col["name"] for fk in table["foreign_keys"]):
                ref_table = next(
                    fk["references_table"]
                    for fk in table["foreign_keys"]
                    if fk["column"] == col["name"]
                )
                pool = fk_pools.get(ref_table, [])
                row[col["name"]] = random.choice(pool) if pool else 1
            else:
                row[col["name"]] = generate_value(fake, col, table["name"], i)
        rows.append(row)

    return rows


def format_sql_value(value: Any, col_type: str) -> str:
    """Format a Python value as a SQL literal."""
    if value is None:
        return "NULL"

    col_type = col_type.upper()
    if col_type in ("DATE", "DATETIME", "TIME") or "CHAR" in col_type or col_type == "TEXT":
        return f"'{value}'"
    return str(value)


def build_insert_sql(table: dict, rows: list[dict]) -> str:
    """
    Build a multi-row INSERT matching hand-formatted lab style:

        INSERT INTO Program (ProgramID, Name, CreditPoints)
        VALUES
        (1, 'Computer Science', 144),
        (2, 'Information Tech', 120),
        ...
        ;
    """
    col_map = {c["name"]: c["type"] for c in table["columns"] if not c.get("auto_increment")}
    columns = list(col_map.keys())
    col_list = ", ".join(columns)

    value_lines = []
    for row in rows:
        vals = ", ".join(format_sql_value(row[c], col_map[c]) for c in columns)
        value_lines.append(f"({vals})")

    values_block = ",\n".join(value_lines)
    return (
        f"INSERT INTO {table['name']} ({col_list})\n"
        f"VALUES\n"
        f"{values_block};"
    )


def populate_all_tables(
    domain_key: str,
    seed: int,
    domain: dict | None = None,
) -> tuple[list[tuple[dict, list[dict]]], list[str]]:
    """
    Generate 10 rows for each of the 5 tables in FK-safe order.
    Returns (table_rows_pairs, insert_sql_statements).
    """
    domain = domain if domain is not None else DOMAIN_SCHEMAS[domain_key]
    fake = build_faker(seed)
    ordered_tables = get_insert_order(domain)

    fk_pools: dict[str, list[int]] = {}
    table_data: list[tuple[dict, list[dict]]] = []
    sql_statements: list[str] = []

    for table in ordered_tables:
        rows = generate_insert_rows(fake, table, count=10, fk_pools=fk_pools)
        table_data.append((table, rows))

        # Build FK pool from generated auto-increment IDs (1..10 per table)
        pk_cols = [c for c in table["columns"] if c.get("primary_key")]
        if pk_cols:
            fk_pools[table["name"]] = list(range(1, 11))

        sql_statements.append(build_insert_sql(table, rows))

    return table_data, sql_statements
