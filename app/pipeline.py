"""
18-task sequential SQL pipeline for DBMS lab assignment generation.
Tasks are executed strictly in order — never merged.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from app.domains import DOMAIN_SCHEMAS, get_main_tables
from app.faker_data import (
    build_insert_sql,
    derive_seed_from_key,
    generate_random_seed_key,
    populate_all_tables,
)
from app.schema_builder import build_dummy_create_sql, build_task1_create_statements
from app.sql_executor import MySQLExecutor, QueryResult, make_database_name, section_banner


@dataclass
class PipelineOutput:
    """Full output of a pipeline run."""

    domain_key: str
    domain_name: str
    database_name: str
    seed: int
    seed_key: str = ""
    connection_id: int = 13
    results: list[QueryResult] = field(default_factory=list)
    table_data: list[tuple[dict, list[dict]]] = field(default_factory=list)
    domain: dict = field(default_factory=dict)


def _is_numeric_type(col_type: str) -> bool:
    """True when the SQL type is a number (not VARCHAR etc.)."""
    base = col_type.upper().split("(")[0].strip()
    return base in {
        "INT", "INTEGER", "TINYINT", "SMALLINT", "MEDIUMINT", "BIGINT",
        "DECIMAL", "NUMERIC", "FLOAT", "DOUBLE", "REAL",
    }


def _first_numeric_col(table: dict, *, allow_pk: bool = True) -> str | None:
    """Pick a numeric column for arithmetic / aggregate / update demos."""
    for col in table["columns"]:
        if col.get("primary_key") and not allow_pk:
            continue
        if _is_numeric_type(col["type"]) and not col.get("primary_key"):
            return col["name"]
    if allow_pk:
        for col in table["columns"]:
            if _is_numeric_type(col["type"]):
                return col["name"]
    return None


def _literal_for_column(col: dict, *, kind: str = "insert") -> str:
    """Build a safe SQL literal that fits the column's declared type."""
    ctype = col["type"].upper()
    base = ctype.split("(")[0].strip()
    name = col["name"].lower()

    if "CHAR" in base or base in ("TEXT", "TINYTEXT", "MEDIUMTEXT", "LONGTEXT"):
        return "'NewEntry'" if kind == "insert" else "'ViewEntry'"

    if base == "DATE":
        return "'2025-06-01'"
    if base == "DATETIME" or base == "TIMESTAMP":
        return "'2025-06-01 10:00:00'"
    if base == "TIME":
        return "'10:00:00'"

    if base in ("TINYINT",):
        return "5"
    if base in ("SMALLINT",):
        return "100"
    if base in ("INT", "INTEGER", "BIGINT", "MEDIUMINT"):
        return "50"

    if base in ("DECIMAL", "NUMERIC"):
        # DECIMAL(3,1) → keep small; DECIMAL(10,2) can take more
        m = re.search(r"DECIMAL\((\d+),(\d+)\)", ctype)
        if m:
            precision, scale = int(m.group(1)), int(m.group(2))
            int_digits = max(1, precision - scale)
            # e.g. (3,1) -> 9.9 ; (8,2) -> 99.99
            whole = min(9, 10 ** int_digits - 1) if int_digits == 1 else min(99, 10 ** int_digits - 1)
            if scale == 0:
                return str(whole)
            return f"{whole}.{'9' * min(scale, 2)}"
        return "9.9"

    if base in ("FLOAT", "DOUBLE", "REAL"):
        return "9.5"

    if "rating" in name or "star" in name:
        return "4"
    return "1"


def _uniq_cols(*names: str) -> list[str]:
    """Preserve order while dropping duplicate column names."""
    seen: list[str] = []
    for n in names:
        if n and n not in seen:
            seen.append(n)
    return seen


def _first_string_col(table: dict) -> str:
    """Pick the first string column for LIKE pattern demos."""
    for col in table["columns"]:
        if "CHAR" in col["type"].upper():
            return col["name"]
    return table["columns"][1]["name"]


def _pk_col(table: dict) -> str:
    """Return the primary key column name."""
    for col in table["columns"]:
        if col.get("primary_key"):
            return col["name"]
    return table["columns"][0]["name"]


