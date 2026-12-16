"""Generates high-resolution figures and charts for the COM7032M Word report."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def make_gantt_chart() -> Path:
    tasks = [
        ("6. Final Report & Portfolio Zip QA", 5, 1.2, "#6366f1", "Completed"),
        ("5. Nielsen Heuristic Usability Review", 4, 1.2, "#10b981", "Completed"),
        ("4. Docker Build & Browser Console Check", 3, 1.2, "#0ea5e9", "Completed"),
        ("3. Protégé 5.6.9 & HermiT Verification", 2, 1.2, "#8b5cf6", "Completed"),
        ("2. OWL 2, FastAPI, UI & 7 Pytest Checks", 1, 1.5, "#3b82f6", "Completed"),
        ("1. Scoping & Literature Review (9 ITSs)", 0, 1.2, "#f59e0b", "Completed"),
    ]

    fig, ax = plt.subplots(figsize=(9.5, 4.3), dpi=200)
    for idx, (label, start, dur, color, status_txt) in enumerate(tasks):
        ax.barh(idx, dur, left=start, height=0.55, color=color, edgecolor="#1e293b", alpha=0.92)
        ax.text(start + dur + 0.12, idx, status_txt, ha="left", va="center", color="#0f172a", fontsize=8.5, fontweight="bold")

    ax.set_yticks(range(len(tasks)))
    ax.set_yticklabels([t[0] for t in tasks], fontsize=9.2, fontweight="bold")
    ax.set_xlabel("Executed Work Breakdown Stages (Completed 1 December 2026; Deadline 17 Dec 2026)", fontsize=9.2, fontweight="bold")
    ax.set_title("COM7032M Individual Execution & Verification Sequence (All Stages Completed)", fontsize=10.8, fontweight="bold", pad=12)
    ax.set_xlim(0, 7.3)
    ax.set_xticks(range(0, 7))
    ax.set_xticklabels([f"Stage {i+1}" for i in range(7)], fontsize=8.5)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    out = DOCS_DIR / "gantt_chart.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    return out


def make_architecture_diagram() -> Path:
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=200)
    ax.set_xlim(0, 10.8)
    ax.set_ylim(0.4, 6.0)
    ax.axis("off")

    boxes = [
        (0.3, 3.7, 2.7, 1.5, "#0ea5e9", "Presentation Layer\n(HTML5 / CSS3 / JS)", "Interactive Tutor UI\n3-Tier Hint & Trace Panel\nMastery & OWL Explorer"),
        (4.0, 3.7, 2.8, 1.5, "#6366f1", "Application & Security API\n(FastAPI + Pydantic)", "OWASP Security Headers\nInput Regex Validation\nREST Endpoints (/api/*)"),
        (7.8, 3.7, 2.7, 1.5, "#10b981", "Pedagogical Engine\n(LearnerService)", "Adaptive Mastery Scoring\nPrerequisite Unlocking\nPathway Classification"),
        (1.8, 0.9, 3.0, 1.5, "#8b5cf6", "Semantic Reasoning Layer\n(Owlready2 + HermiT)", "SPARQL Graph Queries\nMisconception Diagnosis\nExplainable Trace Builder"),
        (6.0, 0.9, 3.1, 1.5, "#f59e0b", "Knowledge Base (OWL 2)\n(python_tutor_ontology.owl)", "Protégé-Verified RDF/XML\n6 Topics, 12 Misconceptions\n18 Diagnostic Items & Axioms"),
    ]

    for x, y, w, h, color, title, body in boxes:
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12", facecolor=color, edgecolor="#0f172a", alpha=0.92)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.38, title, ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
        ax.text(x + w / 2, y + 0.48, body, ha="center", va="center", color="#f8fafc", fontsize=7.6)

    arrows = [
        ((3.12, 4.45), (3.88, 4.45), "JSON / HTTP", (0, 0.22)),
        ((6.92, 4.45), (7.68, 4.45), "State", (0, 0.22)),
        ((5.0, 3.58), (3.6, 2.52), "Query", (-0.35, 0.05)),
        ((8.7, 3.58), (4.8, 2.52), "Diagnose", (0.35, 0.05)),
        ((4.92, 1.65), (5.88, 1.65), "RDF / OWL", (0, 0.22)),
    ]
    for (x1, y1), (x2, y2), lbl, (dx, dy) in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="<->", color="#1e293b", lw=1.6))
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, lbl, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#334155")

    ax.set_title("PyOntoTutor System Architecture & Ontology Integration Flow", fontsize=11.5, fontweight="bold", pad=8)
    plt.tight_layout()
    out = DOCS_DIR / "system_architecture.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    return out


def make_curriculum_dag() -> Path:
    fig, ax = plt.subplots(figsize=(10.6, 4.8), dpi=200)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    nodes = {
        "T1": (1.45, 2.7, "#10b981", "Topic 1: Conditional Basics\n(Beginner · FoundationalTopic)"),
        "T2": (4.55, 4.3, "#0ea5e9", "Topic 2: Nested Conditionals\n(Intermediate)"),
        "T3": (4.55, 1.3, "#10b981", "Topic 3: For Loops & range()\n(Beginner · FoundationalTopic)"),
        "T4": (7.45, 2.7, "#0ea5e9", "Topic 4: While, break & continue\n(Intermediate)"),
        "T5": (7.45, 0.9, "#0ea5e9", "Topic 5: Functions & return\n(Intermediate)"),
        "T6": (10.05, 1.8, "#8b5cf6", "Topic 6: Scope & Recursion\n(Advanced)"),
    }

    half_w, half_h = 1.18, 0.48
    for key, (x, y, col, label) in nodes.items():
        box = mpatches.FancyBboxPatch((x - half_w, y - half_h), half_w * 2, half_h * 2, boxstyle="round,pad=0.08", facecolor=col, edgecolor="#0f172a")
        ax.add_patch(box)
        ax.text(x, y, label, ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")

    edges = [
        ("T1", "T2"),
        ("T1", "T3"),
        ("T3", "T4"),
        ("T3", "T5"),
        ("T4", "T6"),
        ("T5", "T6"),
    ]
    for src, dst in edges:
        x1, y1 = nodes[src][0] + half_w + 0.08, nodes[src][1]
        x2, y2 = nodes[dst][0] - half_w - 0.08, nodes[dst][1]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#334155", lw=1.7))

    ax.set_title("Curriculum Prerequisite Graph (Transitive OWL Property: hasPrerequisite)", fontsize=11.5, fontweight="bold", pad=8)
    plt.tight_layout()
    out = DOCS_DIR / "curriculum_dag.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    return out


def make_benchmark_chart(metrics_path: Path) -> Path:
    data = json.loads(metrics_path.read_text(encoding="utf-8"))
    endpoints = [e["label"] for e in data["endpoint_latencies_ms"]]
    latencies = [e["avg_ms"] for e in data["endpoint_latencies_ms"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.0), dpi=200)

    bars = ax1.barh(endpoints, latencies, color="#6366f1", edgecolor="#1e293b")
    ax1.set_xlabel("Average Response Latency (ms)", fontsize=9, fontweight="bold")
    ax1.set_title("Measured API & Ontology Query Latency", fontsize=10, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, val in zip(bars, latencies):
        ax1.text(val + 0.3, bar.get_y() + bar.get_height() / 2, f"{val:.2f} ms", va="center", fontsize=8)

    onto_labels = ["Classes", "Obj Props", "Data Props", "Topics", "Misconceptions", "Items"]
    onto_vals = [
        data["ontology_counts"]["classes"],
        data["ontology_counts"]["object_properties"],
        data["ontology_counts"]["data_properties"],
        data["ontology_counts"]["topics"],
        data["ontology_counts"]["misconceptions"],
        data["ontology_counts"]["items"],
    ]
    bars2 = ax2.bar(onto_labels, onto_vals, color="#0ea5e9", edgecolor="#1e293b")
    ax2.set_ylabel("Count in OWL Knowledge Base", fontsize=9, fontweight="bold")
    ax2.set_title("OWL 2 Ontology Structural Coverage", fontsize=10, fontweight="bold")
    ax2.tick_params(axis="x", rotation=20, labelsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, val in zip(bars2, onto_vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.4, str(val), ha="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    out = DOCS_DIR / "evaluation_metrics.png"
    fig.savefig(out)
    plt.close(fig)
    return out


if __name__ == "__main__":
    make_gantt_chart()
    make_architecture_diagram()
    make_curriculum_dag()
    metrics_file = DOCS_DIR / "benchmark_metrics.json"
    if metrics_file.exists():
        make_benchmark_chart(metrics_file)
    print("Charts generated in docs/")
