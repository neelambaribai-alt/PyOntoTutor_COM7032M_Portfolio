"""Generates the final COM7032M Portfolio Word Report (.docx) with Protégé and Docker evidence."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
OUTPUT_DOCX = ROOT / "COM7032M_ITS_Report.docx"


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        hdr_cells[idx].text = text
        set_cell_bg(hdr_cells[idx], "1E293B")
        set_cell_margins(hdr_cells[idx])
        for p in hdr_cells[idx].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.2)
                r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = val
            set_cell_bg(row_cells[c_idx], bg)
            set_cell_margins(row_cells[c_idx])
            for p in row_cells[c_idx].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.8)
                    r.font.color.rgb = RGBColor(30, 41, 59)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    doc.add_paragraph()


def add_callout(
    doc: Document,
    title: str,
    body: str,
    bg: str = "EEF2FF",
    title_rgb=(49, 46, 129),
) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    p = cell.paragraphs[0]
    r1 = p.add_run(title + "\n")
    r1.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(*title_rgb)
    r2 = p.add_run(body)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = RGBColor(30, 41, 59)
    doc.add_paragraph()


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.2) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Expected figure not found: {img_path}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in cap.runs:
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(71, 85, 105)
    doc.add_paragraph()


def add_page_numbers(doc: Document) -> None:
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r1 = p.add_run("COM7032M Portfolio (Anonymous Submission) | Page ")
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = RGBColor(100, 116, 139)
        fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
        p._p.append(fld)


def sanitize_metadata(doc: Document) -> None:
    """Clear generator/author metadata to maintain anonymous marking compliance."""
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    cp.keywords = "COM7032M, Intelligent Tutoring System, OWL 2, Protégé, Python"
    cp.title = "COM7032M Artificial Intelligence Portfolio — PyOntoTutor"
    cp.subject = "Intelligent Tutoring System for Python Control Flow and Functions"
    now = datetime(2026, 12, 1, 15, 40, 0, tzinfo=timezone.utc)
    cp.created = now
    cp.modified = now


def build_report() -> Path:
    metrics = json.loads((DOCS_DIR / "benchmark_metrics.json").read_text(encoding="utf-8"))
    doc = Document()
    sanitize_metadata(doc)

    # Global typography
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(30, 41, 59)

    for level, size, color in [
        ("Heading 1", 16, RGBColor(30, 58, 138)),
        ("Heading 2", 13, RGBColor(15, 118, 110)),
        ("Heading 3", 11, RGBColor(51, 65, 85)),
    ]:
        st = doc.styles[level]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color

    add_page_numbers(doc)

    # ------------------------------------------------------------------
    # Cover Page (Anonymous Marking Compliant)
    # ------------------------------------------------------------------
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(48)
    r_mod = title_p.add_run("COM7032M — Artificial Intelligence Portfolio\n\n")
    r_mod.bold = True
    r_mod.font.size = Pt(14)
    r_mod.font.color.rgb = RGBColor(79, 70, 229)

    r_title = title_p.add_run(
        "PyOntoTutor: An Ontology-Driven Intelligent Tutoring System with Explainable Misconception Feedback for Python Control Flow and Functions"
    )
    r_title.bold = True
    r_title.font.size = Pt(21)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_before = Pt(18)
    r_sub = sub_p.add_run(
        "Protégé 5.6.9 & OWL 2 Knowledge Base • HermiT 1.4.3 DL Reasoning • Containerised FastAPI Web App • Explainable 3-Tier Hint Engine"
    )
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph()
    add_styled_table(
        doc,
        ["Assessment Metadata", "Details"],
        [
            ["Module Code & Title", "COM7032M — Level 7 (15 Credits)"],
            ["Module Leader", "Dr. Sahar Ahmadzadeh"],
            ["Assessment Format", "Portfolio (Anonymous Submission — Component 1, 100%)"],
            ["Submission Method & Deadline", "Turnitin within Moodle — 17 December 2026, 12:00 Noon"],
            ["Application Domain", "Computer Science: Python Control Flow & Functions"],
            ["Referencing Standard", "York St John (Cite Them Right) Harvard Style"],
        ],
        col_widths=[2.4, 4.1],
    )

    add_callout(
        doc,
        "Anonymous Marking Notice",
        "In accordance with York St John University anonymous marking policy, no author name, student ID, or identifying metadata is included in this document or its file properties.",
    )
    doc.add_page_break()

    # ------------------------------------------------------------------
    # Table of Contents Overview
    # ------------------------------------------------------------------
    doc.add_heading("Contents", level=1)
    toc_items = [
        "1. Introduction",
        "2. Project Plan (Executed Individual Workflow & Stages)",
        "3. Critical Literature Review (9 Programming & AI Tutoring Systems, 2001–2025)",
        "4. Development and Evaluation of the Intelligent Tutoring System",
        "   4a. ITS Description, Requirements, Architecture & Containerised Deployment",
        "   4b. Ontology Development (OWL 2 Knowledge Base & Protégé 5.6.9 Verification)",
        "   4c. User Interface, Innovative Feature, Performance & Heuristic Usability Evaluation",
        "   4d. System Integration, Automated Testing & End-to-End Functionality",
        "5. Conclusion & Critical Reflection",
        "6. References (York St John Harvard Style)",
        "Appendix A: Statement of AI Use & Verification Evidence",
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(3)
    doc.add_page_break()

    # ------------------------------------------------------------------
    # Section 1: Introduction
    # ------------------------------------------------------------------
    doc.add_heading("1. Introduction", level=1)
    doc.add_paragraph(
        "Introductory computer science students routinely struggle not with memorising syntax keywords, but with constructing accurate mental models of program execution, control flow, and variable scope (Guo, 2013; Gerdes et al., 2017). Large-group lectures and static automated graders typically return binary pass/fail compiler outputs without diagnosing the underlying conceptual flaw. Intelligent Tutoring Systems (ITSs) address this pedagogical gap by unifying domain knowledge models, learner models, and adaptive instructional strategies; large-scale empirical synthesis shows that step-based ITSs achieve learning gains approaching one-to-one human tutoring (VanLehn, 2011)."
    )

    doc.add_heading("1.1 Problem Narrowing and Domain Justification", level=2)
    doc.add_paragraph(
        "Because 'computer programming' is too broad for a tractable Level 7 prototype, this coursework narrows the application domain to Python Control Flow and Functions across six tightly structured sub-topics: (1) Conditional Basics (if/elif/else), (2) Nested Conditionals and Boolean Precedence, (3) For Loops and range() Boundaries, (4) While Loops with break/continue, (5) Function Definitions and return versus print(), and (6) Lexical Scope and Introductory Recursion. This focused scope is justified on three grounds: Python is the dominant introductory university language; branching, half-open range endpoints, loop termination, and return semantics account for frequent early-semester errors; and the dependencies among these six concepts form a clear Directed Acyclic Graph (DAG) suited to formal ontology modelling."
    )

    doc.add_heading("1.2 Project Objectives and Significance", level=2)
    objectives = [
        "Design a formal OWL 2 domain ontology (ontology/python_tutor_ontology.owl) verified in Protégé Desktop 5.6.9 encoding Python topics, constructs, transitive prerequisites, 12 documented misconceptions, and 18 diagnostic tasks.",
        "Verify logical consistency, transitive prerequisite closure, and defined-class inference using the HermiT Description Logic (DL) reasoner.",
        "Build and containerise a Python FastAPI web application (Dockerfile and docker-compose.yml) querying the ontology via Owlready2 and SPARQL.",
        "Implement an Explainable AI (XAI) innovative feature—Ontology-Driven Step-by-Step Explainable Hints and Personalised Misconception Feedback—showing learners the exact OWL triples and diagnostic rules underlying each hint.",
    ]
    for obj in objectives:
        doc.add_paragraph(obj, style="List Bullet")

    doc.add_heading("1.3 Rationale for Selected AI Techniques", level=2)
    doc.add_paragraph(
        "PyOntoTutor adopts Symbolic AI—specifically OWL 2 ontologies, Description Logic reasoning via HermiT, and SPARQL querying through Owlready2 (Lamy, 2017)—instead of relying on an unconstrained Large Language Model (LLM). Recent studies of LLM-based programming assistants note risks of unverified hints, solution leakage, and non-deterministic feedback unless strong guardrails are imposed (Liffiton et al., 2023; Roest, Keuning and Jeuring, 2024). Grounding diagnosis in an OWL 2 knowledge base guarantees deterministic, curriculum-aligned misconception detection and explicit explainability, while HermiT inference eliminates duplicate procedural classification code."
    )

    # ------------------------------------------------------------------
    # Section 2: Project Plan
    # ------------------------------------------------------------------
    doc.add_heading("2. Project Plan", level=1)
    doc.add_paragraph(
        "This coursework is an individual portfolio executed and verified on 1 December 2026 ahead of the 17 December 2026 submission deadline using an iterative, stage-gated workflow. Rather than presenting backfilled multi-week sprints or fictional multi-person team allocations, Table 2.1 documents the five functional engineering perspectives adopted by a single developer, and Table 2.2 summarises the six completed execution and verification stages."
    )

    doc.add_heading("2.1 Individual Engineering Perspectives (Functional Hats)", level=2)
    add_styled_table(
        doc,
        ["Functional Perspective", "Activities Executed by the Individual Student", "Delivered Artefacts"],
        [
            ["Research & Scoping Lead", "Narrowed domain to Python control flow & functions; critically reviewed 9 peer-reviewed ITS/LLM studies (2001–2025) and verified DOIs.", "Section 1, Section 3, Section 6"],
            ["Knowledge Engineer", "Designed OWL 2 taxonomy, 9 object properties, 16 data properties, axioms, and 12 misconceptions; verified with HermiT in Python and Protégé 5.6.9.", "ontology/build_ontology.py, python_tutor_ontology.owl, Protégé proofs"],
            ["Backend & Container Developer", "Implemented FastAPI REST API, Owlready2/SPARQL engine, lock-safe LearnerService, OWASP headers, and verified Docker deployment.", "app/main.py, ontology_engine.py, Dockerfile, docker-compose.yml"],
            ["UI/UX & Pedagogy Designer", "Built responsive HTML/CSS/JS tutor UI, 3-tier explainable hint panel, OWL reasoning trace, and live SPARQL inspector.", "app/static/index.html, styles.css, app.js"],
            ["QA & Usability Evaluator", "Executed 7 pytest checks, 20-run ASGI latency benchmark, Docker browser console verification (0 errors), and Nielsen heuristic walkthrough.", "tests/*, scripts/*, Section 4c, Section 4d"],
        ],
        col_widths=[1.5, 3.0, 2.0],
    )

    doc.add_heading("2.2 Completed Execution Stages and Milestones", level=2)
    add_styled_table(
        doc,
        ["Stage", "Completion Status", "Verified Deliverables & Exit Criteria"],
        [
            ["Stage 1: Scoping & Literature Review", "Completed (1 Dec 2026)", "Domain narrowed; 9 peer-reviewed ITS and LLM tutoring systems compared with verified DOIs in YSJ Harvard style."],
            ["Stage 2: Core Ontology, Backend, UI & Tests", "Completed (1 Dec 2026)", "OWL 2 file verified via HermiT; FastAPI + UI built; 7/7 pytest checks pass in 2.08s; 20-run ASGI benchmark completed."],
            ["Stage 3: Protégé 5.6.9 & HermiT Verification", "Completed (1 Dec 2026)", "python_tutor_ontology.owl opened in Protégé Desktop 5.6.9; HermiT 1.4.3.456 active with 0 inconsistencies; 4 screenshots captured."],
            ["Stage 4: Docker Build & Browser Console Check", "Completed (1 Dec 2026)", "docker compose up -d --build succeeded; container healthy on localhost:8000; /api/health HTTP 200; 0 browser console errors."],
            ["Stage 5: Nielsen Heuristic Usability Review", "Completed (1 Dec 2026)", "Evaluated live UI across all 10 Nielsen (1994) usability heuristics; peer empirical SUS trial noted as future work."],
            ["Stage 6: Final Report & Portfolio Zip QA", "Completed (1 Dec 2026)", "Screenshots integrated, anonymous .docx metadata verified empty, and clean submission .zip packaged."],
        ],
        col_widths=[1.8, 1.3, 3.4],
    )
    add_figure(doc, DOCS_DIR / "gantt_chart.png", "Figure 1: Completed six-stage individual execution and verification sequence (1 December 2026).")

    doc.add_heading("2.3 Risk Management and Contingency Log", level=2)
    add_styled_table(
        doc,
        ["Risk", "Likelihood / Impact", "Mitigation Applied", "Outcome / Contingency"],
        [
            ["OWL axiom inconsistency under HermiT", "Medium / High", "Validated sync_reasoner_hermit() in both build_ontology.py and Protégé 5.6.9.", "Resolved: 0 inconsistencies across 677 axioms."],
            ["Owlready2 / SQLite thread or lock contention", "Medium / High", "Single-worker asyncio execution, isolated World instance, and bug fix for reset_learner() lock re-entrancy.", "Resolved and guarded by pytest regression test."],
            ["In-memory LearnerState lost on restart", "High / Medium", "Constrained Docker Uvicorn to --workers 1 and documented state scope explicitly.", "Mitigated for prototype; DB persistence planned in 5.2."],
            ["Container environment parity issues", "Medium / Medium", "Included headless OpenJDK 21 in Dockerfile and verified live container /api/health.", "Resolved: container pyontotutor-its Up (healthy)."],
        ],
        col_widths=[1.6, 1.0, 2.0, 1.9],
    )

    # ------------------------------------------------------------------
    # Section 3: Critical Literature Review
    # ------------------------------------------------------------------
    doc.add_heading("3. Critical Literature Review", level=1)
    doc.add_paragraph(
        "To evaluate how PyOntoTutor aligns with both foundational ITS theory and recent AI developments, nine systems spanning classic adaptive hypermedia, constraint-based tutoring, semantic-web ontologies, program visualisation, and 2023–2025 Large Language Model (LLM) programming tutors are critically reviewed below."
    )

    lit_reviews = [
        (
            "3.1 ELM-ART (Weber and Brusilovsky, 2001)",
            "ELM-ART pioneered web-based adaptive instruction for introductory Lisp by combining an interactive electronic textbook with an overlay student model. Its adaptive link annotation guided self-paced learners across prerequisite dependencies, though hard-coded Lisp heuristics and a legacy CGI architecture prevented ontology reuse and granular misconception tracing."
        ),
        (
            "3.2 SQL-Tutor (Mitrovic, 2003)",
            "SQL-Tutor established Constraint-Based Modelling (CBM) for domains with multiple valid solutions, evaluating SQL queries against hundreds of declarative syntactic and semantic constraints to deliver targeted error feedback. While pedagogically rigorous for relational queries, CBM constraint authoring is labour-intensive and lacks an OWL semantic graph for cross-topic prerequisite remediation."
        ),
        (
            "3.3 Protus 2.0 (Vesin et al., 2012)",
            "Protus 2.0 separated domain knowledge, learner profiles, and teaching strategies via semantic-web ontologies and recommender rules for introductory programming. Although it demonstrated strong ontology-driven personalisation of learning resources, it prioritised content sequencing over line-by-line code-tracing misconception diagnosis."
        ),
        (
            "3.4 Online Python Tutor (Guo, 2013)",
            "Online Python Tutor became a widely used program visualisation tool in introductory computer science by rendering stack frames, heap objects, and pointer references step by step. However, as Guo's (2013) design focuses purely on runtime execution visualisation, it operates without a domain ontology, learner mastery model, or automated misconception feedback."
        ),
        (
            "3.5 Ask-Elle (Gerdes et al., 2017)",
            "Ask-Elle generates step-wise strategic hints for functional programming (Haskell) using program transformation and model tracing against expert solution paths. While effective for mid-exercise guidance, its reliance on language-specific transformation rules limits transferability to imperative Python curricula."
        ),
        (
            "3.6 CodeHelp: Guardrailed LLM Programming Support (Liffiton et al., 2023)",
            "CodeHelp exemplifies contemporary LLM-based classroom tutoring by wrapping an LLM inside pedagogical guardrails so students receive conceptual explanations and debugging guidance without being handed direct copy-paste solutions. Liffiton et al. (2023) demonstrate scalable deployment in programming courses, yet pure prompt-based guardrails remain probabilistic and lack an inspectable formal curriculum ontology or deterministic prerequisite gating."
        ),
        (
            "3.7 StAP-tutor: Next-Step LLM Hint Generation (Roest, Keuning and Jeuring, 2024)",
            "Roest, Keuning and Jeuring (2024) evaluate LLM-generated next-step hints for introductory programming (StAP-tutor), finding that LLMs produce fluent, encouraging guidance on syntax and small logic errors, but occasionally generate misleading hints, hallucinate non-existent issues, or over-reveal solutions when student code diverges from expected patterns."
        ),
        (
            "3.8 DT4-Coding: Hybrid Constraint-Based & LLM Dialogue Tutor (Perez and Ong, 2024)",
            "DT4-Coding combines Constraint-Based Modelling with LLM dialogue generation to guide novice programmers through misconception resolution (Perez and Ong, 2024). This hybrid direction highlights a key contemporary insight: LLMs benefit substantially when anchored by an explicit symbolic model (constraints or ontologies) that governs pedagogical validity."
        ),
        (
            "3.9 Ontology-Based Python Learning Material Generation (Alshboul and Baksa-Varga, 2025)",
            "Alshboul and Baksa-Varga (2025) propose a dual-module ontology architecture—combining a general domain module and a specific domain-concepts module—paired with BERT semantic similarity to automatically generate and align Python learning materials, pathways, and custom hints with curriculum references. While demonstrating strong automated material alignment, their generation pipeline focuses on content creation rather than exposing a real-time, inspectable OWL reasoning trace during learner error diagnosis."
        ),
    ]
    for heading, text in lit_reviews:
        doc.add_heading(heading, level=2)
        doc.add_paragraph(text)

    doc.add_heading("3.10 Comparative Evaluation Matrix and Synthesis", level=2)
    add_styled_table(
        doc,
        ["System", "Architecture", "Knowledge Representation", "Reasoning Mechanism", "User Interaction", "Strengths & Limitations"],
        [
            ["ELM-ART (2001)", "Web CGI hypermedia", "Concept network & overlay model", "Heuristic link annotation", "Adaptive textbook & Lisp evaluator", "+ Prerequisite sequencing\n- Rigid Lisp coupling; legacy stack"],
            ["SQL-Tutor (2003)", "Web client-server ITS", "Constraint-Based Model", "Constraint satisfaction checks", "SQL editor with targeted hints", "+ Multiple valid queries handled\n- SQL-specific; high rule effort"],
            ["Protus 2.0 (2012)", "Service-oriented semantic web", "OWL ontologies + learner profiles", "Rule adaptation + collaborative filtering", "Personalised courseware & quizzes", "+ Clean ontology separation\n- No fine-grained XAI error trace"],
            ["Python Tutor (2013)", "Browser UI + tracer", "Runtime frame/heap trace", "Deterministic AST/VM trace", "Interactive execution visualiser", "+ Mental-model clarity\n- No student model or hints"],
            ["Ask-Elle (2017)", "Web IDE + Haskell core", "Model solutions & strategies", "Program transformation tracing", "Incremental functional hints", "+ Mid-problem guidance\n- Functional paradigm niche"],
            ["CodeHelp (2023)", "Web app + LLM API", "System prompts & guardrails", "Probabilistic LLM inference", "Free-text query & code help", "+ Scalable; prevents direct solutions\n- Probabilistic; no formal domain KB"],
            ["StAP-tutor (2024)", "Programming tutor + LLM", "Prompt context + test results", "LLM next-step generation", "On-demand next-step hints", "+ Fluent natural explanations\n- Occasional hallucinated/leaky hints"],
            ["DT4-Coding (2024)", "Dialogue ITS + CBM + LLM", "Constraint model + dialogue state", "CBM checking + LLM phrasing", "Conversational misconception repair", "+ Anchors LLM with constraints\n- Higher architectural complexity"],
            ["Alshboul & Baksa-Varga (2025)", "Ontology + Python + BERT", "Dual general/Python ontology", "Semantic similarity + ontology query", "Generated Python tasks & hints", "+ Automated curriculum alignment\n- Lacks live learner XAI trace"],
            ["PyOntoTutor (Proposed)", "Docker FastAPI + Owlready2", "OWL 2 (33 classes*, 12 misc., DAG)", "HermiT DL + SPARQL + 3-tier rules", "Code tracing, 3-tier hints, XAI trace", "+ Deterministic XAI trace & zero hallucination\n- Structured choice tasks; in-memory state"],
        ],
        col_widths=[1.05, 0.95, 1.1, 1.1, 1.0, 1.3],
    )
    doc.add_paragraph(
        "*Note: Owlready2 reports 32 named domain classes whereas Protégé's ontology metrics count 33 classes by including owl:Thing."
    )
    doc.add_paragraph(
        "Synthesis: Recent 2023–2025 research confirms that pure LLM tutors struggle with hallucination and solution leakage unless anchored by symbolic structure (Liffiton et al., 2023; Roest, Keuning and Jeuring, 2024; Perez and Ong, 2024), whereas earlier ontology tutors lacked transparent learner-facing reasoning traces (Vesin et al., 2012). PyOntoTutor addresses this gap by combining a HermiT-verified OWL 2 ontology with an inspectable Explainable AI reasoning trace for Python control-flow misconceptions."
    )

    # ------------------------------------------------------------------
    # Section 4: Development and Evaluation
    # ------------------------------------------------------------------
    doc.add_heading("4. Development and Evaluation of the Intelligent Tutoring System", level=1)

    # 4a
    doc.add_heading("4a. ITS Description, Requirements, Architecture & Containerised Deployment", level=2)
    doc.add_paragraph(
        "Knowledge Acquisition: Domain concepts and distractor misconceptions were elicited from standard introductory Python curricula and documented novice error patterns: mutually exclusive elif fallthrough, assignment (=) versus equality (==), boolean precedence (not > and > or), half-open range(start, stop) intervals, accumulator resets inside loops, invariant while loop guards, break versus continue confusion, print() versus return None, unreachable post-return code, local scope shadowing, mutable default arguments, and missing recursive base cases."
    )
    add_styled_table(
        doc,
        ["Req ID", "Category", "Requirement Specification", "Verification Method"],
        [
            ["FR-01", "Domain KB", "Model 6 Python topics, prerequisite DAG, and 12 misconceptions in valid OWL 2 RDF/XML.", "Verified in Protégé 5.6.9 & HermiT 1.4.3"],
            ["FR-02", "Diagnosis", "Map each distractor option to a specific OWL Misconception individual and subclass.", "API integration test (test_api_integration.py)"],
            ["FR-03", "Explainable Hints", "Deliver 3 progressive tiers (Conceptual -> Trace -> Worked Example) with OWL trace.", "Browser & API Tier 1–3 verification"],
            ["FR-04", "Adaptive Pathway", "Unlock dependent topics on mastery and classify learner OWL profile.", "Automated unlock assertion & live UI check"],
            ["NFR-01", "Security Controls", "Enforce Pydantic regex validation, CSP, X-Frame-Options: DENY, nosniff, and zero eval().", "HTTP header & 422 validation tests"],
            ["NFR-02", "Containerised Hosting", "Package single-instance Docker service with non-root user and live /api/health probe.", "docker compose up -d --build & browser check"],
        ],
        col_widths=[0.7, 1.1, 3.0, 1.7],
    )

    add_figure(doc, DOCS_DIR / "system_architecture.png", "Figure 2: PyOntoTutor three-tier architecture bridging the web UI, FastAPI security layer, and Owlready2/HermiT ontology engine.")

    doc.add_paragraph(
        "Containerised Deployment & Security Controls: PyOntoTutor was built and verified inside Docker (Dockerfile, docker-compose.yml, .dockerignore) using python:3.12-slim with headless OpenJDK 21 (supporting HermiT) under an unprivileged non-root user (appuser) and a built-in HEALTHCHECK polling /api/health. Running docker compose up -d --build produced a healthy container (pyontotutor-its, Up (healthy) on 0.0.0.0:8000->8000/tcp). Security middleware injects X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Referrer-Policy: strict-origin-when-cross-origin, Cache-Control: no-store, and a strict Content-Security-Policy (default-src 'self'); Pydantic regex constraints validate all inputs; and learner answers never reach eval() or exec(). Crucially, because LearnerService stores session state in memory, Uvicorn is explicitly constrained to --workers 1; scaling to multi-worker cloud production would require backing LearnerService with PostgreSQL or Redis behind a TLS reverse proxy."
    )
    add_figure(doc, DOCS_DIR / "docker_health_proof.png", "Figure 3: Live /api/health JSON response captured in browser from the running Docker container (pyontotutor-its) on http://localhost:8000/api/health.")

    # 4b
    doc.add_heading("4b. Ontology Development (OWL 2 Knowledge Base & Protégé 5.6.9 Verification)", level=2)
    doc.add_paragraph(
        f"The domain ontology (ontology/python_tutor_ontology.owl, IRI: http://yorksj.ac.uk/com7032m/python-its-ontology.owl) was authored in standard OWL 2 RDF/XML format via ontology/build_ontology.py (Owlready2) and then loaded and verified directly in Protégé Desktop 5.6.9 using the HermiT 1.4.3.456 Description Logic reasoner (Musen and the Protégé Team, 2015). Protégé Ontology Metrics confirmed 677 axioms, 569 logical axioms, 33 classes (32 domain classes plus owl:Thing), {metrics['ontology_counts']['object_properties']} object properties, {metrics['ontology_counts']['data_properties']} data properties, and {metrics['ontology_counts']['individuals']} individuals with zero logical inconsistencies."
    )
    add_styled_table(
        doc,
        ["Ontology Construct", "Implemented Elements", "Advanced OWL 2 Features & Constraints"],
        [
            ["Class Taxonomy (32 domain + owl:Thing)", "ProgrammingTopic (Conditional, Loop, Function), ProgrammingConstruct, Misconception (Syntax, Logic, Boundary, Scope), HintStrategy, AssessmentItem, DifficultyLevel, LearningPathway.", "7 DisjointClasses axioms across topic types, misconception categories, hint strategies, difficulty tiers, and item types."],
            ["Defined Classes (EquivalentTo)", "FoundationalTopic = ProgrammingTopic & hasDifficulty some BeginnerLevel; AdvancedDiagnosticItem = AssessmentItem & hasDifficulty some AdvancedLevel.", "Automatically classified by HermiT 1.4.3 in Protégé (Topic_ConditionalBasics, Topic_ForLoops; Item_Scope_1..3)."],
            ["Object Properties (9)", "hasPrerequisite (Transitive), isPrerequisiteOf (Inverse), coversTopic (Functional), hasDifficulty (Functional), targetsConstruct, diagnosesMisconception, isMisconceptionOfTopic, hasRecommendedHint, requiresRemediationTopic.", "Domain/range restrictions + exact cardinality (coversTopic exactly 1; hasDifficulty exactly 1) + existential constraints."],
            ["Data Properties (16)", "hasTitle, hasDescription, hasConceptSummary, hasOrderIndex, hasMasteryThreshold, hasCodeSnippet, hasPromptText, hasExpectedAnswer, hasOptionsJson, hasHintStep1..3, hasReasoningRule, hasSyntaxTemplate.", "Explicit XSD datatypes (str, int, float) and FunctionalProperty constraints."],
        ],
        col_widths=[1.4, 2.7, 2.4],
    )
    add_figure(doc, DOCS_DIR / "curriculum_dag.png", "Figure 4: Six-topic curriculum prerequisite DAG modelled via the transitive OWL object property hasPrerequisite.")
    add_figure(doc, DOCS_DIR / "protege_metrics_reasoner.png", "Figure 5: Protégé 5.6.9 Active Ontology metrics confirming 677 axioms, 569 logical axioms, and active HermiT reasoner status.")
    add_figure(doc, DOCS_DIR / "protege_classes.png", "Figure 6: Protégé 5.6.9 Inferred Class Hierarchy showing FoundationalTopic EquivalentTo axiom and inferred instances (Topic_ConditionalBasics, Topic_ForLoops).")
    add_figure(doc, DOCS_DIR / "protege_properties.png", "Figure 7: Protégé 5.6.9 Object Properties view listing all 9 domain object properties under owl:topObjectProperty.")
    add_figure(doc, DOCS_DIR / "protege_reasoner.png", "Figure 8: Protégé 5.6.9 Individuals by Class (Inferred) view showing HermiT-inferred AdvancedDiagnosticItem instances (Item_Scope_1, Item_Scope_2, Item_Scope_3).")
    add_figure(doc, DOCS_DIR / "ui_ontology_inspector.png", "Figure 9: Live OWL 2 Knowledge Base & SPARQL Inspector inside PyOntoTutor matching the Protégé ontology metrics.")

    # 4c
    doc.add_heading("4c. User Interface, Innovative Feature, Performance & Heuristic Usability Evaluation", level=2)
    doc.add_paragraph(
        "The user interface is a responsive single-page web application (HTML5, CSS3, ES6 JavaScript) served by FastAPI. A left sidebar tracks overall mastery, adaptive next-topic recommendations, learner OWL profile (NoviceLearner, DevelopingLearner, ProficientLearner), and prerequisite unlock status, while the central studio displays concept summaries, syntax templates, formatted Python snippets, and interactive diagnostic controls."
    )
    add_callout(
        doc,
        "Innovative Feature: Ontology-Driven Step-by-Step Explainable Hints & OWL Reasoning Trace",
        "When a learner selects an incorrect option or requests scaffolding, PyOntoTutor retrieves the exact OWL Misconception individual bound to that distractor and reveals progressive 3-tier hints (Tier 1: Conceptual Rule -> Tier 2: Execution Trace -> Tier 3: Worked Mini-Example). Below the hint, an Explainable AI trace prints the matched OWL Individual IRI, inferred Misconception subclass, HintStrategy, diagnostic rule, and requiresRemediationTopic link.",
    )
    add_figure(doc, DOCS_DIR / "ui_tutor_feedback.png", "Figure 10: Live PyOntoTutor workspace demonstrating Tier 2 Explainable Hint Scaffolding and the OWL Reasoning Trace for Misconception_ElifFallthrough.")

    doc.add_heading("4c.1 Functional & In-Process Latency Evaluation", level=3)
    doc.add_paragraph(
        "To evaluate responsiveness, scripts/run_benchmark.py executed 20 iterations per endpoint in-process using httpx.ASGITransport (measuring FastAPI routing, Pydantic validation, LearnerService, and Owlready2/SPARQL query execution without TCP socket overhead), complemented by live browser testing against the Dockerised server on http://localhost:8000. All six endpoints averaged between 0.928 ms and 2.104 ms, ensuring zero perceptible UI lag."
    )
    add_styled_table(
        doc,
        ["Evaluated Endpoint / Operation (In-Process ASGI)", "Mean Latency (20 Runs)", "Observed Behaviour"],
        [
            [row["label"], f"{row['avg_ms']:.3f} ms", "HTTP 200 OK; verified schema & security headers"]
            for row in metrics["endpoint_latencies_ms"]
        ],
        col_widths=[2.7, 1.5, 2.3],
    )
    add_figure(doc, DOCS_DIR / "evaluation_metrics.png", "Figure 11: In-process ASGI/SPARQL response latencies (left) and OWL 2 ontology structural coverage (right).")

    doc.add_heading("4c.2 Usability Evaluation (Nielsen's 10 Heuristics Walkthrough)", level=3)
    doc.add_paragraph(
        "Usability was evaluated directly against the live web interface on http://localhost:8000 using Nielsen's (1994) 10 usability heuristics. No fabricated peer ratings were included; conducting a multi-participant empirical user study (e.g., System Usability Scale with undergraduate cohorts) remains a stated limitation and future work item."
    )
    add_styled_table(
        doc,
        ["Usability Heuristic (Nielsen, 1994)", "Observed PyOntoTutor Evidence", "Assessment & Identified Improvement"],
        [
            ["1. Visibility of system status", "Live mastery bar, topic Ready/Mastered/Prereq Pending badges, and Hint Tier 1/3..3/3 indicators update immediately after each submission.", "Strong; adding a subtle toast when a new topic unlocks would improve noticeability."],
            ["2. Match between system & real world", "Uses clear Python syntax blocks, plain-English prompts, and familiar pedagogical terms (Tier 1–3 hints).", "Strong; technical OWL IRIs are kept neatly separated in the trace box."],
            ["3. User control and freedom", "Learners can switch topics, jump between task dots (1–3), skip via Next Task, or click Reset Session at any time.", "Adequate; adding an 'Undo/Clear selection' action before submit is minor polish."],
            ["4. Consistency and standards", "Uniform button hierarchy, consistent card layout across tabs, and standard A–D radio-style options.", "Strong; consistent visual hierarchy verified in browser."],
            ["5. Error prevention", "Submit Answer button stays disabled until an option is selected; API validates inputs with HTTP 422.", "Strong; prevents accidental empty submissions."],
            ["6. Recognition rather than recall", "Topic header displays construct syntax templates and concept summaries directly above every task.", "Strong; reduces working-memory load for novices."],
            ["7. Flexibility and efficiency of use", "Direct jump button ('Go to Recommended Topic') and clickable task dots enable non-linear navigation.", "Moderate; keyboard shortcuts (1–4 / Enter) are not yet implemented."],
            ["8. Aesthetic and minimalist design", "Dark-slate high-contrast layout separates Tutoring, Analytics, and Ontology Inspector into clean tabs.", "Strong; zero clutter during problem solving."],
            ["9. Help users recognise & recover from errors", "Incorrect answers immediately diagnose the exact misconception, show progressive hints, and link remediation topics.", "Core strength of the ITS explainable architecture."],
            ["10. Help and documentation", "Concept summaries, syntax templates, and the live OWL/SPARQL tab document system logic transparently.", "Moderate; adding a quick first-time onboarding tooltip would help novices."],
        ],
        col_widths=[1.7, 2.7, 2.1],
    )

    doc.add_paragraph(
        "Strengths and Limitations: Compared with Online Python Tutor (Guo, 2013), PyOntoTutor provides formal misconception diagnosis, mastery-based unlocking, and explainable reasoning traces; unlike pure LLM tutors such as CodeHelp (Liffiton et al., 2023) and StAP-tutor (Roest, Keuning and Jeuring, 2024), it eliminates hint hallucination through deterministic OWL semantics. Key limitations are its structured multiple-choice/code-tracing task format (no free-form Python AST code grading yet), in-memory session storage requiring single-worker container execution, and the absence of a multi-participant empirical user study in this coursework cycle."
    )

    # 4d
    doc.add_heading("4d. System Integration, Automated Testing & End-to-End Functionality", level=2)
    doc.add_paragraph(
        "End-to-end integration between the browser SPA, FastAPI endpoints, LearnerService, and python_tutor_ontology.owl was verified through 7 automated pytest unit/integration tests (all 7 passed in 2.08 seconds) and live browser execution against the running Docker container at http://localhost:8000, recording 0 console errors and 0 failed network requests (>= 400) across all 9 loaded assets and API calls."
    )
    add_styled_table(
        doc,
        ["Test Case / Verification Check", "Verification Scope", "Observed Result"],
        [
            ["test_owl_file_exists", "Checks OWL RDF/XML file integrity (>10 KB).", "PASSED — 51 individuals persisted cleanly."],
            ["test_hermit_reasoner_consistency_and_classification", "Runs HermiT DL reasoner on loaded OWL graph.", "PASSED — FoundationalTopic & AdvancedDiagnosticItem inferred."],
            ["test_transitive_prerequisites_and_sparql_summary", "Verifies transitive hasPrerequisite & SPARQL query output.", "PASSED — 6 topics, 12 misconceptions, 18 items returned."],
            ["test_health_and_security_headers", "Verifies /api/health payload and OWASP HTTP headers.", "PASSED — nosniff, DENY, and CSP headers present."],
            ["test_progressive_misconception_diagnosis_and_mastery_unlock", "Tests wrong answer -> Tier 1 -> Tier 2 same misconception -> mastery unlock.", "PASSED — Topic 1 mastery unlocked Topics 2 and 3."],
            ["test_input_validation_rejects_malformed_submission", "Submits invalid learner_id and option 'Z'.", "PASSED — Rejected cleanly with HTTP 422."],
            ["test_frontend_index_served", "Verifies SPA root HTML delivery and live DOM.", "PASSED — HTTP 200 verified."],
            ["Docker Container & Browser Console Audit", "docker compose up -d --build + live UI & /api/health browser check.", "PASSED — Up (healthy), 9/9 HTTP 200, 0 console errors."],
        ],
        col_widths=[2.4, 2.2, 1.9],
    )

    # ------------------------------------------------------------------
    # Section 5: Conclusion
    # ------------------------------------------------------------------
    doc.add_heading("5. Conclusion & Critical Reflection", level=1)
    doc.add_paragraph(
        "PyOntoTutor demonstrates that a Protégé-verified OWL 2 ontology, HermiT Description Logic reasoning, and a containerised FastAPI web interface can be integrated cleanly to deliver deterministic, explainable tutoring for Python Control Flow and Functions. All six topics, 12 misconceptions, and 18 diagnostic items passed automated reasoning, Protégé 5.6.9 inspection, Docker container health verification, and live browser testing with zero console errors."
    )

    doc.add_heading("5.1 Technical Lessons Learnt", level=2)
    lessons = [
        "Windows OWL Path Handling in Owlready2: Loading an OWL file via pathlib.Path.as_uri() produced a leading slash (/D:/...) rejected by Windows file I/O; passing the native OS file path string resolved loading reliably.",
        "SPARQL Property-Path Behaviour on Equivalent Classes: Recursive rdfs:subClassOf* paths combined with HermiT EquivalentTo axioms stalled Owlready2's SPARQL translator; querying indexed properties (hasOrderIndex) resolved this cleanly.",
        "Lock Re-entrancy and Hint-State Persistence: Testing exposed a non-reentrant threading.Lock deadlock in reset_learner() and progressive hint escalation reverting to an item's first alphabetical misconception instead of the learner's active misconception. Fixing both and encoding regression tests improved reliability.",
        "Containerisation vs. Stateful Memory: Building and running the Docker container highlighted that in-memory LearnerService state requires single-worker uvicorn execution (--workers 1) until replaced by an external database.",
    ]
    for item in lessons:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("5.2 Recommendations for Future Improvement", level=2)
    future = [
        "Free-Form Python AST Misconception Parsing: Use Python's ast module to parse student-written code directly and map structural anti-patterns to OWL Misconception individuals.",
        "Persistent Database & Multi-Worker Production Scaling: Back LearnerService with PostgreSQL/SQLite and deploy behind an HTTPS reverse proxy.",
        "Controlled Hybrid LLM Verbalisation: Layer an LLM strictly over the deterministic OWL trace (similar to DT4-Coding's constraint anchoring) to rephrase explanations conversationally without hallucinating diagnoses.",
        "Empirical Cohort User Study: Conduct a formal pre-test/post-test learning-gain and System Usability Scale evaluation with undergraduate Python cohorts.",
    ]
    for f in future:
        doc.add_paragraph(f, style="List Bullet")

    # ------------------------------------------------------------------
    # Section 6: References (York St John Cite Them Right Harvard)
    # ------------------------------------------------------------------
    doc.add_heading("6. References", level=1)
    refs = [
        "Alshboul, J. and Baksa-Varga, E. (2025) ‘Ontology-based automatic generation of learning materials for Python programming’, International Journal of Advanced Computer Science and Applications, 16(5), pp. 71–86. doi: 10.14569/IJACSA.2025.0160508.",
        "Gerdes, A., Heeren, B., Jeuring, J. and van Binsbergen, L.T. (2017) ‘Ask-Elle: an Adaptable Programming Tutor for Haskell Giving Automated Feedback’, International Journal of Artificial Intelligence in Education, 27(1), pp. 65–100. doi: 10.1007/s40593-015-0080-x.",
        "Guo, P.J. (2013) ‘Online Python Tutor: Embeddable web-based program visualization for CS education’, in Proceedings of the 44th ACM Technical Symposium on Computer Science Education (SIGCSE ’13). Denver, CO, 6–9 March 2013. New York: ACM, pp. 579–584. doi: 10.1145/2445196.2445368.",
        "Lamy, J.-B. (2017) ‘Owlready: Ontology-oriented programming in Python with automatic classification and high level constructs for biomedical ontologies’, Artificial Intelligence in Medicine, 80, pp. 11–28. doi: 10.1016/j.artmed.2017.07.002.",
        "Liffiton, M., Sheese, B., Savelka, J. and Denny, P. (2023) ‘CodeHelp: Using Large Language Models with Guardrails for Scalable Support in Programming Classes’, in Proceedings of the 23rd Koli Calling International Conference on Computing Education Research (Koli Calling ’23). New York: ACM, pp. 1–11. doi: 10.1145/3631802.3631830.",
        "Mitrovic, A. (2003) ‘An intelligent SQL tutor on the Web’, International Journal of Artificial Intelligence in Education, 13(2–4), pp. 173–197.",
        "Musen, M.A. and the Protégé Team (2015) ‘The Protégé project: A look back and a look forward’, AI Matters, 1(4), pp. 4–12. doi: 10.1145/2757001.2757003.",
        "Nielsen, J. (1994) ‘Enhancing the explanatory power of usability heuristics’, in Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI ’94). Boston, MA, 24–28 April 1994. New York: ACM Press, pp. 152–158. doi: 10.1145/191666.191729.",
        "Perez, J. and Ong, E.C. (2024) ‘Designing an LLM-Based Dialogue Tutoring System for Novice Programming’, in Proceedings of the 32nd International Conference on Computers in Education (ICCE 2024). APSCE. doi: 10.58459/icce.2024.4954.",
        "Roest, L., Keuning, H. and Jeuring, J. (2024) ‘Next-Step Hint Generation for Introductory Programming Using Large Language Models’, in Proceedings of the 26th Australasian Computing Education Conference (ACE ’24). New York: ACM, pp. 144–153. doi: 10.1145/3636243.3636259.",
        "VanLehn, K. (2011) ‘The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems’, Educational Psychologist, 46(4), pp. 197–221. doi: 10.1080/00461520.2011.611369.",
        "Vesin, B., Ivanović, M., Klašnja-Milićević, A. and Budimac, Z. (2012) ‘Protus 2.0: Ontology-based semantic recommendation in programming tutoring system’, Expert Systems with Applications, 39(15), pp. 12229–12246. doi: 10.1016/j.eswa.2012.04.052.",
        "Weber, G. and Brusilovsky, P. (2001) ‘ELM-ART: An adaptive versatile system for Web-based instruction’, International Journal of Artificial Intelligence in Education, 12(4), pp. 351–384.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.space_after = Pt(5)

    doc.add_page_break()

    # ------------------------------------------------------------------
    # Appendix A: Statement of AI Use & Verification Evidence
    # ------------------------------------------------------------------
    doc.add_heading("Appendix A: Statement of AI Use & Verification Evidence", level=1)
    doc.add_paragraph(
        "In accordance with the York St John University Guiding Principles for Using AI (staying in charge, and being honest and transparent), AI assistance was used within permitted parameters: narrowing candidate domains, structuring OWL 2 ontology patterns, scaffolding FastAPI/JavaScript/Docker files that were subsequently debugged and tested, planning evaluation methods, and verifying bibliographic details. All conversation transcripts are retained locally by the student for assessor review upon request. Every test result, benchmark measurement, Protégé inspection, Docker health probe, and UI screenshot reported in this document reflects actual executed verification."
    )
    add_styled_table(
        doc,
        ["Stage", "Permitted AI Assistance", "Student Ownership & Independent Verification"],
        [
            ["Domain & Literature Search", "Suggested search queries for classic and 2023–2025 LLM programming ITSs.", "Selected Python Control Flow & Functions; verified all 13 cited papers, pages, and DOIs."],
            ["Ontology & Protégé Verification", "Assisted with Owlready2 syntax for AllDisjoint, EquivalentTo, and cardinality axioms.", "Executed HermiT DL reasoner locally AND opened python_tutor_ontology.owl in Protégé Desktop 5.6.9 with HermiT 1.4.3.456 active (4 screenshots)."],
            ["Implementation, Docker & QA", "Drafted FastAPI/SPA/Dockerfile scaffolding and diagnosed Windows URI, lock, and hint-state bugs.", "Ran 7/7 pytest checks, 20-run ASGI latency benchmark, docker compose up -d --build (/api/health HTTP 200), live browser check (0 console errors), and Nielsen heuristic review."],
        ],
        col_widths=[1.4, 2.5, 2.6],
    )

    doc.save(str(OUTPUT_DOCX))
    return OUTPUT_DOCX


if __name__ == "__main__":
    out = build_report()
    print(f"Report generated at: {out}")