def _run(
    executor: MySQLExecutor,
    sql: str,
    comment: str,
    results: list[QueryResult],
    *,
    show_in_pdf: bool = True,
    banners: list[str] | None = None,
    vertical: bool = False,
    blank_before: bool = False,
) -> QueryResult:
    """Execute one query, append to results, return result."""
    qr = executor.execute_with_comment(
        sql,
        comment,
        show_in_pdf=show_in_pdf,
        banner_lines=banners,
        vertical=vertical,
        blank_before=blank_before,
    )
    results.append(qr)
    return qr


def run_pipeline(
    student_name: str,
    roll_number: str,
    student_class: str,
    domain_key: str | None = None,
    seed_key: str | None = None,
    custom_domain: dict | None = None,
) -> PipelineOutput:
    """
    Execute the full 18-task pipeline for one student submission.
    Randomization (domain, mock data, connection ID) is driven strictly by seed_key.
    Student details (name, roll number, class) do not affect the seed or generated data.
    If `custom_domain` is provided, runs against it without mutating global DOMAIN_SCHEMAS.
    """
    effective_seed_key = (seed_key or "").strip() or generate_random_seed_key()
    seed = derive_seed_from_key(effective_seed_key)
    rng = random.Random(seed)

    if custom_domain is not None:
        domain = custom_domain
        domain_key = domain_key or "custom_domain"
    else:
        available = sorted(DOMAIN_SCHEMAS.keys())
        if domain_key is None:
            domain_key = rng.choice(available)
        domain = DOMAIN_SCHEMAS[domain_key]
    db_name = make_database_name(domain_key, domain["display_name"])

    executor = MySQLExecutor()
    executor.connection_id = rng.randint(8, 48)
    results: list[QueryResult] = []

    # A. DATABASE DESIGN & INITIALIZATION
    init_banners = section_banner("A. DATABASE DESIGN & INITIALIZATION")
    results.extend(executor.recreate_database(db_name))
    # Attach section banner + verify comment to the CREATE DATABASE result
    for r in results:
        if r.sql.upper().startswith("CREATE DATABASE"):
            r.banner_lines = init_banners
            r.blank_before = True
        if r.sql.upper().startswith("USE "):
            r.blank_before = False

    _run(
        executor,
        "SHOW DATABASES;",
        "-- Verify Database creation",
        results,
        blank_before=True,
    )

    main_tables = get_main_tables(domain)
    t0, t1, t2, t3 = main_tables[0], main_tables[1], main_tables[2], main_tables[3]
    dummy = domain["dummy_table"]
    dummy_name = dummy["name"]

    # ===================================================================
    # TASK 1 — Create minimum 4 tables with PK and FK
    # ===================================================================
    create_sqls = build_task1_create_statements(domain)
    for i, create_sql in enumerate(create_sqls):
        tname = main_tables[i]["name"]
        role = "Parent table" if i == 0 else ("Linked table" if main_tables[i]["foreign_keys"] else "table")
        _run(
            executor,
            create_sql,
            f"-- {i + 1}. Create {tname} table ({role})",
            results,
            blank_before=True,
        )
        _run(executor, "SHOW TABLES;", "-- Verify table creation", results)

    # ===================================================================
    # TASK 2 — Insert exactly 10 records into each of 4 tables
    # ===================================================================
    insert_banners = section_banner("B.2 INSERT RECORDS (10 Records Per Table)")
    table_data, _insert_sqls = populate_all_tables(domain_key, seed, domain=domain)

    main_names = {t["name"] for t in main_tables}
    first_insert = True
    for table, rows in table_data:
        if table["name"] not in main_names:
            continue
        banners = insert_banners if first_insert else None
        first_insert = False
        _run(
            executor,
            build_insert_sql(table, rows),
            f"-- Inserting into {table['name']}",
            results,
            banners=banners,
            blank_before=True,
        )
        _run(executor, f"SELECT * FROM {table['name']};", "", results)

    # ===================================================================
    # TASK 3 — Alter 5th table (3.1 through 3.9)
    # ===================================================================
    alter_banners = section_banner("B.3 ALTER TABLE OPERATIONS")
    _run(
        executor,
        build_dummy_create_sql(domain),
        f"-- Demo table for ALTER operations",
        results,
        banners=alter_banners,
        blank_before=True,
    )

    dummy_cols = [c for c in dummy["columns"] if not c.get("auto_increment")]
    dummy_insert_cols = ", ".join(c["name"] for c in dummy_cols)
    dummy_vals = []
    for i in range(5):
        row_vals = []
        for c in dummy_cols:
            ctype = c["type"].upper()
            base = ctype.split("(")[0]
            if base in ("INT", "TINYINT", "SMALLINT", "BIGINT"):
                row_vals.append(str(i + 1))
            elif "CHAR" in ctype:
                row_vals.append(f"'Sample note {i + 1}'")
            elif ctype == "DATE":
                row_vals.append(f"'2024-01-{10 + i:02d}'")
            else:
                row_vals.append("'default'")
        dummy_vals.append(f"({', '.join(row_vals)})")
    _run(
        executor,
        f"INSERT INTO {dummy_name} ({dummy_insert_cols}) VALUES " + ", ".join(dummy_vals) + ";",
        "",
        results,
        show_in_pdf=False,
    )

    parent_table = t0["name"]
    parent_pk = _pk_col(t0)
    dummy_pk = dummy["columns"][0]["name"]
    fk_name = f"FK_{dummy_name}_{parent_pk}"
    uq_name = f"UC_{dummy_name}_{dummy_pk}"
    chk_name = f"CK_{dummy_name}_status"

    alter_steps = [
        (f"ALTER TABLE {dummy_name} ADD PRIMARY KEY ({dummy_pk});", "-- 1) Add Primary key"),
        (f"ALTER TABLE {dummy_name} DROP PRIMARY KEY;", "-- 2) Drop Primary key"),
        (f"ALTER TABLE {dummy_name} ADD COLUMN extra_flag TINYINT DEFAULT 0;", "-- 3) Add column"),
        (
            f"ALTER TABLE {dummy_name}\nRENAME COLUMN extra_flag TO status_flag;",
            "-- 4) Rename column",
        ),
        (
            f"ALTER TABLE {dummy_name} ADD COLUMN ref_{parent_pk} INT,\n"
            f"ADD CONSTRAINT {fk_name} FOREIGN KEY (ref_{parent_pk})\n"
            f"REFERENCES {parent_table}({parent_pk});",
            "-- 5) Add Foreign key",
        ),
        (
            f"ALTER TABLE {dummy_name} ADD\nCONSTRAINT {uq_name} UNIQUE ({dummy_pk});",
            "-- 6) Add UNIQUE constraint",
        ),
        (
            f"ALTER TABLE {dummy_name} ADD\nCONSTRAINT {chk_name}\nCHECK (status_flag >= 0);",
            "-- 7) Add CHECK constraint",
        ),
        (
            f"ALTER TABLE {dummy_name}\nMODIFY status_flag TINYINT NOT NULL;",
            "-- 8) Add NOT NULL constraint",
        ),
        (
            f"ALTER TABLE {dummy_name} MODIFY status_flag SMALLINT;",
            "-- 9) Modify column and its data type",
        ),
    ]
    for sql, comment in alter_steps:
        _run(executor, sql, comment, results, blank_before=True)
        _run(executor, f"DESC {dummy_name};", "-- Verification", results)

    # ===================================================================
    # TASK 4 — Drop table
    # ===================================================================
    _run(
        executor,
        f"DROP TABLE {dummy_name};",
        "-- Drop demo table",
        results,
        banners=section_banner("B.4 DROP TABLE"),
        blank_before=True,
    )
    _run(executor, "SHOW TABLES;", "-- Verification", results)

    # ===================================================================
    # TASK 5 — DML: Insert, Select, Update, Delete (1 each)
    # ===================================================================
    t0_name = t0["name"]
    t0_pk = _pk_col(t0)
    t0_cols = [c for c in t0["columns"] if not c.get("auto_increment")]
    ins_cols = ", ".join(c["name"] for c in t0_cols)
    ins_vals = ", ".join(_literal_for_column(c, kind="insert") for c in t0_cols)
    dml_banners = section_banner("B.5 PERFORM DML COMMANDS")
    _run(
        executor,
        f"INSERT INTO {t0_name}\n({ins_cols})\nVALUES ({ins_vals});",
        "-- 1) Insert",
        results,
        banners=dml_banners,
        blank_before=True,
    )
    _run(executor, f"SELECT * FROM {t0_name};", "", results)

    _run(executor, f"SELECT * FROM {t0_name}\nWHERE {t0_pk} <= 5;", "-- 2) Select", results, blank_before=True)

    num_col = _first_numeric_col(t0, allow_pk=False)
    if num_col:
        _run(
            executor,
            f"UPDATE {t0_name} SET {num_col} = {num_col} + 1\nWHERE {t0_pk} = 1;",
            "-- 3) Update",
            results,
            blank_before=True,
        )
    else:
        _run(
            executor,
            f"UPDATE {t0_name} SET {_first_string_col(t0)} = 'UpdatedValue'\nWHERE {t0_pk} = 1;",
            "-- 3) Update",
            results,
            blank_before=True,
        )
    _run(executor, f"SELECT * FROM {t0_name} WHERE {t0_pk} = 1;", "", results)

    child_table = t3
    child_name = child_table["name"]
    child_pk = _pk_col(child_table)
    _run(
        executor,
        f"DELETE FROM {child_name} WHERE {child_pk} = 10;",
        "-- 4) Delete",
        results,
        blank_before=True,
    )
    _run(executor, f"SELECT * FROM {child_name} WHERE {child_pk} = 10;", "", results)

    # ===================================================================
    # TASK 6 — Index operations
    # ===================================================================
    idx_col = _first_string_col(t1)
    t1_pk = _pk_col(t1)
    idx_name = f"idx_{idx_col}"
    uidx_name = f"idx_{t1['name']}_uq"
    idx_banners = section_banner("B.6 INDEX OPERATIONS")
    _run(
        executor,
        f"CREATE INDEX {idx_name}\nON {t1['name']}({idx_col});",
        "-- 1) Create Index",
        results,
        banners=idx_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SHOW INDEX FROM {t1['name']} \\G",
        "-- Verification",
        results,
        vertical=True,
    )
    _run(
        executor,
        f"CREATE UNIQUE INDEX\n{uidx_name} ON {t1['name']}({t1_pk});",
        "-- 2) Create Unique Index",
        results,
        blank_before=True,
    )
    _run(
        executor,
        f"SHOW INDEX FROM {t1['name']} \\G",
        "-- Verification",
        results,
        vertical=True,
    )
    _run(
        executor,
        f"ALTER TABLE {t1['name']}\nDROP INDEX {idx_name};",
        "-- 3) Drop Index",
        results,
        blank_before=True,
    )
    _run(
        executor,
        f"SHOW INDEX FROM {t1['name']} \\G",
        "-- Verification",
        results,
        vertical=True,
    )

    # ===================================================================
    # TASK 7 — 6 Relational Operators
    # ===================================================================
    num_col_t0 = _first_numeric_col(t0, allow_pk=False) or _pk_col(t0)
    str_col = _first_string_col(t0)
    rel_banners = section_banner("B.7 RELATIONAL OPERATORS")
    ops = [
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} = 5;", "-- Equal to"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} < 5;", "-- Less than"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} > 5;", "-- Greater than"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} <= 5;", "-- Less than equal to"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} >= 5;", "-- Greater than equal to"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} <> 5;", "-- Not equal to"),
    ]
    for i, (sql, comment) in enumerate(ops):
        _run(
            executor,
            sql,
            comment,
            results,
            banners=rel_banners if i == 0 else None,
            blank_before=True,
        )

    # ===================================================================
    # TASK 8 — 3 Boolean operators (AND, OR, NOT)
    # ===================================================================
    bool_banners = section_banner("B.8 BOOLEAN OPERATORS")
    bool_ops = [
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} > 3 AND {num_col_t0} < 8;", "-- AND"),
        (f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} < 3 OR {num_col_t0} > 8;", "-- OR"),
        (f"SELECT * FROM {t0_name}\nWHERE NOT ({num_col_t0} = 5);", "-- NOT"),
    ]
    for i, (sql, comment) in enumerate(bool_ops):
        _run(
            executor,
            sql,
            comment,
            results,
            banners=bool_banners if i == 0 else None,
            blank_before=True,
        )

    # ===================================================================
    # TASK 9 — Pattern Matching with LIKE
    # ===================================================================
    like_banners = section_banner("B.9 PATTERN MATCHING (LIKE)")
    like_ops = [
        (f"SELECT * FROM {t0_name}\nWHERE {str_col} LIKE '%a%';", "-- 1) Matches any string containing 'a'"),
        (f"SELECT * FROM {t0_name}\nWHERE {str_col} LIKE '%on';", "-- 2) Matches any string ending with 'on'"),
        (f"SELECT * FROM {t0_name}\nWHERE {str_col} LIKE 'A%';", "-- 3) Matches any string starting with 'A'"),
        (f"SELECT * FROM {t0_name}\nWHERE {str_col} LIKE '_a%';", "-- 4) Matches with underscore wildcard"),
    ]
    for i, (sql, comment) in enumerate(like_ops):
        _run(
            executor,
            sql,
            comment,
            results,
            banners=like_banners if i == 0 else None,
            blank_before=True,
        )

    # ===================================================================
    # TASK 10 — 5 Arithmetic operators
    # ===================================================================
    arith_banners = section_banner("B.10 ARITHMETIC OPERATORS")
    arith_ops = [
        (f"SELECT {t0_pk}, {num_col_t0} + 10 FROM {t0_name};", "-- Addition"),
        (f"SELECT {t0_pk}, {num_col_t0} - 1 FROM {t0_name};", "-- Subtraction"),
        (f"SELECT {t0_pk}, {num_col_t0} * 2 FROM {t0_name};", "-- Multiplication"),
        (f"SELECT {t0_pk}, {num_col_t0} / 2 FROM {t0_name};", "-- Division"),
        (f"SELECT {t0_pk}, {num_col_t0} % 3 FROM {t0_name};", "-- Modulo"),
    ]
    for i, (sql, comment) in enumerate(arith_ops):
        _run(
            executor,
            sql,
            comment,
            results,
            banners=arith_banners if i == 0 else None,
            blank_before=True,
        )

    # ===================================================================
    # TASK 11 — 5 Aggregate functions
    # ===================================================================
    agg_banners = section_banner("B.11 AGGREGATE FUNCTIONS")
    agg_ops = [
        (f"SELECT COUNT(*) FROM {t0_name};", "-- COUNT"),
        (f"SELECT SUM({num_col_t0}) FROM {t0_name};", "-- SUM"),
        (f"SELECT AVG({num_col_t0}) FROM {t0_name};", "-- AVG"),
        (f"SELECT MIN({num_col_t0}) FROM {t0_name};", "-- MIN"),
        (f"SELECT MAX({num_col_t0}) FROM {t0_name};", "-- MAX"),
    ]
    for i, (sql, comment) in enumerate(agg_ops):
        _run(
            executor,
            sql,
            comment,
            results,
            banners=agg_banners if i == 0 else None,
            blank_before=True,
        )

    # ===================================================================
    # TASK 12 — GROUP BY and HAVING
    # ===================================================================
    group_banners = section_banner("B.12 GROUPING FUNCTIONS")
    group_col = str_col
    _run(
        executor,
        f"SELECT {group_col}, COUNT(*)\nFROM {t0_name} GROUP BY {group_col};",
        "-- 1) group by",
        results,
        banners=group_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT {group_col}, COUNT(*)\nFROM {t0_name}\nGROUP BY {group_col} HAVING COUNT(*) > 0;",
        "-- 2) group by and having clause",
        results,
        blank_before=True,
    )

    # ===================================================================
    # TASK 13 — Set operations: UNION and MINUS (EXCEPT)
    # ===================================================================
    set_banners = section_banner("B.13 SET OPERATIONS")
    _run(
        executor,
        f"SELECT {t0_pk} FROM {t0_name}\nWHERE {t0_pk} <= 5\nUNION\nSELECT {t0_pk} FROM {t0_name}\nWHERE {t0_pk} > 5;",
        "-- UNION",
        results,
        banners=set_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT {t0_pk} FROM {t0_name}\nWHERE {t0_pk} <= 10\nEXCEPT\nSELECT {t0_pk} FROM {t0_name}\nWHERE {t0_pk} <= 5;",
        "-- MINUS (EXCEPT in MySQL)",
        results,
        blank_before=True,
    )

    # ===================================================================
    # TASK 14 — IN and NOT IN
    # ===================================================================
    in_banners = section_banner("B.14 IN & NOT IN")
    _run(
        executor,
        f"SELECT * FROM {t0_name}\nWHERE {t0_pk} IN (1, 2, 3);",
        "-- IN",
        results,
        banners=in_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT * FROM {t0_name}\nWHERE {t0_pk} NOT IN (99, 100);",
        "-- NOT IN",
        results,
        blank_before=True,
    )

    # ===================================================================
    # TASK 15 — Subqueries
    # ===================================================================
    sub_banners = section_banner("B.15 COMPLEX QUERIES (SUBQUERIES)")
    _run(
        executor,
        f"SELECT * FROM {t0_name}\nWHERE {num_col_t0} > (SELECT AVG({num_col_t0})\nFROM {t0_name});",
        "-- Example 1: values above average",
        results,
        banners=sub_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT * FROM {t0_name}\nWHERE {t0_pk} IN (SELECT {t0_pk}\nFROM {t0_name}\nWHERE {num_col_t0} > 3);",
        "-- Example 2: IN subquery",
        results,
        blank_before=True,
    )

    # ===================================================================
    # TASK 16 — DDL on Views
    # ===================================================================
    view_banners = section_banner("B.16 DDL COMMANDS ON VIEW")
    view1 = f"{t0_name}_view"
    view2 = f"{t0_name}_{t1['name']}_view"
    view3 = f"{t0_name}_check_view"
    view_cols = _uniq_cols(t0_pk, str_col, num_col_t0)
    view_col_sql = ", ".join(view_cols)

    _run(
        executor,
        f"CREATE VIEW {view1} AS\nSELECT {view_col_sql} FROM {t0_name};",
        "-- 1) Create View on one table",
        results,
        banners=view_banners,
        blank_before=True,
    )
    _run(executor, f"DESC {view1};", "-- Verification", results)

    fk_to_t0 = next((fk["column"] for fk in t1["foreign_keys"] if fk["references_table"] == t0_name), t1_pk)
    _run(
        executor,
        f"CREATE VIEW {view2} AS\nSELECT a.{t0_pk}, a.{str_col}, b.{_first_string_col(t1)}\n"
        f"FROM {t0_name} a\nJOIN {t1['name']} b ON a.{t0_pk} = b.{fk_to_t0};",
        "-- 2) Create View on two or more tables (Join)",
        results,
        blank_before=True,
    )
    _run(executor, f"DESC {view2};", "-- Verification", results)

    _run(
        executor,
        f"CREATE VIEW {view3} AS\nSELECT {view_col_sql} FROM {t0_name}\n"
        f"WHERE {num_col_t0} > 0\nWITH CHECK OPTION;",
        "-- 3) Create View with WITH CHECK OPTION",
        results,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT TABLE_NAME, CHECK_OPTION\nFROM INFORMATION_SCHEMA.VIEWS\nWHERE TABLE_NAME = '{view3}';",
        "-- Verification",
        results,
    )

    doubled_src = num_col_t0
    _run(
        executor,
        f"CREATE OR REPLACE VIEW {view1} AS\nSELECT {view_col_sql},\n"
        f"({doubled_src} * 2) AS doubled FROM {t0_name};",
        "-- 4) Alter View: Add column in View",
        results,
        blank_before=True,
    )
    _run(executor, f"DESC {view1};", "-- Verification", results)

    _run(
        executor,
        f"CREATE OR REPLACE VIEW {view1} AS\nSELECT {t0_pk}, {str_col} FROM {t0_name};",
        "-- 4) Alter View: Remove column from View",
        results,
        blank_before=True,
    )
    _run(executor, f"DESC {view1};", "-- Verification", results)

    _run(executor, f"DROP VIEW {view3};", "-- 5) Drop View", results, blank_before=True)
    _run(executor, "SHOW FULL TABLES WHERE Table_type = 'VIEW';", "-- Verification", results)

    _run(
        executor,
        f"CREATE OR REPLACE\nVIEW {view1} (id, name_label) AS\n"
        f"SELECT {t0_pk}, {str_col}\nFROM {t0_name};",
        "-- 6) Rename columns/attributes of View",
        results,
        blank_before=True,
    )
    _run(executor, f"DESC {view1};", "-- Verification", results)

    # ===================================================================
    # TASK 17 — DML on Views
    # ===================================================================
    dmlv_banners = section_banner("B.17 DML COMMANDS ON VIEW")
    upd_view = f"{t0_name}_upd_view"
    upd_cols = [c for c in t0["columns"] if not c.get("auto_increment")]
    upd_col_list = ", ".join(c["name"] for c in upd_cols)
    _run(
        executor,
        f"CREATE OR REPLACE VIEW {upd_view} AS SELECT * FROM {t0_name};",
        "",
        results,
        show_in_pdf=False,
    )
    _run(
        executor,
        f"SELECT * FROM {upd_view} LIMIT 5;",
        "-- 1) Display records from view",
        results,
        banners=dmlv_banners,
        blank_before=True,
    )

    ins_view_vals = ", ".join(_literal_for_column(c, kind="view") for c in upd_cols)
    _run(
        executor,
        f"INSERT INTO {upd_view} ({upd_col_list})\nVALUES ({ins_view_vals});",
        "-- 2) Insert record in View",
        results,
        blank_before=True,
    )
    _run(executor, f"SELECT * FROM {upd_view} ORDER BY {t0_pk} DESC LIMIT 3;", "-- PROOF", results)
    _run(
        executor,
        f"UPDATE {upd_view}\nSET {str_col} = 'UpdatedName' WHERE {t0_pk} = 1;",
        "-- 3) Update values of View",
        results,
        blank_before=True,
    )
    _run(executor, f"SELECT * FROM {upd_view} WHERE {t0_pk} = 1;", "-- PROOF", results)
    _run(
        executor,
        f"DELETE FROM {upd_view} WHERE {t0_pk} = 12;",
        "-- 4) Delete row from View",
        results,
        blank_before=True,
    )
    _run(executor, f"SELECT * FROM {upd_view} WHERE {t0_pk} = 12;", "-- PROOF", results)

    # ===================================================================
    # TASK 18 — Sorting: ORDER BY ASC and DESC
    # ===================================================================
    sort_banners = section_banner("B.18 SORTING OPERATIONS")
    _run(
        executor,
        f"SELECT {t0_pk}, {str_col}\nFROM {t0_name}\nORDER BY {str_col} ASC;",
        "-- 1) order by (ASC)",
        results,
        banners=sort_banners,
        blank_before=True,
    )
    _run(
        executor,
        f"SELECT {t0_pk}, {num_col_t0}\nFROM {t0_name}\nORDER BY {num_col_t0} DESC;",
        "-- 2) order by (DESC)",
        results,
        blank_before=True,
    )

    _run(
        executor,
        f"DROP DATABASE {db_name};",
        "-- Cleanup: Drop database",
        results,
        blank_before=True,
    )
     
    executor.close()

    return PipelineOutput(
        domain_key=domain_key,
        domain_name=domain["display_name"],
        database_name=db_name,
        seed=seed,
        seed_key=effective_seed_key,
        connection_id=executor.connection_id,
        results=results,
        table_data=table_data,
        domain=domain,
    )
