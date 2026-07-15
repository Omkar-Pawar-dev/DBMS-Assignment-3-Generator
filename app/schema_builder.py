"""
DDL builder — converts domain table definitions into CREATE TABLE statements.
Produces indented multi-line DDL matching a hand-formatted mysql session.
"""

from __future__ import annotations

from app.domains import get_all_tables


def build_column_def(col: dict) -> str:
    """Build a single column definition for CREATE TABLE."""
    parts = [col["name"], col["type"]]

    if col.get("auto_increment"):
        parts.append("AUTO_INCREMENT")
    if col.get("not_null"):
        parts.append("NOT NULL")
    if col.get("unique"):
        parts.append("UNIQUE")
    if col.get("default") is not None:
        default = col["default"]
        if default.replace(".", "").isdigit():
            parts.append(f"DEFAULT {default}")
        else:
            parts.append(f"DEFAULT '{default}'")

    return " ".join(parts)


def build_create_table_sql(table: dict, include_fks: bool = True) -> str:
    """
    Build CREATE TABLE with hand-lab indentation:

        CREATE TABLE Program (
            ProgramID INT PRIMARY KEY,
            Name VARCHAR(100) NOT NULL,
            FOREIGN KEY (ProgramID)
            REFERENCES Program(ProgramID)
        );
    """
    pk_cols = [c["name"] for c in table["columns"] if c.get("primary_key")]
    body_items: list[str] = []

    for c in table["columns"]:
        if c.get("primary_key") and len(pk_cols) == 1:
            parts = [c["name"], c["type"]]
            if c.get("auto_increment"):
                parts.append("AUTO_INCREMENT")
            parts.append("PRIMARY KEY")
            body_items.append("    " + " ".join(parts))
        else:
            body_items.append("    " + build_column_def(c))

    if len(pk_cols) > 1:
        body_items.append(f"    PRIMARY KEY ({', '.join(pk_cols)})")

    if include_fks:
        for fk in table["foreign_keys"]:
            body_items.append(
                f"    FOREIGN KEY ({fk['column']})\n"
                f"    REFERENCES {fk['references_table']}({fk['references_column']})"
            )

    body = ",\n".join(body_items)
    return f"CREATE TABLE {table['name']} (\n{body}\n);"


def build_all_create_statements(domain: dict, include_dummy: bool = True) -> list[str]:
    tables = get_all_tables(domain) if include_dummy else domain["main_tables"]
    return [build_create_table_sql(t) for t in tables]


def build_task1_create_statements(domain: dict) -> list[str]:
    return [build_create_table_sql(t) for t in domain["main_tables"]]


def build_dummy_create_sql(domain: dict) -> str:
    """Create the 5th demo table without PK initially (for ALTER demos)."""
    dummy = domain["dummy_table"]
    clean_dummy = {
        "name": dummy["name"],
        "columns": [
            {k: v for k, v in c.items() if k != "primary_key"}
            for c in dummy["columns"]
        ],
        "foreign_keys": [],
    }
    return build_create_table_sql(clean_dummy, include_fks=False)
