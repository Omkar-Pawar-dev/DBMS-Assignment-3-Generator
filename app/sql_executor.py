"""
MySQL execution engine with terminal-style output capture.
Matches real mysql CLI formatting (Query OK, Records/Warnings, \\G vertical).
"""

from __future__ import annotations

import os
import random
import re
import time
from dataclasses import dataclass, field
from typing import Any

import mysql.connector
from mysql.connector import Error


@dataclass
class QueryResult:
    """Captured result of a single SQL execution."""

    sql: str
    comment: str = ""
    # Extra standalone comment lines printed before this statement (section banners, notes)
    banner_lines: list[str] = field(default_factory=list)
    output_lines: list[str] = field(default_factory=list)
    row_count: int = 0
    matched_rows: int = 0
    elapsed_sec: float = 0.0
    is_select: bool = False
    is_ddl: bool = False
    error: str | None = None
    status_line: str = ""
    trailing_status: list[str] = field(default_factory=list)
    show_in_pdf: bool = True
    vertical: bool = False  # SHOW INDEX \\G style
    blank_before: bool = False  # emit empty mysql> line before


class MySQLExecutor:
    """Execute SQL against MySQL and format output like the mysql CLI."""

    def __init__(self, database: str | None = None):
        required_vars = ("MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD")
        missing = [k for k in required_vars if not os.getenv(k, "").strip()]
        if missing:
            raise RuntimeError(
                f"Missing required MySQL environment variable(s): {', '.join(missing)}"
            )
        self.host = os.environ["MYSQL_HOST"].strip()
        self.port = int(os.environ["MYSQL_PORT"].strip())
        self.user = os.environ["MYSQL_USER"].strip()
        self.password = os.environ["MYSQL_PASSWORD"]
        self.database = database
        self.connection: mysql.connector.MySQLConnection | None = None
        self.cursor: mysql.connector.cursor.MySQLCursor | None = None
        self.connection_id = random.randint(8, 48)

    def connect(self, database: str | None = None) -> None:
        if database:
            self.database = database
        connect_kwargs: dict[str, Any] = {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
            "database": self.database,
            "autocommit": True,
        }
        ssl_ca = os.getenv("MYSQL_SSL_CA", "").strip()
        if ssl_ca:
            connect_kwargs["ssl_ca"] = ssl_ca
            verify = os.getenv("MYSQL_SSL_VERIFY_CERT", "true").lower() in ("1", "true", "yes")
            connect_kwargs["ssl_verify_cert"] = verify
        self.connection = mysql.connector.connect(**connect_kwargs)
        self.cursor = self.connection.cursor(dictionary=False)

    def close(self) -> None:
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def execute_raw(self, sql: str, *, vertical: bool = False) -> QueryResult:
        assert self.cursor is not None
        start = time.perf_counter()
        result = QueryResult(sql=sql, vertical=vertical)

        # Allow display form like "SHOW INDEX FROM t \\G" — strip \\G for execution
        sql_exec = sql.strip()
        if sql_exec.upper().endswith("\\G"):
            sql_exec = sql_exec[:-2].strip()
            vertical = True
            result.vertical = True

        sql_stripped = sql_exec.rstrip(";")
        upper = sql_stripped.upper()

        try:
            self.cursor.execute(sql_stripped)
            elapsed = time.perf_counter() - start
            result.elapsed_sec = max(elapsed, 0.0)

            if upper.startswith(("SELECT", "SHOW", "DESCRIBE", "DESC ", "EXPLAIN")):
                result.is_select = True
                rows = self.cursor.fetchall()
                columns = [desc[0] for desc in self.cursor.description] if self.cursor.description else []
                result.row_count = len(rows)
                if rows:
                    if vertical:
                        result.output_lines = format_vertical_result(columns, rows)
                    else:
                        result.output_lines = format_result_table(columns, rows)
                else:
                    result.output_lines = []
            else:
                result.is_ddl = True
                result.row_count = self.cursor.rowcount if self.cursor.rowcount >= 0 else 0
                result.matched_rows = result.row_count

        except Error as exc:
            result.error = str(exc)
            result.elapsed_sec = time.perf_counter() - start

        result.status_line = self.get_status_line(result)
        result.trailing_status = self.get_trailing_status(result)
        return result

    def execute_with_comment(
        self,
        sql: str,
        comment: str = "",
        *,
        show_in_pdf: bool = True,
        banner_lines: list[str] | None = None,
        vertical: bool = False,
        blank_before: bool = False,
    ) -> QueryResult:
        result = self.execute_raw(sql, vertical=vertical)
        result.comment = comment
        result.show_in_pdf = show_in_pdf
        result.banner_lines = banner_lines or []
        result.blank_before = blank_before
        return result

    def recreate_database(self, db_name: str) -> list[QueryResult]:
        results = []
        self.connect(database=None)

        drop = self.execute_with_comment(
            f"DROP DATABASE IF EXISTS `{db_name}`;",
            "",
            show_in_pdf=False,
        )
        results.append(drop)

        create = self.execute_with_comment(
            f"CREATE DATABASE {db_name};",
            "",
            show_in_pdf=True,
            blank_before=True,
        )
        results.append(create)

        use = self.execute_with_comment(
            f"USE {db_name};",
            "",
            show_in_pdf=True,
        )
        results.append(use)

        self.connect(database=db_name)
        return results

    def get_status_line(self, result: QueryResult) -> str:
        if result.error:
            return f"ERROR: {result.error}"

        sec = f"{result.elapsed_sec:.2f}"
        upper = result.sql.strip().upper().replace("\\G", "").strip()

        if upper.startswith("USE "):
            return "Database changed"

        if result.is_select:
            if result.row_count == 0:
                return f"Empty set ({sec} sec)"
            if result.row_count == 1:
                return f"1 row in set ({sec} sec)"
            return f"{result.row_count} rows in set ({sec} sec)"

        affected = max(0, result.row_count)

        if upper.startswith("CREATE DATABASE"):
            return f"Query OK, 1 row affected ({sec} sec)"
        if upper.startswith(("CREATE", "ALTER", "DROP", "TRUNCATE")):
            # ALTER that rewrites rows sometimes reports affected > 0 — mirror mysql
            if upper.startswith("ALTER") and affected > 0:
                return f"Query OK, {affected} rows affected ({sec} sec)"
            return f"Query OK, 0 rows affected ({sec} sec)"
        if upper.startswith("INSERT"):
            if affected == 1:
                return f"Query OK, 1 row affected ({sec} sec)"
            return f"Query OK, {affected} rows affected ({sec} sec)"
        if upper.startswith("UPDATE"):
            if affected == 1:
                return f"Query OK, 1 row affected ({sec} sec)"
            return f"Query OK, {affected} rows affected ({sec} sec)"
        if upper.startswith("DELETE"):
            if affected == 1:
                return f"Query OK, 1 row affected ({sec} sec)"
            return f"Query OK, {affected} rows affected ({sec} sec)"

        return f"Query OK, 0 rows affected ({sec} sec)"

    def get_trailing_status(self, result: QueryResult) -> list[str]:
        """Extra CLI lines like Records: / Rows matched: after INSERT/ALTER/UPDATE."""
        if result.error or result.is_select:
            return []

        upper = result.sql.strip().upper().replace("\\G", "").strip()
        affected = max(0, result.row_count)

        if upper.startswith("INSERT"):
            return [f"Records: {affected}  Duplicates: 0  Warnings: 0"]
        if upper.startswith("ALTER"):
            return [f"Records: {affected}  Duplicates: 0  Warnings: 0"]
        if upper.startswith("UPDATE"):
            matched = max(affected, 1) if affected >= 0 else 0
            # If 0 rows changed, matched may still be 0
            matched = affected if affected > 0 else 0
            return [f"Rows matched: {matched}  Changed: {affected}  Warnings: 0"]
        if upper.startswith("CREATE INDEX") or upper.startswith("CREATE UNIQUE INDEX"):
            return ["Records: 0  Duplicates: 0  Warnings: 0"]
        if "DROP INDEX" in upper:
            return ["Records: 0  Duplicates: 0  Warnings: 0"]
        return []


