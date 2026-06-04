#!/usr/bin/env python3
"""
Convert 核心报告.md to a Word document with:
- Centered images (SVG → PNG conversion via svglib)
- Word-format tables
- Proper heading styles
- LaTeX math rendered as formatted text
"""

import os
import re
import tempfile
import shutil
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
REPORT_MD = r"d:\ADProjects\cst_codex_project\reports\核心报告.md"
OUTPUT_DOCX = r"d:\ADProjects\cst_codex_project\reports\核心报告.docx"
PROJECT_ROOT = Path(r"d:\ADProjects\cst_codex_project")
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

# Temp directory for converted PNGs
TMP_PNG_DIR = Path(tempfile.mkdtemp(prefix="cst_report_pngs_"))

# Max image width in inches (Word page width ~6.5" with 1" margins)
MAX_IMAGE_WIDTH = Inches(5.8)
SIDE_BY_SIDE_WIDTH = Inches(2.85)


# ---------------------------------------------------------------------------
# SVG → PNG conversion
# ---------------------------------------------------------------------------
def svg_to_png(svg_abs_path: str) -> str | None:
    """Convert an SVG file to PNG. Takes an absolute path. Returns the PNG path or None on failure."""
    svg_abs = Path(svg_abs_path)
    if not svg_abs.exists():
        print(f"  WARNING: SVG not found: {svg_abs}")
        return None

    # Build PNG path in temp dir, using parent dir to avoid collisions
    png_name = f"{svg_abs.parent.name}_{svg_abs.stem}.png"
    png_abs = TMP_PNG_DIR / png_name

    # Avoid re-converting
    if png_abs.exists():
        return str(png_abs)

    try:
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM

        drawing = svg2rlg(str(svg_abs))
        if drawing is None:
            print(f"  WARNING: svglib returned None for {svg_abs}")
            return None
        renderPM.drawToFile(drawing, str(png_abs), fmt="PNG")
        print(f"  SVG→PNG: {png_name}")
        return str(png_abs)
    except Exception as e:
        print(f"  WARNING: SVG→PNG failed for {svg_abs}: {e}")
        return None


def resolve_image(img_path: str) -> str | None:
    """Resolve an image path. Converts SVGs to PNG. Returns the usable path."""
    # Image paths in the markdown are relative to reports/ directory
    candidates = [
        REPORTS_DIR / img_path,
        PROJECT_ROOT / img_path,
    ]
    abs_path = None
    for c in candidates:
        if c.exists():
            abs_path = c
            break
    if abs_path is None:
        print(f"  WARNING: Image not found: {img_path}")
        return None

    if abs_path.suffix.lower() == ".svg":
        return svg_to_png(str(abs_path))
    else:
        return str(abs_path)


# ---------------------------------------------------------------------------
# Inline formatting
# ---------------------------------------------------------------------------
def add_formatted_paragraph(doc, text: str, style="Normal", alignment=None):
    """Add a paragraph with inline formatting (**bold**, *italic*, `code`, $math$)."""
    p = doc.add_paragraph(style=style)
    if alignment is not None:
        p.alignment = alignment

    # Tokenize: **bold**, *italic*, `code`, $math$, and plain text
    # Order matters: process longer patterns first
    pattern = re.compile(
        r'(\*\*(.+?)\*\*)|'        # **bold**
        r'(\*(.+?)\*)|'             # *italic*
        r'(?<!\\)\$(.+?)(?<!\\)\$|' # $inline math$
        r'(`[^`]+`)'                # `code`
    )

    last_end = 0
    for m in pattern.finditer(text):
        # Plain text before this match
        if m.start() > last_end:
            plain = text[last_end:m.start()]
            p.add_run(plain)

        if m.group(1):  # **bold**
            p.add_run(m.group(2)).bold = True
        elif m.group(3):  # *italic*
            p.add_run(m.group(4)).italic = True
        elif m.group(5):  # $math$
            run = p.add_run(m.group(5))
            run.italic = True
            run.font.name = "Cambria Math"
        elif m.group(6):  # `code`
            code_text = m.group(6).strip("`")
            run = p.add_run(code_text)
            run.font.name = "Consolas"
            run.font.size = Pt(9)

        last_end = m.end()

    # Remaining plain text
    if last_end < len(text):
        p.add_run(text[last_end:])

    return p


