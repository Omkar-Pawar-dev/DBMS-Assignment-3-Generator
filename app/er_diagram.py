"""
Graphviz ER diagram generator — produces SVG for the 4 main domain tables.
"""

from __future__ import annotations

import html
import os
import tempfile
from pathlib import Path

from graphviz import Digraph

from app.domains import get_main_tables


def _build_node_label(table: dict) -> str:
    """
    Build an HTML table label showing columns, data types, PK, and FK notations.
    HTML labels avoid Graphviz record-label parsing issues with special characters.
    """
    rows = [
        f'<TR><TD COLSPAN="3" BGCOLOR="#4A90D9"><FONT COLOR="white"><B>'
        f'{html.escape(table["name"])}</B></FONT></TD></TR>',
        '<TR><TD><B>Column</B></TD><TD><B>Type</B></TD><TD><B>Key</B></TD></TR>',
    ]

    for col in table["columns"]:
        markers = []
        if col.get("primary_key"):
            markers.append("PK")
        for fk in table["foreign_keys"]:
            if fk["column"] == col["name"]:
                markers.append(f"FK &rarr; {fk['references_table']}.{fk['references_column']}")

        key_text = ", ".join(markers) if markers else ""
        rows.append(
            f"<TR>"
            f"<TD>{html.escape(col['name'])}</TD>"
            f"<TD>{html.escape(col['type'])}</TD>"
            f"<TD>{key_text}</TD>"
            f"</TR>"
        )

    return (
        "<"
        '<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">'
        + "".join(rows)
        + "</TABLE>>"
    )


def generate_er_diagram_svg(domain: dict, output_path: str | None = None) -> str:
    """
    Generate an SVG ER diagram for the 4 main tables of a domain.
    Returns the SVG content as a string.
    """
    tables = get_main_tables(domain)

    dot = Digraph(
        name=domain.get("display_name", "ER_Diagram"),
        format="svg",
        graph_attr={
            "rankdir": "TB",
            "bgcolor": "white",
            "pad": "0.5",
            "nodesep": "0.8",
            "ranksep": "1.0",
        },
        node_attr={
            "shape": "plain",
            "fontname": "Courier",
            "fontsize": "10",
        },
        edge_attr={
            "fontname": "Courier",
            "fontsize": "9",
            "color": "#333333",
        },
    )

    for table in tables:
        dot.node(table["name"], label=_build_node_label(table))

    for table in tables:
        for fk in table["foreign_keys"]:
            dot.edge(
                table["name"],
                fk["references_table"],
                label=f"{fk['column']} -> {fk['references_column']}",
                arrowhead="crow",
            )

    if output_path:
        dot.render(output_path, cleanup=True)
        svg_file = Path(f"{output_path}.svg")
        return svg_file.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmpdir:
        out_base = os.path.join(tmpdir, "er_diagram")
        dot.render(out_base, cleanup=False)
        svg_path = Path(f"{out_base}.svg")
        return svg_path.read_text(encoding="utf-8")