def _display_width(value: Any, col_width: int) -> str:
    text = "NULL" if value is None else str(value)
    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    if len(text) > col_width:
        return text[: max(0, col_width - 3)] + "..."
    return text.ljust(col_width)


def format_result_table(
    columns: list[str],
    rows: list[tuple],
    max_page_width: int = 78,
) -> list[str]:
    if not columns:
        return []

    col_widths = []
    for i, col in enumerate(columns):
        max_data = max(
            (len("NULL" if r[i] is None else str(r[i]).replace("\n", " ")) for r in rows),
            default=0,
        )
        col_widths.append(min(max(len(col), max_data, 3), 40))

    groups = _split_columns_into_groups(columns, col_widths, max_page_width)

    all_lines: list[str] = []
    for group_idx, col_indices in enumerate(groups):
        if group_idx > 0:
            all_lines.append("")

        group_cols = [columns[i] for i in col_indices]
        group_widths = [col_widths[i] for i in col_indices]

        border = "+" + "+".join("-" * (w + 2) for w in group_widths) + "+"
        header = "|" + "|".join(f" {_display_width(c, w)} " for c, w in zip(group_cols, group_widths)) + "|"

        all_lines.append(border)
        all_lines.append(header)
        all_lines.append(border)

        for row in rows:
            cells = "|" + "|".join(
                f" {_display_width(row[i], w)} " for i, w in zip(col_indices, group_widths)
            ) + "|"
            all_lines.append(cells)

        all_lines.append(border)

    return all_lines


