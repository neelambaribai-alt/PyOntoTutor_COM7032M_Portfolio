# PyOntoTutor — COM7032M Ontology-Driven Python Intelligent Tutoring System

An Intelligent Tutoring System (ITS) for **Python Control Flow & Functions** built with a **Protégé-compatible OWL 2 ontology** (`owlready2` + **HermiT** DL reasoner), a **FastAPI** web backend with OWASP security headers, and an interactive web interface featuring **Ontology-Driven Step-by-Step Explainable Hints & Personalised Misconception Feedback**.

## Project Structure
- `ontology/build_ontology.py` — Builds and HermiT-verifies the OWL 2 ontology.
- `ontology/python_tutor_ontology.owl` — Protégé-compatible OWL/RDF-XML knowledge base (32 classes, 9 object properties, 16 data properties, 51 individuals, 6 topics, 12 misconceptions, 18 diagnostic items).
- `app/ontology_engine.py` — Loads the OWL file via `owlready2`, runs SPARQL queries, diagnoses misconceptions, and constructs 3-tier explainable hints & reasoning traces.
- `app/learner_service.py` — Tracks learner mastery, adaptive topic unlocking (`hasPrerequisite`), learner classification, and progressive hint state.
- `app/main.py` — FastAPI REST API + static SPA server with OWASP security headers and Pydantic input validation.
- `app/static/` — Interactive Tutoring Studio, Mastery Analytics, and Live OWL/SPARQL Inspector UI.
- `tests/` — Automated unit and end-to-end integration tests (`pytest`).
- `scripts/` — Report chart generator, latency benchmark script, and Word report generator.
- `COM7032M_ITS_Report.docx` — Complete portfolio report formatted with York St John Harvard referencing.

## Running Locally
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Then open `http://127.0.0.1:8000` in your browser.

## Running with Docker (Single-Instance Container)
```powershell
docker compose up --build
```

## Running Tests & Rebuilding Ontology
```powershell
.\.venv\Scripts\python.exe ontology\build_ontology.py
.\.venv\Scripts\python.exe -m pytest -v
```