def add_math_block(doc, math_text: str):
    """Add a LaTeX math block as a centered, italic paragraph."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(math_text)
    run.italic = True
    run.font.name = "Cambria Math"
    run.font.size = Pt(10.5)
    return p


# ---------------------------------------------------------------------------
# Table handling
# ---------------------------------------------------------------------------
def add_markdown_table(doc, rows: list[str]):
    """Convert collected markdown table rows to a Word table."""
    # Parse each row
    parsed_rows = []
    for row in rows:
        # Remove leading/trailing | and split
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        parsed_rows.append(cells)

    if len(parsed_rows) < 2:
        return

    # Detect separator row (e.g. |---|:---:|---:|)
    sep_idx = None
    for i, row in enumerate(parsed_rows):
        if all(re.match(r'^[-: ]+$', c) for c in row):
            sep_idx = i
            break

    if sep_idx is not None:
        header = parsed_rows[sep_idx - 1] if sep_idx > 0 else None
        # Parse alignment from separator
        alignments = []
        for c in parsed_rows[sep_idx]:
            c = c.strip()
            if c.startswith(":") and c.endswith(":"):
                alignments.append("center")
            elif c.endswith(":"):
                alignments.append("right")
            else:
                alignments.append("left")
        data_rows = parsed_rows[sep_idx + 1:]
    else:
        header = None
        alignments = ["left"] * len(parsed_rows[0])
        data_rows = parsed_rows

    num_cols = len(data_rows[0]) if data_rows else (len(header) if header else 1)
    num_rows = len(data_rows) + (1 if header else 0)

    table = doc.add_table(rows=num_rows, cols=num_cols, style="Table Grid")
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    # Header
    start_row = 0
    if header:
        for j, cell_text in enumerate(header):
            cell = table.rows[0].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(cell_text)
            run.bold = True
            run.font.size = Pt(9)
            p.alignment = _str_to_alignment(alignments[j] if j < len(alignments) else "left")
            # Header shading
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="D9E2F3"/>')
            cell._tc.get_or_add_tcPr().append(shading)
        start_row = 1

    # Data rows
    for i, row_data in enumerate(data_rows):
        for j, cell_text in enumerate(row_data):
            cell = table.rows[start_row + i].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(cell_text)
            run.font.size = Pt(9)
            p.alignment = _str_to_alignment(alignments[j] if j < len(alignments) else "left")

    # Add spacing after table
    doc.add_paragraph()


def _str_to_alignment(s: str):
    if s == "center":
        return WD_ALIGN_PARAGRAPH.CENTER
    elif s == "right":
        return WD_ALIGN_PARAGRAPH.RIGHT
    return WD_ALIGN_PARAGRAPH.LEFT


def add_image(doc, img_path: str, width=MAX_IMAGE_WIDTH):
    """Add a centered image to the document."""
    usable = resolve_image(img_path)
    if usable is None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(f"[图片缺失: {img_path}]").italic = True
        return

    try:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(usable, width=width)
    except Exception as e:
        print(f"  WARNING: Could not insert image {usable}: {e}")
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(f"[图片错误: {img_path}]").italic = True


def add_html_image_table(doc, html_block: str):
    """Parse an HTML <table> containing <img> tags and create a Word table of images."""
    # Extract all img src paths
    img_paths = re.findall(r'<img\s+src="([^"]+)"', html_block)
    if not img_paths:
        return

    # Detect table structure: number of <td> per <tr>
    rows_html = re.findall(r'<tr>(.*?)</tr>', html_block, re.DOTALL)
    max_cols = 1
    parsed_rows = []
    for row_html in rows_html:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row_html, re.DOTALL)
        if len(cells) > max_cols:
            max_cols = len(cells)
        row_imgs = []
        for cell in cells:
            imgs = re.findall(r'<img\s+src="([^"]+)"', cell)
            row_imgs.extend(imgs)
        if row_imgs:
            parsed_rows.append(row_imgs)

    if not parsed_rows:
        return

    num_cols = max(len(r) for r in parsed_rows)
    num_rows = len(parsed_rows)

    # Create Word table for images
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    # Remove borders from the image table
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    # Remove existing borders if any
    existing = tblPr.findall(qn('w:tblBorders'))
    for e in existing:
        tblPr.remove(e)
    tblPr.append(borders)

    img_width = Inches(5.8 / num_cols - 0.1)

    for i, row_imgs in enumerate(parsed_rows):
        for j, img_path in enumerate(row_imgs):
            usable = resolve_image(img_path)
            cell = table.rows[i].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if usable:
                try:
                    run = p.add_run()
                    run.add_picture(usable, width=img_width)
                except Exception as e:
                    p.add_run(f"[图片错误]").italic = True
            else:
                p.add_run(f"[图片缺失: {img_path}]").italic = True

    doc.add_paragraph()


# ---------------------------------------------------------------------------
# Main conversion
# ---------------------------------------------------------------------------
def convert_report():
    print("=" * 60)
    print("Converting 核心报告.md → 核心报告.docx")
    print(f"Temp PNG dir: {TMP_PNG_DIR}")
    print("=" * 60)

    # Read markdown
    with open(REPORT_MD, "r", encoding="utf-8") as f:
        lines = f.readlines()

    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_width = Cm(21.0)   # A4
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)

    # Style adjustments
    style = doc.styles["Normal"]
    style.font.name = "等线"
    style.font.size = Pt(10.5)
    style.paragraph_format.line_spacing = 1.5
    # Set East Asian font
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}/>')
        rpr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), '等线')

    for level in range(1, 5):
        h_style = doc.styles[f"Heading {level}"]
        h_style.font.name = "黑体"
        rpr = h_style.element.get_or_add_rPr()
        rFonts = rpr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}/>')
            rpr.append(rFonts)
        rFonts.set(qn('w:eastAsia'), '黑体')

    # State machine
    state = "NORMAL"          # NORMAL | TABLE | HTML_TABLE | MATH_BLOCK
    table_rows = []
    html_table_lines = []
    math_block_lines = []
    pending_blank = False     # Track blank lines for paragraph separation

    def flush_paragraph_buffer():
        """Called when we need to finalize any pending content before a state change."""
        pass

    def flush_table():
        nonlocal table_rows
        if table_rows:
            add_markdown_table(doc, table_rows)
            table_rows = []

    def flush_html_table():
        nonlocal html_table_lines
        if html_table_lines:
            html_block = "".join(html_table_lines)
            add_html_image_table(doc, html_block)
            html_table_lines = []

    def flush_math():
        nonlocal math_block_lines
        if math_block_lines:
            math_text = " ".join(math_block_lines)
            add_math_block(doc, math_text)
            math_block_lines = []

    def is_markdown_table_row(line: str) -> bool:
        """Check if a line is a markdown table row (starts and ends with |)."""
        return line.startswith("|") and line.endswith("|")

    def is_separator_row(line: str) -> bool:
        """Check if a line is a markdown table separator row (e.g. |---|:---:|---:|)."""
        stripped = line.strip().strip("|")
        return all(re.match(r'^[-: ]+$', c.strip()) for c in stripped.split("|"))

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # --- MATH_BLOCK state: collecting $$...$$ lines ---
        if state == "MATH_BLOCK":
            if stripped.startswith("$$"):
                # End of math block
                flush_math()
                state = "NORMAL"
                i += 1
                continue
            else:
                math_block_lines.append(stripped)
                i += 1
                continue

        # --- HTML_TABLE state: collecting <table>...</table> ---
        if state == "HTML_TABLE":
            html_table_lines.append(line)
            if "</table>" in stripped:
                flush_html_table()
                state = "NORMAL"
            i += 1
            continue

        # --- TABLE state: collecting markdown table rows ---
        if state == "TABLE":
            if is_markdown_table_row(stripped):
                table_rows.append(stripped)
                i += 1
                continue
            else:
                # End of table
                flush_table()
                state = "NORMAL"
                # Fall through to process this line as NORMAL
                continue

        # --- Detect state transitions ---

        # HTML table start
        if stripped.startswith("<table"):
            flush_table()
            flush_math()
            state = "HTML_TABLE"
            html_table_lines = [line]
            if "</table>" in stripped:
                flush_html_table()
                state = "NORMAL"
            i += 1
            continue

        # Math block start
        if stripped.startswith("$$"):
            flush_table()
            flush_html_table()
            state = "MATH_BLOCK"
            math_block_lines = []
            # Check if it's a single-line $$...$$ block
            if stripped.endswith("$$") and len(stripped) > 4:
                math_text = stripped[2:-2].strip()
                add_math_block(doc, math_text)
                state = "NORMAL"
            i += 1
            continue

        # Markdown table row
        if is_markdown_table_row(stripped):
            flush_html_table()
            flush_math()
            state = "TABLE"
            table_rows = [stripped]
            i += 1
            continue

        # --- NORMAL state processing ---

        # Blank line
        if not stripped:
            pending_blank = True
            i += 1
            continue

        # Headers
        if stripped.startswith("# "):
            flush_table()
            flush_html_table()
            flush_math()
            title_text = stripped[2:].strip()
            doc.add_heading(title_text, level=1)
            i += 1
            continue

        if stripped.startswith("## "):
            flush_table()
            flush_html_table()
            flush_math()
            title_text = stripped[3:].strip()
            doc.add_heading(title_text, level=2)
            i += 1
            continue

        if stripped.startswith("### "):
            flush_table()
            flush_html_table()
            flush_math()
            title_text = stripped[4:].strip()
            doc.add_heading(title_text, level=3)
            i += 1
            continue

        if stripped.startswith("#### "):
            flush_table()
            flush_html_table()
            flush_math()
            title_text = stripped[5:].strip()
            doc.add_heading(title_text, level=4)
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "---", "***", "___"):
            flush_table()
            flush_html_table()
            flush_math()
            doc.add_paragraph()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            # Add a thin horizontal line via border
            pPr = p._p.get_or_add_pPr()
            pBdr = parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                '  <w:bottom w:val="single" w:sz="6" w:space="1" w:color="999999"/>'
                '</w:pBdr>'
            )
            pPr.append(pBdr)
            i += 1
            continue

        # Images (markdown syntax)
        img_match = re.match(r'!\[.*\]\(([^)]+)\)', stripped)
        if img_match:
            flush_table()
            flush_html_table()
            flush_math()
            img_path = img_match.group(1)
            add_image(doc, img_path)
            i += 1
            continue

        # Regular paragraph
        flush_table()
        flush_html_table()
        flush_math()

        # Collect multi-line paragraphs (lines separated by single newlines in md)
        para_lines = [stripped]
        j = i + 1
        while j < len(lines):
            next_stripped = lines[j].strip()
            # Stop at blank lines, headers, images, tables, math, horizontal rules
            if (not next_stripped or
                next_stripped.startswith("#") or
                next_stripped.startswith("!") or
                next_stripped.startswith("|") or
                next_stripped.startswith("<table") or
                next_stripped.startswith("$$") or
                next_stripped in ("---", "---", "***", "___")):
                break
            # Stop at single-line HTML tags (but not inline)
            if next_stripped.startswith("<") and not next_stripped.startswith("<table"):
                break
            para_lines.append(next_stripped)
            j += 1

        full_para = " ".join(para_lines)

        # Check for inline math $...$ and format
        add_formatted_paragraph(doc, full_para)

        i = j
        continue

    # Final flush
    flush_table()
    flush_html_table()
    flush_math()

    # Save
    doc.save(OUTPUT_DOCX)
    print(f"\nSaved: {OUTPUT_DOCX}")

    # Clean up temp PNGs
    try:
        shutil.rmtree(TMP_PNG_DIR)
        print("Cleaned up temp PNG directory.")
    except Exception:
        print(f"Note: temp PNG dir retained at {TMP_PNG_DIR}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    convert_report()
