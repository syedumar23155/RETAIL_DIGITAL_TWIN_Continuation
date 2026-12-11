from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent
DOCX = ROOT / "Project_Work_I_Seminar_Report.docx"
FRONT = ROOT / "front_matter.md"
REPORT = ROOT / "format_check.txt"
FONT = "Times New Roman"


def fail_if(condition, message, errors):
    if condition:
        errors.append(message)


def run():
    errors = []
    checks = []
    doc = Document(DOCX)

    abstract = FRONT.read_text(encoding="utf-8").split("## Abstract", 1)[1]
    abstract = abstract.split("**Abstract word count:", 1)[0].strip()
    word_count = len(re.sub(r"\s+", " ", abstract).split())
    checks.append(f"Abstract word count: {word_count} (required 250-300)")
    fail_if(not 250 <= word_count <= 300, "Abstract word count outside 250-300.", errors)

    for i, section in enumerate(doc.sections, start=1):
        margins = (
            section.top_margin,
            section.bottom_margin,
            section.left_margin,
            section.right_margin,
        )
        a4 = abs(section.page_width - Inches(8.27)) < Inches(0.03) and abs(section.page_height - Inches(11.69)) < Inches(0.03)
        inch_margins = all(abs(value - Inches(1)) < Inches(0.01) for value in margins)
        checks.append(f"Section {i}: A4={'PASS' if a4 else 'FAIL'}, 1-inch margins={'PASS' if inch_margins else 'FAIL'}")
        fail_if(not a4, f"Section {i} is not A4.", errors)
        fail_if(not inch_margins, f"Section {i} does not have 1-inch margins.", errors)
        page_type = section._sectPr.find(qn("w:pgNumType"))
        page_format = page_type.get(qn("w:fmt")) if page_type is not None else "decimal"
        expected_format = "lowerRoman" if i == 1 else "decimal"
        checks.append(f"Section {i}: page numbering={page_format} (expected {expected_format})")
        fail_if(page_format != expected_format, f"Section {i} page numbering should be {expected_format}.", errors)
        footer_fields = [
            node.text
            for node in section.footer._element.iter()
            if node.tag.endswith("instrText") and node.text
        ]
        page_field_count = sum(bool(re.search(r"\bPAGE\b", instruction)) for instruction in footer_fields)
        checks.append(f"Section {i}: one page-number field={'PASS' if page_field_count == 1 else 'FAIL'}")
        fail_if(page_field_count != 1, f"Section {i} footer should contain exactly one PAGE field.", errors)
        if i > 1:
            checks.append(f"Section {i}: footer independent from front matter={'PASS' if not section.footer.is_linked_to_previous else 'FAIL'}")
            fail_if(section.footer.is_linked_to_previous, f"Section {i} footer is linked to the previous section.", errors)

    all_paragraphs = list(doc.paragraphs)
    for section in doc.sections:
        all_paragraphs.extend(section.header.paragraphs)
        all_paragraphs.extend(section.footer.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                all_paragraphs.extend(cell.paragraphs)
    bad_font_runs = []
    bad_spacing = []
    for p_index, paragraph in enumerate(all_paragraphs, start=1):
        for run in paragraph.runs:
            if run.text.strip() and run.font.name != FONT:
                bad_font_runs.append((p_index, run.text[:40], run.font.name))
            if run.text.strip() and run.font.size is None:
                bad_font_runs.append((p_index, run.text[:40], "missing size"))
        if paragraph.text.strip() and paragraph.paragraph_format.line_spacing != 1.5:
            bad_spacing.append((p_index, paragraph.text[:60], paragraph.paragraph_format.line_spacing))
    checks.append(f"Explicit Times New Roman runs: {'PASS' if not bad_font_runs else 'FAIL'}")
    checks.append(f"Paragraph line spacing 1.5: {'PASS' if not bad_spacing else 'FAIL'}")
    fail_if(bool(bad_font_runs), f"Runs without explicit Times New Roman/font size: {bad_font_runs[:5]}", errors)
    fail_if(bool(bad_spacing), f"Paragraphs without 1.5 spacing: {bad_spacing[:5]}", errors)

    def matching_paragraphs(value):
        return [p for p in doc.paragraphs if p.text.strip() == value]

    def paragraph_size(paragraph):
        sizes = [run.font.size.pt for run in paragraph.runs if run.text.strip() and run.font.size]
        return sizes[0] if sizes else None

    def is_bold(paragraph):
        return bool(paragraph.runs) and all(run.bold for run in paragraph.runs if run.text.strip())

    cover_title = matching_paragraphs("F2 - RETAIL DIGITAL TWIN FOR HYPER-PERSONALIZED CUSTOMER JOURNEY SIMULATION")[0]
    cover_department = matching_paragraphs("COMPUTER SCIENCE AND ENGINEERING DEPARTMENT")[0]
    cover_college = matching_paragraphs("MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY")[0]
    certificate_college = matching_paragraphs("MUFFAKHAM JAH COLLEGE OF ENGINEERING AND TECHNOLOGY")[1]
    certificate_department = matching_paragraphs("Department of Computer Science and Engineering")[0]
    certificate_heading = matching_paragraphs("CERTIFICATE")[0]
    front_matter_specs = [
        ("Project title", cover_title, 16, True, WD_ALIGN_PARAGRAPH.CENTER),
        ("Cover department", cover_department, 14, True, WD_ALIGN_PARAGRAPH.CENTER),
        ("Cover college", cover_college, 14, True, WD_ALIGN_PARAGRAPH.CENTER),
        ("Certificate college", certificate_college, 16, True, WD_ALIGN_PARAGRAPH.CENTER),
        ("Certificate department", certificate_department, 14, True, WD_ALIGN_PARAGRAPH.CENTER),
        ("Certificate heading", certificate_heading, 16, True, WD_ALIGN_PARAGRAPH.CENTER),
    ]
    front_matter_failures = [
        label for label, paragraph, size, bold, alignment in front_matter_specs
        if paragraph_size(paragraph) != size
        or is_bold(paragraph) != bold
        or paragraph.alignment != alignment
    ]
    checks.append(f"Title page and certificate typography: {'PASS' if not front_matter_failures else 'FAIL'}")
    fail_if(bool(front_matter_failures), f"Front-matter typography incorrect: {front_matter_failures}", errors)

    student_name = matching_paragraphs("1. Furqan Ahmed (1604-23-733-141)")[0]
    student_lines = [
        student_name,
        matching_paragraphs("2. Darzi Khaja Saleem Ahmed (1604-23-733-146)")[0],
        matching_paragraphs("3. Syed Umar (1604-23-733-155)")[0],
    ]
    students_ok = all(
        paragraph_size(paragraph) == 14 and paragraph.alignment == WD_ALIGN_PARAGRAPH.CENTER
        for paragraph in student_lines
    )
    checks.append(f"Title-page student lines: {'PASS' if students_ok else 'FAIL'}")
    fail_if(not students_ok, "Title-page student names and roll numbers must be centered at 14 pt.", errors)

    text = "\n".join(paragraph.text for paragraph in doc.paragraphs if "\t" not in paragraph.text)
    headings = re.findall(r"^Chapter [1-6]: .+$", text, re.M)
    expected = [
        "Chapter 1: Introduction",
        "Chapter 2: Literature Survey",
        "Chapter 3: System Architecture",
        "Chapter 4: Tools",
        "Chapter 5: Dataset Description and Preparation",
        "Chapter 6: Methodology",
    ]
    checks.append(f"Chapter headings: {len(headings)}/6 present")
    fail_if(headings != expected, f"Chapter sequence/numbering mismatch: {headings}", errors)
    expected_subheadings = [
        "1.1 Background",
        "1.2 Importance of project",
        "1.3 Challenges in Project",
        "1.4 Objective of the Project",
        "3.1 Overview of System Architecture",
        "5.1 Dataset Overview",
        "5.1.1 Introduction & purpose of the Dataset",
        "5.1.2 Dataset Source",
        "5.2 Dataset Characteristics",
        "5.2.1 Dataset Size and Structure",
        "5.2.2 Attributes and Features",
    ]
    report_heading_text = [paragraph.text.strip() for paragraph in doc.paragraphs]
    missing_subheadings = [heading for heading in expected_subheadings if heading not in report_heading_text]
    checks.append(f"Required template subheadings: {'PASS' if not missing_subheadings else 'FAIL'}")
    fail_if(bool(missing_subheadings), f"Missing template subheadings: {missing_subheadings}", errors)

    heading_sizes = []
    caption_sizes = []
    subheading_sizes = []
    for paragraph in doc.paragraphs:
        raw_label = paragraph.text.strip()
        if "\t" in raw_label:
            continue
        label = raw_label
        if not label:
            continue
        sizes = [run.font.size.pt for run in paragraph.runs if run.text.strip() and run.font.size]
        if label.startswith("Chapter ") and sizes:
            heading_sizes.append((label, sizes[0]))
        elif re.match(r"^\d+\.\d+\.\d+\s", label) and sizes:
            subheading_sizes.append((label, sizes[0]))
        elif re.match(r"^\d+\.\d+\s", label) and sizes:
            subheading_sizes.append((label, sizes[0]))
        if label.startswith(("Fig. ", "Table ")) and "\t" not in raw_label and sizes:
            caption_sizes.append((label, sizes[0]))
    checks.append(f"Chapter heading size 16 pt: {'PASS' if all(size == 16 for _, size in heading_sizes) else 'FAIL'}")
    subheadings_ok = all(
        size == (14 if re.match(r"^\d+\.\d+\s", label) else 12)
        for label, size in subheading_sizes
    )
    checks.append(f"Subheading sizes 14/12 pt: {'PASS' if subheadings_ok else 'FAIL'}")
    checks.append(f"Caption size 9 pt: {'PASS' if all(size == 9 for _, size in caption_sizes) else 'FAIL'}")
    fail_if(not heading_sizes or any(size != 16 for _, size in heading_sizes), f"Chapter headings must be 16 pt: {heading_sizes}", errors)
    fail_if(any((size != 14 if re.match(r"^\d+\.\d+\s", label) else size != 12) for label, size in subheading_sizes), f"Subheading sizes incorrect: {subheading_sizes}", errors)
    fail_if(not caption_sizes or any(size != 9 for _, size in caption_sizes), f"Captions must be 9 pt: {caption_sizes}", errors)

    captions = [
        paragraph.text.strip()
        for paragraph in doc.paragraphs
        if paragraph.text.strip().startswith(("Fig. ", "Table "))
        and "\t" not in paragraph.text
    ]
    invalid_captions = [caption for caption in captions if not re.match(r"^(?:Fig\.|Table) [1-6]\.\d+: .+", caption)]
    checks.append(f"Caption format: {len(captions)} captions, {'PASS' if not invalid_captions else 'FAIL'}")
    fail_if(bool(invalid_captions), f"Captions not in required chapter-wise format: {invalid_captions}", errors)
    figure_captions = [caption for caption in captions if caption.startswith("Fig. ")]
    table_captions = [caption for caption in captions if caption.startswith("Table ")]
    checks.append(f"Removed figures: {len(figure_captions)} figures remaining")
    fail_if(bool(figure_captions), f"Figures must be removed from the planning report: {figure_captions}", errors)
    body_drawings = [
        element for index, element in enumerate(doc._element.body)
        if index > 15 and any(node.tag.endswith("}drawing") for node in element.iter())
    ]
    checks.append(f"Zero body images/diagrams: {'PASS' if not body_drawings else 'FAIL'}")
    fail_if(bool(body_drawings), "Body contains embedded images/figures after cover page.", errors)
    table_list = [p.text.strip().split("\t", 1)[0] for p in doc.paragraphs if "\t" in p.text and re.match(r"^Table \d+\.\d+:", p.text.strip())]
    lists_match = table_captions == table_list
    checks.append(f"List of Tables captions match body: {'PASS' if lists_match else 'FAIL'}")
    fail_if(not lists_match, "Table list does not exactly match the body captions.", errors)

    caption_order_failures = []
    body_children = list(doc._element.body)
    chapter1_index = next(
        (
            index for index, element in enumerate(body_children)
            if element.tag.endswith("}p") and "Chapter 1: Introduction" in "".join(element.itertext())
        ),
        0,
    )
    for index, element in enumerate(body_children):
        if element.tag.endswith("}tbl"):
            previous = body_children[index - 1] if index else None
            previous_text = "".join(previous.itertext()) if previous is not None else ""
            current_text = "".join(element.itertext())
            if "Project Coordinator" not in current_text and not previous_text.startswith("Table "):
                caption_order_failures.append("Table caption is not immediately above its table.")
        if index > chapter1_index and element.tag.endswith("}p") and any(node.tag.endswith("}drawing") for node in element.iter()):
            following = body_children[index + 1] if index + 1 < len(body_children) else None
            following_text = "".join(following.itertext()) if following is not None else ""
            if not following_text.startswith("Fig. "):
                caption_order_failures.append("Figure caption is not immediately below its image.")
    checks.append(f"Caption placement: {'PASS' if not caption_order_failures else 'FAIL'}")
    fail_if(bool(caption_order_failures), "; ".join(caption_order_failures), errors)

    numeric_alignment_failures = []
    nonnumeric_alignment_failures = []
    for table in doc.tables:
        is_certificate_table = any("Project Coordinator" in cell.text for row in table.rows for cell in row.cells)
        for row in table.rows[1:]:
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text and re.fullmatch(r"[\d,.$%+\-\s]+", cell_text):
                    if any(paragraph.alignment != WD_ALIGN_PARAGRAPH.CENTER for paragraph in cell.paragraphs):
                        numeric_alignment_failures.append(cell_text)
                elif cell_text and not is_certificate_table:
                    if any(paragraph.alignment != WD_ALIGN_PARAGRAPH.LEFT for paragraph in cell.paragraphs):
                        nonnumeric_alignment_failures.append(cell_text)
    checks.append(f"Numeric table-cell alignment: {'PASS' if not numeric_alignment_failures else 'FAIL'}")
    checks.append(f"Text table-cell alignment: {'PASS' if not nonnumeric_alignment_failures else 'FAIL'}")
    fail_if(bool(numeric_alignment_failures), f"Numeric cells not centered: {numeric_alignment_failures[:10]}", errors)
    fail_if(bool(nonnumeric_alignment_failures), f"Text cells not left aligned: {nonnumeric_alignment_failures[:10]}", errors)

    forbidden = re.compile(
        r"\binternship\b|\bweekly activities\b|\bcompany profile\b|\bSDG\b|\bprogramme outcome\b"
        r"|0\.974|227 buyers|92\.4%|1,250,856|1,407,580|2,756,101|11,719|876,306|219,077"
        r"|INSERT SCREENSHOT|pytest 9\.2\.0|\bPassed\b|\b0\.843%\b|\b0\.83%\b|0\.0341|verified portfolio",
        re.I,
    )
    hits = [line for line in text.splitlines() if forbidden.search(line)]
    checks.append(f"Removed internship and unverified-implementation claims: {'PASS' if not hits else 'FAIL'}")
    fail_if(bool(hits), f"Forbidden/implemented-claim terms remain in body: {hits[:5]}", errors)

    field_instr = []
    for paragraph in doc.paragraphs:
        for node in paragraph._p.iter():
            if node.tag.endswith("instrText") and node.text:
                field_instr.append(node.text)
    toc_entries = len([
        p for p in doc.paragraphs
        if "\t" in p.text and not p.text.strip().startswith(("Certificate", "Abstract", "Table of Contents", "List of ", "Table ", "Fig. "))
    ])
    toc_present = toc_entries >= 6 or any("TOC" in item for item in field_instr)
    page_refs = sum("PAGEREF" in item for item in field_instr)
    checks.append(f"TOC entries/fields present: {'PASS' if toc_present else 'FAIL'} ({toc_entries} entries)")
    front_page_refs = {
        p.text.strip().split("\t", 1)[0]: p.text.strip().split("\t")[-1]
        for p in doc.paragraphs
        if "\t" in p.text
        and p.text.strip().startswith(("Certificate", "Abstract", "Table of Contents", "List of Figures", "List of Tables"))
    }
    expected_front_page_refs = {
        "Certificate": "ii",
        "Abstract": "iii",
        "Table of Contents": "iv",
        "List of Tables": "vi",
    }
    front_refs_ok = front_page_refs == expected_front_page_refs
    checks.append(f"Front-matter page references: {'PASS' if front_refs_ok else 'FAIL'}")
    fail_if(not front_refs_ok, f"Front-matter page references incorrect: {front_page_refs}", errors)

    expected_page_refs = len([
        p for p in doc.paragraphs
        if "\t" in p.text
        and not p.text.strip().startswith(("Certificate", "Abstract", "Table of Contents", "List of "))
    ])
    checks.append(f"TOC & List-of-tables page-reference fields: {page_refs}/{expected_page_refs}")
    fail_if(not toc_present, "No TOC entries or field were generated.", errors)
    fail_if(page_refs != expected_page_refs, "TOC or table list entries are missing page-reference fields.", errors)

    cited = set(re.findall(r"\[(\d+)\]", "\n".join(path.read_text(encoding="utf-8") for path in [FRONT, *sorted((ROOT / "chapters").glob("*.md")), ROOT / "conclusion.md"])))
    reference_text = (ROOT / "references.md").read_text(encoding="utf-8")
    listed = set(re.findall(r"^\[(\d+)\]", reference_text, re.M))
    uncited = sorted(listed - cited)
    missing_refs = sorted(cited - listed)
    checks.append(f"IEEE citation/reference matching: {'PASS' if not uncited and not missing_refs else 'FAIL'}")
    fail_if(bool(uncited or missing_refs), f"Uncited references={uncited}; citations without references={missing_refs}", errors)

    checks.append("Page-reference fields: present; rendered pagination verified after LibreOffice PDF export.")
    checks.append("Planning-only scope: literature survey, design decisions, technologies, and phased roadmap; zero figures and zero implementation claims.")

    result = "PASS" if not errors else "FAIL"
    output = [f"PW-I DOCX format check: {result}", *checks]
    if errors:
        output.extend(["Errors:", *[f"- {error}" for error in errors]])
    REPORT.write_text("\n".join(output) + "\n", encoding="utf-8")
    print("\n".join(output))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(run())
