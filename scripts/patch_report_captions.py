"""Patches COM7032M_ITS_Report.docx in-place to add Table/Figure captions and sources without overwriting user images."""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "COM7032M_ITS_Report.docx"
BACKUP_PATH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\712056f4-6993-4c28-8ea3-7d9ea52ca360\scratch\COM7032M_ITS_Report_before_patch.docx"
)

TABLE_SPECS = {
    1: (
        "Table 1: Functional engineering perspectives and delivered artefacts",
        "Source: Author's own work.",
    ),
    2: (
        "Table 2: Executed project stages, status, and verified deliverables",
        "Source: Author's own work.",
    ),
    3: (
        "Table 3: Project risk management and contingency log",
        "Source: Author's own work.",
    ),
    4: (
        "Table 4: Comparative evaluation of reviewed ITSs and AI programming tutors against PyOntoTutor",
        "Source: Author's synthesis based on Weber and Brusilovsky (2001), Mitrovic (2003), Vesin et al. (2012), "
        "Guo (2013), Gerdes et al. (2017), Liffiton et al. (2023), Roest, Keuning and Jeuring (2024), "
        "Perez and Ong (2024), and Alshboul and Baksa-Varga (2025).",
    ),
    5: (
        "Table 5: Functional and non-functional system requirements and verification methods",
        "Source: Author's own work.",
    ),
    6: (
        "Table 6: Summary of OWL 2 ontology constructs, axioms, and constraints",
        "Source: Author's own ontology schema (ontology/python_tutor_ontology.owl), verified in Protégé 5.6.9.",
    ),
    8: (
        "Table 7: In-process ASGI and SPARQL endpoint latency measurements (20 runs per endpoint)",
        "Source: Author's empirical benchmark output (scripts/run_benchmark.py).",
    ),
    9: (
        "Table 8: Heuristic usability walkthrough of PyOntoTutor against Nielsen's (1994) ten heuristics",
        "Source: Adapted from Nielsen (1994); usability observations from Author's own system testing.",
    ),
    10: (
        "Table 9: Automated pytest suite and containerised browser verification results",
        "Source: Author's automated test suite (tests/) and live browser console audit.",
    ),
    11: (
        "Table 10: Summary of permitted AI assistance and independent student verification",
        "Source: Author's own process record following York St John University AI Use guidelines.",
    ),
}

FIGURE_SOURCES = {
    "Figure 1:": "Source: Author's own work (created in Microsoft Excel).",
    "Figure 2:": "Source: Author's own work (created in draw.io).",
    "Figure 3:": "Source: Author's own system output (Docker container pyontotutor-its).",
    "Figure 4:": "Source: Author's own work (created in draw.io).",
    "Figure 5:": "Source: Author's own ontology inspected in Protégé 5.6.9 (Musen and the Protégé Team, 2015).",
    "Figure 6:": "Source: Author's own ontology inspected in Protégé 5.6.9 with HermiT 1.4.3.456.",
    "Figure 7:": "Source: Author's own ontology inspected in Protégé 5.6.9.",
    "Figure 8:": "Source: Author's own ontology inspected in Protégé 5.6.9 with HermiT 1.4.3.456.",
    "Figure 9:": "Source: Author's own system output (PyOntoTutor Web UI).",
    "Figure 10:": "Source: Author's own system output (PyOntoTutor Web UI).",
    "Figure 11:": "Source: Author's own empirical benchmark and ontology counts (created in Microsoft Excel).",
}


def make_styled_paragraph(
    doc: Document,
    text: str,
    *,
    bold: bool = False,
    italic: bool = True,
    size_pt: float = 9.0,
    color_rgb: tuple[int, int, int] = (51, 65, 85),
    align=WD_ALIGN_PARAGRAPH.LEFT,
    space_before: float = 2.0,
    space_after: float = 6.0,
    keep_with_next: bool = False,
):
    """Create a detached styled paragraph element ready to insert before/after an XML node."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = keep_with_next
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = "Calibri"
    r.font.size = Pt(size_pt)
    r.font.color.rgb = RGBColor(*color_rgb)
    # Detach from end of body so caller can place it at exact position
    p._p.getparent().remove(p._p)
    return p


def patch_report() -> None:
    BACKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPORT_PATH, BACKUP_PATH)

    doc = Document(str(REPORT_PATH))

    # 1. Clean Section 2 execution date wording & Table 2.1 / 2.2 references
    for p in doc.paragraphs:
        if "executed and verified on 1 December 2026" in p.text:
            for r in p.runs:
                r.text = (
                    r.text.replace(" executed and verified on 1 December 2026", " executed and verified")
                    .replace("Table 2.1", "Table 1")
                    .replace("Table 2.2", "Table 2")
                )
        elif p.text.startswith("Figure 1:"):
            for r in p.runs:
                r.text = r.text.replace(" (1 December 2026)", "")
        elif p.text.startswith("Figure 10:"):
            for r in p.runs:
                r.text = r.text.replace(
                    "Misconception_ElifFallthrough",
                    "Misconception_RangeInclusiveStop",
                )

    # 2. Remove '(1 Dec 2026)' from Table 2 cells
    t2 = doc.tables[2]
    for row in t2.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.text = r.text.replace(" (1 Dec 2026)", "")

    # 3. Insert Table captions ABOVE and Sources BELOW each data table
    for tbl_idx, (caption_txt, source_txt) in TABLE_SPECS.items():
        tbl = doc.tables[tbl_idx]
        tbl_el = tbl._tbl

        cap_p = make_styled_paragraph(
            doc,
            caption_txt,
            bold=True,
            italic=False,
            size_pt=9.5,
            color_rgb=(30, 41, 59),
            align=WD_ALIGN_PARAGRAPH.LEFT,
            space_before=6.0,
            space_after=3.0,
            keep_with_next=True,
        )
        src_p = make_styled_paragraph(
            doc,
            source_txt,
            bold=False,
            italic=True,
            size_pt=8.5,
            color_rgb=(71, 85, 105),
            align=WD_ALIGN_PARAGRAPH.LEFT,
            space_before=2.0,
            space_after=8.0,
            keep_with_next=False,
        )
        tbl_el.addprevious(cap_p._p)
        tbl_el.addnext(src_p._p)

    # 4. Insert Figure sources BELOW each Figure caption
    # Snapshot paragraphs list first so insertion doesn't shift iteration
    snapshot = list(doc.paragraphs)
    for p in snapshot:
        for prefix, src_txt in FIGURE_SOURCES.items():
            if p.text.startswith(prefix):
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                src_p = make_styled_paragraph(
                    doc,
                    src_txt,
                    bold=False,
                    italic=True,
                    size_pt=8.5,
                    color_rgb=(71, 85, 105),
                    align=WD_ALIGN_PARAGRAPH.CENTER,
                    space_before=0.0,
                    space_after=8.0,
                    keep_with_next=False,
                )
                p._p.addnext(src_p._p)
                break

    # 5. Ensure anonymous metadata stays clean
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    cp.title = "COM7032M Artificial Intelligence Portfolio — PyOntoTutor"
    now = datetime(2026, 12, 3, 11, 20, 0, tzinfo=timezone.utc)
    cp.created = now
    cp.modified = now

    doc.save(str(REPORT_PATH))
    print(f"Successfully patched {REPORT_PATH} (backup at {BACKUP_PATH})")


if __name__ == "__main__":
    patch_report()