def format_vertical_result(columns: list[str], rows: list[tuple]) -> list[str]:
    """Format rows as mysql \\G vertical output."""
    lines: list[str] = []
    # Pad field names to align values
    label_width = max(len(c) for c in columns)

    for idx, row in enumerate(rows, start=1):
        lines.append(f"*************************** {idx}. row ***************************")
        for col, val in zip(columns, row):
            text = "NULL" if val is None else str(val)
            lines.append(f"{col.rjust(label_width)}: {text}")
    return lines


def _split_columns_into_groups(
    columns: list[str],
    col_widths: list[int],
    max_width: int,
) -> list[list[int]]:
    groups: list[list[int]] = []
    current_group: list[int] = []
    current_width = 1

    for i, w in enumerate(col_widths):
        segment = w + 3
        if current_group and current_width + segment > max_width:
            groups.append(current_group)
            current_group = [i]
            current_width = 1 + segment
        else:
            current_group.append(i)
            current_width += segment

    if current_group:
        groups.append(current_group)

    return groups


def format_sql_prompt(sql: str) -> list[str]:
    """Format SQL with mysql> and continuation -> prompts."""
    sql = sql.strip()
    if not sql.endswith(";") and not sql.upper().endswith("\\G"):
        sql += ";"

    lines = [ln.rstrip() for ln in sql.splitlines()]
    if not lines:
        return ["mysql> "]

    prompt_lines = [f"mysql> {lines[0]}"]
    for line in lines[1:]:
        prompt_lines.append(f"    -> {line}")
    return prompt_lines


def make_database_name(domain_key: str, display_name: str = "") -> str:
    """
    Natural session database name, e.g. HotelSystem / UniversitySystem.
    Avoids dbms_/roll-number giveaways.
    """
    source = display_name or domain_key.replace("_", " ")
    source = re.sub(
        r"\s*(Management|Service|Services|Agency|Center|House|Platform|"
        r"Administration|Clinic|Company|System)$",
        "",
        source,
        flags=re.IGNORECASE,
    )
    parts = re.findall(r"[A-Za-z0-9]+", source)
    base = "".join(p[:1].upper() + p[1:].lower() for p in parts) if parts else "Lab"
    if not base.lower().endswith("system"):
        base += "System"
    return base[:64]


def mysql_welcome_banner(connection_id: int = 13) -> list[str]:
    """Realistic mysql client startup banner."""
    return [
        "Enter password: ********",
        "Welcome to the MySQL monitor.  Commands end with ; or \\g.",
        f"Your MySQL connection id is {connection_id}",
        "Server version: 8.0.44 MySQL Community Server - GPL",
        "",
        "Copyright (c) 2000, 2025, Oracle and/or its affiliates.",
        "",
        "Oracle is a registered trademark of Oracle Corporation and/or its",
        "affiliates. Other names may be trademarks of their respective",
        "owners.",
        "",
        "Type 'help;' or '\\h' for help. Type '\\c' to clear the current input statement.",
        "",
    ]


def section_banner(title: str) -> list[str]:
    """ASCII section divider matching hand-formatted labs."""
    bar = "=========================================="
    return [
        f"-- {bar}",
        f"-- {title}",
        f"-- {bar}",
    ]


def student_banner(name: str, roll: str, student_class: str) -> list[str]:
    """Student metadata block printed as mysql comments."""
    bar = "============================================="
    return [
        f"-- {bar}",
        f"-- Student: {name} [Roll: {roll}]",
        f"-- Class:   {student_class}",
        "-- Subject: Database Management System (DBMS)",
        "-- Assignment: 3. SQL Database Queries",
        f"-- {bar}",
    ]
