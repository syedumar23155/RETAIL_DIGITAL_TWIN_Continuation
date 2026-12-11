from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
CHAPTERS = ROOT / "chapters"
OUTPUT = ROOT / "Project_Work_I_Seminar_Report.docx"
CHAPTER_FILES = [
    CHAPTERS / "01_introduction.md",
    CHAPTERS / "02_literature_survey.md",
    CHAPTERS / "03_system_architecture.md",
    CHAPTERS / "04_tools.md",
    CHAPTERS / "05_dataset_description.md",
    CHAPTERS / "06_methodology.md",
]
CONCLUSION = ROOT / "conclusion.md"
REFERENCES = ROOT / "references.md"
FONT = "Times New Roman"


def set_run_font(run, size=12, bold=None, italic=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_paragraph_format(paragraph, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, before=0, after=0):
    paragraph.alignment = align
    fmt = paragraph.paragraph_format
    fmt.line_spacing = 1.5
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)


def add_text(paragraph, text, size=12, bold=None, italic=None):
    run = paragraph.add_run(text)
    set_run_font(run, size, bold, italic)
    return run


def add_formatted_text(paragraph, text, size=12, default_bold=None):
    """Render inline **bold** segments and clean backticks into Word runs."""
    cleaned = text.replace("`", "")
    parts = re.split(r"(\*\*.*?\*\*)", cleaned)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            add_text(paragraph, part[2:-2], size, bold=True)
        else:
            add_text(paragraph, part, size, bold=default_bold)


def add_field(paragraph, instruction, size=10):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    code = OxmlElement("w:instrText")
    code.set(qn("xml:space"), "preserve")
    code.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    result = OxmlElement("w:t")
    result.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, code, separate, result, end])
    set_run_font(run, size)


def add_bookmark(paragraph, bookmark_id, name):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bookmark_id))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bookmark_id))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def add_page_number(section):
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_format(paragraph, WD_ALIGN_PARAGRAPH.CENTER, 10)
    add_field(paragraph, "PAGE")


def add_page_format(section, fmt, start=1):
    sect_pr = section._sectPr
    page_numbering = sect_pr.find(qn("w:pgNumType"))
    if page_numbering is None:
        page_numbering = OxmlElement("w:pgNumType")
        sect_pr.append(page_numbering)
    page_numbering.set(qn("w:fmt"), fmt)
    page_numbering.set(qn("w:start"), str(start))


def add_centered_lines(doc, lines, sizes, bolds=None):
    bolds = bolds or [False] * len(lines)
    paragraphs = []
    for text, size, bold in zip(lines, sizes, bolds):
        paragraph = doc.add_paragraph()
        set_paragraph_format(paragraph, WD_ALIGN_PARAGRAPH.CENTER, size, after=4)
        add_text(paragraph, text, size, bold)
        paragraphs.append(paragraph)
    return paragraphs


