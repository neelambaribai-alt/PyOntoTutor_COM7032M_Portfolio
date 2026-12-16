"""Ontology engine bridging FastAPI with the OWL 2 ontology via Owlready2."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from owlready2 import World

DEFAULT_OWL_PATH = (
    Path(__file__).resolve().parent.parent / "ontology" / "python_tutor_ontology.owl"
)


class OntologyEngine:
    """Loads the OWL 2 ontology and provides semantic queries, reasoning, and hint lookup."""

    def __init__(self, owl_path: Path = DEFAULT_OWL_PATH) -> None:
        self.owl_path = Path(owl_path)
        if not self.owl_path.exists():
            raise FileNotFoundError(f"OWL ontology file not found: {self.owl_path}")

        # Isolated World prevents global state collisions across test runs
        self.world = World()
        self.onto = self.world.get_ontology(str(self.owl_path)).load()
        self._topics_cache = self._load_topics()
        self._items_cache = self._load_items()

    def _class_names(self, entity: Any) -> list[str]:
        """Return clean OWL class names (including reasoner-inferred classes) for an entity."""
        return sorted({cls.name for cls in entity.is_a if hasattr(cls, "name")})

    def _load_topics(self) -> list[dict[str, Any]]:
        """Query all ProgrammingTopic individuals sorted by curriculum order index."""
        topics: list[dict[str, Any]] = []
        for t in self.onto.ProgrammingTopic.instances():
            prereqs = sorted({p.name for p in t.hasPrerequisite})
            unlocks = sorted({u.name for u in t.isPrerequisiteOf})
            constructs = [
                {
                    "id": c.name,
                    "title": c.hasTitle or c.name,
                    "syntax_template": c.hasSyntaxTemplate or "",
                    "type": self._class_names(c),
                }
                for c in t.targetsConstruct
            ]
            topics.append(
                {
                    "id": t.name,
                    "iri": t.iri,
                    "title": t.hasTitle or t.name,
                    "description": t.hasDescription or "",
                    "concept_summary": t.hasConceptSummary or "",
                    "order_index": int(t.hasOrderIndex or 99),
                    "mastery_threshold": float(t.hasMasteryThreshold or 0.7),
                    "difficulty": t.hasDifficulty.hasTitle if t.hasDifficulty else "Beginner",
                    "owl_classes": self._class_names(t),
                    "prerequisites": prereqs,
                    "unlocks": unlocks,
                    "constructs": constructs,
                }
            )
        topics.sort(key=lambda x: x["order_index"])
        return topics

    def _load_items(self) -> list[dict[str, Any]]:
        """Load all AssessmentItem individuals linked to topics and misconceptions."""
        items: list[dict[str, Any]] = []
        for item in self.onto.AssessmentItem.instances():
            options = json.loads(item.hasOptionsJson) if item.hasOptionsJson else []
            items.append(
                {
                    "id": item.name,
                    "iri": item.iri,
                    "title": item.hasTitle or item.name,
                    "topic_id": item.coversTopic.name if item.coversTopic else "",
                    "topic_title": item.coversTopic.hasTitle if item.coversTopic else "",
                    "difficulty": (
                        item.hasDifficulty.hasTitle if item.hasDifficulty else "Beginner"
                    ),
                    "owl_classes": self._class_names(item),
                    "code_snippet": item.hasCodeSnippet or "",
                    "prompt": item.hasPromptText or "",
                    "expected_answer": item.hasExpectedAnswer or "",
                    "correct_explanation": item.hasCorrectExplanation or "",
                    "options": options,
                    "misconception_ids": sorted(
                        {m.name for m in item.diagnosesMisconception}
                    ),
                }
            )
        # Sort by topic order then item id for deterministic curriculum ordering
        topic_order = {t["id"]: t["order_index"] for t in self._topics_cache}
        items.sort(key=lambda x: (topic_order.get(x["topic_id"], 99), x["id"]))
        return items

    def get_topics(self) -> list[dict[str, Any]]:
        return list(self._topics_cache)

    def get_topic(self, topic_id: str) -> dict[str, Any] | None:
        return next((t for t in self._topics_cache if t["id"] == topic_id), None)

    def get_items(self, topic_id: str | None = None) -> list[dict[str, Any]]:
        if topic_id:
            return [i for i in self._items_cache if i["topic_id"] == topic_id]
        return list(self._items_cache)

    def get_item_public(self, item_id: str) -> dict[str, Any] | None:
        """Return an item without exposing the expected answer key to the client."""
        item = next((i for i in self._items_cache if i["id"] == item_id), None)
        if not item:
            return None
        return {
            "id": item["id"],
            "iri": item["iri"],
            "title": item["title"],
            "topic_id": item["topic_id"],
            "topic_title": item["topic_title"],
            "difficulty": item["difficulty"],
            "owl_classes": item["owl_classes"],
            "code_snippet": item["code_snippet"],
            "prompt": item["prompt"],
            "options": [{"id": o["id"], "text": o["text"]} for o in item["options"]],
            "misconception_ids": item["misconception_ids"],
        }

    def get_item_raw(self, item_id: str) -> dict[str, Any] | None:
        return next((i for i in self._items_cache if i["id"] == item_id), None)

    def diagnose_misconception(
        self, misconception_id: str, hint_tier: int = 1
    ) -> dict[str, Any] | None:
        """Retrieve OWL misconception metadata, progressive hint, and reasoning trace."""
        entity = self.onto[misconception_id]
        if entity is None:
            return None

        tier = max(1, min(3, hint_tier))
        steps = [
            entity.hasHintStep1 or "",
            entity.hasHintStep2 or "",
            entity.hasHintStep3 or "",
        ]
        strategies = [
            {
                "id": s.name,
                "title": s.hasTitle or s.name,
                "description": s.hasDescription or "",
                "owl_classes": self._class_names(s),
            }
            for s in entity.hasRecommendedHint
        ]
        remediation_topics = [
            {"id": rt.name, "title": rt.hasTitle or rt.name}
            for rt in entity.requiresRemediationTopic
        ]
        primary_topic = (
            {
                "id": entity.isMisconceptionOfTopic.name,
                "title": entity.isMisconceptionOfTopic.hasTitle,
            }
            if entity.isMisconceptionOfTopic
            else None
        )

        owl_classes = self._class_names(entity)
        reasoning_trace = [
            f"OWL Individual Matched: <{entity.iri}>",
            f"Classified As: {', '.join(owl_classes)}",
            f"Diagnostic Pattern: {entity.hasReasoningRule or entity.hasMisconceptionPattern}",
            "Pedagogical Strategy Selected: "
            + (", ".join(s["title"] for s in strategies) or "Scaffolded Hint"),
            "Remediation Link (requiresRemediationTopic): "
            + (", ".join(r["title"] for r in remediation_topics) or "Current Topic"),
        ]

        return {
            "id": entity.name,
            "iri": entity.iri,
            "title": entity.hasTitle or entity.name,
            "description": entity.hasDescription or "",
            "pattern": entity.hasMisconceptionPattern or "",
            "owl_classes": owl_classes,
            "primary_topic": primary_topic,
            "strategies": strategies,
            "remediation_topics": remediation_topics,
            "current_tier": tier,
            "current_hint": steps[tier - 1],
            "all_hints": steps[:tier],
            "has_more_hints": tier < 3,
            "reasoning_trace": reasoning_trace,
        }

    def run_sparql_summary(self) -> dict[str, Any]:
        """Execute SPARQL queries directly against the RDF/OWL graph for transparency."""
        topic_rows = list(
            self.world.sparql(
                """
                PREFIX its: <http://yorksj.ac.uk/com7032m/python-its-ontology.owl#>
                SELECT DISTINCT ?topic ?title WHERE {
                    ?topic its:hasOrderIndex ?idx .
                    ?topic its:hasTitle ?title .
                } ORDER BY ?idx
                """
            )
        )
        misconception_rows = list(
            self.world.sparql(
                """
                PREFIX its: <http://yorksj.ac.uk/com7032m/python-its-ontology.owl#>
                SELECT ?m ?title ?topic WHERE {
                    ?m its:hasMisconceptionPattern ?pattern .
                    ?m its:hasTitle ?title .
                    ?m its:isMisconceptionOfTopic ?topic .
                }
                """
            )
        )
        return {
            "ontology_iri": self.onto.base_iri,
            "owl_file": str(self.owl_path.name),
            "classes_count": len(list(self.onto.classes())),
            "object_properties_count": len(list(self.onto.object_properties())),
            "data_properties_count": len(list(self.onto.data_properties())),
            "individuals_count": len(list(self.onto.individuals())),
            "topics_count": len(self._topics_cache),
            "items_count": len(self._items_cache),
            "misconceptions_count": len(misconception_rows),
            "sparql_topics_sample": [
                {"id": row[0].name, "title": str(row[1])} for row in topic_rows
            ],
            "classes": sorted(c.name for c in self.onto.classes()),
            "object_properties": sorted(p.name for p in self.onto.object_properties()),
            "data_properties": sorted(p.name for p in self.onto.data_properties()),
            "misconceptions": [
                {
                    "id": row[0].name,
                    "title": str(row[1]),
                    "topic_id": row[2].name,
                    "owl_classes": self._class_names(row[0]),
                }
                for row in misconception_rows
            ],
        }
