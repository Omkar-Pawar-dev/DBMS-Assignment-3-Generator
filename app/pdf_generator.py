"""
PDF generator mimicking a hand-formatted MySQL command-line lab session.
Includes welcome banner, comment headers, page border, and student footer.
"""

from __future__ import annotations

import io

from fpdf import FPDF

from app.sql_executor import (
    QueryResult,
    format_sql_prompt,
    mysql_welcome_banner,
    student_banner,
)


CHARS_PER_LINE = 78
LINE_HEIGHT = 4.0
FONT_SIZE = 9
LEFT_MARGIN = 14
TOP_MARGIN = 14
BOTTOM_MARGIN = 18
BORDER_INSET = 8
FOOTER_FONT_SIZE = 8


class MySQLTerminalPDF(FPDF):
    """Monospaced MySQL terminal PDF with border + student footer."""

    def __init__(self, student_name: str = "", connection_id: int = 13):
        super().__init__(format="A4", unit="mm")
        self.student_name = student_name
        self.connection_id = connection_id
        self.set_auto_page_break(auto=False)
        self.set_margins(LEFT_MARGIN, TOP_MARGIN, LEFT_MARGIN)
        self.set_font("Courier", "", FONT_SIZE)

    def header(self) -> None:
        self.set_draw_color(40, 40, 40)
        self.set_line_width(0.4)
        self.rect(
            BORDER_INSET,
            BORDER_INSET,
            self.w - 2 * BORDER_INSET,
            self.h - 2 * BORDER_INSET,
        )
        self.set_line_width(0.15)
        self.rect(
            BORDER_INSET + 1.2,
            BORDER_INSET + 1.2,
            self.w - 2 * (BORDER_INSET + 1.2),
            self.h - 2 * (BORDER_INSET + 1.2),
        )

    def footer(self) -> None:
        if not self.student_name:
            return
        self.set_y(-(BORDER_INSET + 6))
        self.set_font("Courier", "I", FOOTER_FONT_SIZE)
        self.set_text_color(60, 60, 60)
        name = self.student_name.strip()
        if len(name) > 40:
            name = name[:37] + "..."
        self.set_x(LEFT_MARGIN)
        self.cell(self.w - LEFT_MARGIN - LEFT_MARGIN, 4, name, align="R")
        self.set_text_color(0, 0, 0)

    def write_welcome(self) -> None:
        for line in mysql_welcome_banner(self.connection_id):
            self._emit_line(line)

    def write_student_comment_header(
        self, student_name: str, roll_number: str, student_class: str
    ) -> None:
        for line in student_banner(student_name, roll_number, student_class):
            self._emit_line(f"mysql> {line}", bold=True)
        self._emit_line("mysql>")

    def _ensure_space(self, lines_needed: int = 1) -> None:
        needed = lines_needed * LINE_HEIGHT
        if self.get_y() + needed > self.h - BOTTOM_MARGIN:
            self.add_page()

    def _emit_line(self, text: str, *, bold: bool = False) -> None:
        self._ensure_space(1)
        self.set_font("Courier", "B" if bold else "", FONT_SIZE)
        if len(text) <= CHARS_PER_LINE:
            self.set_x(LEFT_MARGIN)
            self.cell(0, LINE_HEIGHT, text, new_x="LMARGIN", new_y="NEXT")
            return

        chunk = text
        first = True
        while chunk:
            piece = chunk[:CHARS_PER_LINE]
            chunk = chunk[CHARS_PER_LINE:]
            self._ensure_space(1)
            self.set_x(LEFT_MARGIN)
            if not first and not piece.startswith("    ->") and not piece.startswith("mysql>"):
                display = ("    -> " + piece)[:CHARS_PER_LINE]
                self.cell(0, LINE_HEIGHT, display, new_x="LMARGIN", new_y="NEXT")
            else:
                self.cell(0, LINE_HEIGHT, piece, new_x="LMARGIN", new_y="NEXT")
            first = False

    def write_block(self, lines: list[str], *, bold: bool = False) -> None:
        for line in lines:
            self._emit_line(line, bold=bold)

    def remaining_lines_on_page(self) -> int:
        available = self.h - BOTTOM_MARGIN - self.get_y()
        return max(1, int(available // LINE_HEIGHT))

    def write_table_safely(self, table_lines: list[str]) -> None:
        if not table_lines:
            return
        i = 0
        while i < len(table_lines):
            remaining = self.remaining_lines_on_page()
            if remaining < 4 and i < len(table_lines):
                self.add_page()
                remaining = self.remaining_lines_on_page()
            chunk = table_lines[i : i + remaining]
            if (
                len(chunk) < len(table_lines) - i
                and chunk
                and chunk[-1].startswith("+")
                and len(chunk) > 1
            ):
                chunk = chunk[:-1]
            for line in chunk:
                self._emit_line(line)
            i += len(chunk)


def generate_pdf(
    student_name: str,
    roll_number: str,
    student_class: str,
    domain_name: str,
    results: list[QueryResult],
    connection_id: int = 13,
) -> bytes:
    """Generate a hand-lab-style MySQL CLI PDF."""
    pdf = MySQLTerminalPDF(student_name=student_name, connection_id=connection_id)
    pdf.add_page()

    # 1. mysql client welcome
    pdf.write_welcome()

    # 2. Student metadata as mysql comments (matches hand-formatted sample)
    pdf.write_student_comment_header(student_name, roll_number, student_class)

    printed_banners: set[str] = set()

    for result in results:
        if not result.show_in_pdf:
            continue

        if result.blank_before:
            pdf._emit_line("mysql>")

        # Section / verification banners attached to this result
        for banner in result.banner_lines:
            key = banner
            # Allow repeated short comments; only de-dupe full section bars carefully
            pdf._emit_line(f"mysql> {banner}", bold=banner.startswith("-- =") or banner.startswith("-- A.") or banner.startswith("-- B."))
            printed_banners.add(key)

        # Standalone comment when there's no SQL (shouldn't happen often)
        if result.comment and not result.sql.strip():
            pdf._emit_line(f"mysql> {result.comment}", bold=True)
            continue

        # Optional task comment line immediately before the SQL
        if result.comment:
            pdf._emit_line(f"mysql> {result.comment}", bold=True)

        prompt_lines = format_sql_prompt(result.sql)
        pdf.write_block(prompt_lines)

        if result.error:
            pdf.write_block([result.status_line or f"ERROR: {result.error}"])
            pdf._emit_line("")
            continue

        if result.is_select and result.output_lines:
            pdf.write_table_safely(result.output_lines)

        if result.status_line:
            pdf.write_block([result.status_line])
        for trail in result.trailing_status:
            pdf.write_block([trail])

        pdf._emit_line("")

    buffer = io.BytesIO()
    pdf.output(buffer)
    return buffer.getvalue()