def split_markdown_table(lines):
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)
    return rows


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def add_table(doc, rows, caption, caption_id):
    caption_paragraph = doc.add_paragraph()
    set_paragraph_format(caption_paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY, 9, after=3)
    caption_paragraph.paragraph_format.keep_with_next = True
    add_formatted_text(caption_paragraph, caption, 9)
    add_bookmark(caption_paragraph, caption_id, f"ref_{caption_id}")
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    set_row_cant_split(table.rows[0])
    set_row_header(table.rows[0])
    for index, value in enumerate(rows[0]):
        cell = table.rows[0].cells[index]
        cell.text = ""
        p = cell.paragraphs[0]
        set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 11)
        p.paragraph_format.keep_with_next = True
        add_formatted_text(p, value, 11, default_bold=True)
    for row in rows[1:]:
        table_row = table.add_row()
        set_row_cant_split(table_row)
        cells = table_row.cells
        for index, value in enumerate(row):
            cells[index].text = ""
            cells[index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[index].paragraphs[0]
            clean_val = value.replace("`", "").replace("**", "")
            alignment = WD_ALIGN_PARAGRAPH.CENTER if re.fullmatch(r"[\d,.$%+\-\s]+", clean_val) else WD_ALIGN_PARAGRAPH.LEFT
            set_paragraph_format(p, alignment, 11)
            add_formatted_text(p, value, 11)
    doc.add_paragraph()


def add_markdown_content(doc, path, state):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith(">"):
            p = doc.add_paragraph()
            set_paragraph_format(p)
            add_text(p, line.lstrip("> ").strip(), 12, italic=True)
            i += 1
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            title = line[level:].strip()
            p = doc.add_paragraph(style=f"Heading {min(level, 3)}")
            if level == 1:
                p.paragraph_format.keep_with_next = True
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 16, before=8, after=8)
                add_text(p, title, 16, True)
            elif level == 2:
                p.paragraph_format.keep_with_next = True
                set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 14, before=8, after=4)
                add_text(p, title, 14, True)
            else:
                p.paragraph_format.keep_with_next = True
                set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 12, before=6, after=3)
                add_text(p, title, 12, True)
            if level <= 3:
                state["headings"].append((title, level, state["bookmark_id"]))
                add_bookmark(p, state["bookmark_id"], f"ref_{state['bookmark_id']}")
                state["bookmark_id"] += 1
            i += 1
            continue
        if line.startswith("**Table ") and line.endswith("**"):
            caption = line.strip("*")
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            rows = split_markdown_table(table_lines)
            if rows:
                add_table(doc, rows, caption, state["bookmark_id"])
                state["tables"].append((caption, state["bookmark_id"]))
                state["bookmark_id"] += 1
            continue
        if line.startswith("**[INSERT SCREENSHOT:") and line.endswith("]**"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_paragraph_format(p, WD_ALIGN_PARAGRAPH.CENTER, 12)
            add_text(p, line.strip("*"), 12, italic=True)
            i += 1
            continue
        if line.startswith("!["):
            match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line)
            if match:
                image_path = (path.parent / match.group(2)).resolve()
                if not image_path.exists():
                    raise FileNotFoundError(f"Figure file referenced by {path.name} was not found: {image_path}")
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(image_path), width=Inches(6.1))
            i += 1
            continue
        if line.startswith("**Fig. ") and line.endswith("**"):
            caption = line.strip("*")
            p = doc.add_paragraph()
            set_paragraph_format(p, WD_ALIGN_PARAGRAPH.JUSTIFY, 9)
            add_text(p, caption, 9)
            add_bookmark(p, state["bookmark_id"], f"ref_{state['bookmark_id']}")
            state["figures"].append((caption, state["bookmark_id"]))
            state["bookmark_id"] += 1
            i += 1
            continue
        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            set_paragraph_format(p)
            add_formatted_text(p, line[2:], 12)
            i += 1
            continue
        if re.match(r"^\d+\.\s", line):
            p = doc.add_paragraph()
            set_paragraph_format(p)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            add_formatted_text(p, line, 12)
            i += 1
            continue
        p = doc.add_paragraph()
        set_paragraph_format(p)
        add_formatted_text(p, line, 12)
        i += 1


def add_list_page(doc, title, items, bookmark_id, bookmark_name):
    p = doc.add_paragraph()
    set_paragraph_format(p, WD_ALIGN_PARAGRAPH.CENTER, 16, after=12)
    add_text(p, title, 16, True)
    add_bookmark(p, bookmark_id, bookmark_name)
    for label, bookmark_id in items:
        p = doc.add_paragraph()
        set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 12)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.25), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add_text(p, label, 12)
        add_text(p, "\t", 12)
        add_field(p, f"PAGEREF ref_{bookmark_id} \\h", 12)


