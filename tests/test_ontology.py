"""Automated tests verifying OWL 2 ontology structure, HermiT reasoning, and SPARQL queries."""

from pathlib import Path

from owlready2 import sync_reasoner_hermit

from app.ontology_engine import OntologyEngine


def test_owl_file_exists():
    owl_path = Path(__file__).resolve().parent.parent / "ontology" / "python_tutor_ontology.owl"
    assert owl_path.exists()
    assert owl_path.stat().st_size > 10_000


def test_hermit_reasoner_consistency_and_classification():
    engine = OntologyEngine()
    with engine.onto:
        sync_reasoner_hermit(engine.world, infer_property_values=True)

    # Defined classes inferred by HermiT
    foundational = {t.name for t in engine.onto.FoundationalTopic.instances()}
    assert "Topic_ConditionalBasics" in foundational
    assert "Topic_ForLoops" in foundational
    assert "Topic_ScopeAndRecursion" not in foundational

    advanced_items = {i.name for i in engine.onto.AdvancedDiagnosticItem.instances()}
    assert {"Item_Scope_1", "Item_Scope_2", "Item_Scope_3"}.issubset(advanced_items)


def test_transitive_prerequisites_and_sparql_summary():
    engine = OntologyEngine()
    topics = {t["id"]: t for t in engine.get_topics()}
    assert len(topics) == 6
    # Transitive closure: ScopeAndRecursion depends on ConditionalBasics via ForLoops/WhileLoops
    assert "Topic_ConditionalBasics" in topics["Topic_ScopeAndRecursion"]["prerequisites"]

    summary = engine.run_sparql_summary()
    assert summary["topics_count"] == 6
    assert summary["items_count"] == 18
    assert summary["misconceptions_count"] == 12
    assert len(summary["sparql_topics_sample"]) == 6