def scan_content_files(files):
    state = {"headings": [], "figures": [], "tables": [], "bookmark_id": 1}
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                level = len(stripped) - len(stripped.lstrip("#"))
                if level <= 3:
                    state["headings"].append((stripped[level:].strip(), level, state["bookmark_id"]))
                    state["bookmark_id"] += 1
            elif stripped.startswith("**Table ") and stripped.endswith("**"):
                caption = stripped.strip("*")
                state["tables"].append((caption, state["bookmark_id"]))
                state["bookmark_id"] += 1
            elif stripped.startswith("**Fig. ") and stripped.endswith("**"):
                caption = stripped.strip("*")
                state["figures"].append((caption, state["bookmark_id"]))
                state["bookmark_id"] += 1
    return state


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    add_page_format(section, "lowerRoman", 1)
    add_page_number(section)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    for style_name in ("List Bullet", "List Number", "Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[style_name]
        style.font.name = FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style.font.color.rgb = RGBColor(0, 0, 0)
        if style_name in ("List Bullet", "List Number"):
            style.font.size = Pt(12)

    content_files = CHAPTER_FILES + [CONCLUSION, REFERENCES]
    state = scan_content_files(content_files)

    add_centered_lines(
        doc,
        [
            "PROJECT WORK - I SEMINAR REPORT",
            "on",
            "F2 - RETAIL DIGITAL TWIN FOR HYPER-PERSONALIZED CUSTOMER JOURNEY SIMULATION",
            "Submitted as part of VII Semester curriculum requirement",
            "by",
            "1. Furqan Ahmed (1604-23-733-141)",
            "2. Darzi Khaja Saleem Ahmed (1604-23-733-146)",
            "3. Syed Umar (1604-23-733-155)",
        ],
        [16, 14, 16, 14, 14, 14, 14, 14],
        [True, True, True, False, False, False, False, False],
    )
    logo_paragraph = doc.add_paragraph()
    logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_format(logo_paragraph, WD_ALIGN_PARAGRAPH.CENTER, 12, before=12, after=12)
    logo = ROOT / "figures" / "mjcet_logo.jpeg"
    if not logo.exists():
        raise FileNotFoundError(f"College logo extracted from the supplied template is missing: {logo}")
    logo_paragraph.add_run().add_picture(str(logo), width=Inches(1.45))
    add_centered_lines(
        doc,
        [
            "COMPUTER SCIENCE AND ENGINEERING DEPARTMENT",
            "MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY",
            "(2026-27)",
        ],
        [14, 14, 14],
        [True, True, False],
    )
    doc.add_page_break()

    certificate_paragraphs = add_centered_lines(
        doc,
        [
            "MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY",
            "Department of Computer Science and Engineering",
            "CERTIFICATE",
        ],
        [16, 14, 16],
        [True, True, True],
    )
    add_bookmark(certificate_paragraphs[2], 100, "front_certificate")
    p = doc.add_paragraph()
    set_paragraph_format(p)
    add_text(p, "This is to certify that the Project Work-I seminar report entitled “F2 - Retail Digital Twin for Hyper-Personalized Customer Journey Simulation” has been submitted by:", 12)
    for student in [
        "1. Furqan Ahmed (1604-23-733-141)",
        "2. Darzi Khaja Saleem Ahmed (1604-23-733-146)",
        "3. Syed Umar (1604-23-733-155)",
    ]:
        p = doc.add_paragraph()
        set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 12)
        add_text(p, student)
    p = doc.add_paragraph()
    set_paragraph_format(p)
    add_text(p, "under the supervision of Mr. Mohiuddin Sir, and is a bona fide work carried out by them as part of the partial fulfillment of the requirements of Project Work-I of the B.E. (CSE) curriculum.", 12)
    cert_table = doc.add_table(rows=2, cols=4)
    cert_table.style = "Table Grid"
    signatories = [
        ("Guide", "Mr. Mohiuddin Sir"),
        ("Project Coordinator", "Mrs. Tasneem Bano Rehman"),
        ("HEAD1", "Dr. Shabeer Ahmed"),
        ("HEAD2", "Dr. Maniza Hijab"),
    ]
    for i, (label, name) in enumerate(signatories):
        cert_table.cell(0, i).text = label
        cert_table.cell(1, i).text = name
        for row in cert_table.rows:
            cell = row.cells[i]
            for p in cell.paragraphs:
                set_paragraph_format(p, WD_ALIGN_PARAGRAPH.CENTER, 12)
                for run in p.runs:
                    set_run_font(run, 12, row is cert_table.rows[0])
    doc.add_page_break()

    abstract = (ROOT / "front_matter.md").read_text(encoding="utf-8")
    abstract_match = re.search(r"## Abstract\s+(.*?)(?:\n\*\*Abstract word count:.*)?$", abstract, re.S)
    abstract_text = abstract_match.group(1).strip() if abstract_match else ""
    abstract_text = re.sub(r"\n+", " ", abstract_text)
    abstract_text = re.sub(r"\s+", " ", abstract_text)
    p = doc.add_paragraph()
    set_paragraph_format(p, WD_ALIGN_PARAGRAPH.CENTER, 16, after=14)
    add_text(p, "ABSTRACT", 16, True)
    add_bookmark(p, 101, "front_abstract")
    p = doc.add_paragraph()
    set_paragraph_format(p)
    add_formatted_text(p, abstract_text, 12)
    doc.add_page_break()

    toc = doc.add_paragraph()
    set_paragraph_format(toc, WD_ALIGN_PARAGRAPH.CENTER, 16, after=12)
    add_text(toc, "TABLE OF CONTENTS", 16, True)
    toc_front_items = [
        ("Certificate", "ii"),
        ("Abstract", "iii"),
        ("Table of Contents", "iv"),
    ]
    if state["figures"]:
        toc_front_items.append(("List of Figures", "vi"))
    if state["tables"]:
        toc_front_items.append(("List of Tables", "vii" if state["figures"] else "vi"))
    for label, page_number in toc_front_items:
        p = doc.add_paragraph()
        set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 12)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.25), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add_text(p, label, 12)
        add_text(p, "\t", 12)
        add_text(p, page_number, 12)
    for title, level, bookmark_id in state["headings"]:
        p = doc.add_paragraph()
        set_paragraph_format(p, WD_ALIGN_PARAGRAPH.LEFT, 12)
        if level == 2:
            p.paragraph_format.left_indent = Inches(0.25)
        elif level == 3:
            p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.25), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add_text(p, title, 12, bold=(level == 1))
        add_text(p, "\t", 12)
        add_field(p, f"PAGEREF ref_{bookmark_id} \\h", 12)
    if state["figures"]:
        doc.add_page_break()
        add_list_page(doc, "LIST OF FIGURES", state["figures"], 102, "front_figures")
    if state["tables"]:
        doc.add_page_break()
        add_list_page(doc, "LIST OF TABLES", state["tables"], 103, "front_tables")
    chapter_section = doc.add_section(WD_SECTION.NEW_PAGE)
    chapter_section.page_width = Inches(8.27)
    chapter_section.page_height = Inches(11.69)
    chapter_section.top_margin = Inches(1)
    chapter_section.bottom_margin = Inches(1)
    chapter_section.left_margin = Inches(1)
    chapter_section.right_margin = Inches(1)
    add_page_format(chapter_section, "decimal", 1)
    chapter_section.footer.is_linked_to_previous = False
    add_page_number(chapter_section)

    body_state = {"headings": [], "figures": [], "tables": [], "bookmark_id": 1}
    for index, file in enumerate(content_files):
        raw = file.read_text(encoding="utf-8")
        first_heading = re.search(r"^# .+$", raw, re.M)
        if first_heading and index > 0:
            doc.add_page_break()
        add_markdown_content(doc, file, body_state)

    settings = doc.settings._element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)
    doc.save(OUTPUT)
    print(f"Created {OUTPUT}")
    print(f"Abstract word count: {len(abstract_text.split())}")
    print(f"Figures: {len(state['figures'])}; tables: {len(state['tables'])}")


if __name__ == "__main__":
    main()
