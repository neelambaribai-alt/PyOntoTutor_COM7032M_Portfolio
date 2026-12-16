"""Learner state, mastery scoring, progressive hints, and adaptive ontology pathway logic."""

from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock
from typing import Any

from app.ontology_engine import OntologyEngine


@dataclass
class LearnerState:
    learner_id: str
    item_attempts: dict[str, int] = field(default_factory=dict)
    item_solved: dict[str, bool] = field(default_factory=dict)
    hint_tiers: dict[str, int] = field(default_factory=dict)
    last_misconception: dict[str, str] = field(default_factory=dict)
    misconception_counts: dict[str, int] = field(default_factory=dict)
    history: list[dict[str, Any]] = field(default_factory=list)


class LearnerService:
    """Thread-safe learner modeling & adaptive tutoring engine backed by the OWL ontology."""

    def __init__(self, engine: OntologyEngine) -> None:
        self.engine = engine
        self._lock = Lock()
        self._learners: dict[str, LearnerState] = {}

    def _get_or_create(self, learner_id: str) -> LearnerState:
        if learner_id not in self._learners:
            self._learners[learner_id] = LearnerState(learner_id=learner_id)
        return self._learners[learner_id]

    def reset_learner(self, learner_id: str) -> dict[str, Any]:
        with self._lock:
            state = LearnerState(learner_id=learner_id)
            self._learners[learner_id] = state
            return self._build_dashboard(state)

    def evaluate_submission(
        self, learner_id: str, item_id: str, selected_option: str
    ) -> dict[str, Any]:
        raw_item = self.engine.get_item_raw(item_id)
        if not raw_item:
            raise KeyError(f"Assessment item '{item_id}' does not exist.")

        option_map = {o["id"]: o for o in raw_item["options"]}
        if selected_option not in option_map:
            raise ValueError(
                f"Invalid option '{selected_option}'. Valid options: {list(option_map.keys())}"
            )

        with self._lock:
            state = self._get_or_create(learner_id)
            attempts = state.item_attempts.get(item_id, 0) + 1
            state.item_attempts[item_id] = attempts

            is_correct = selected_option == raw_item["expected_answer"]
            chosen = option_map[selected_option]

            if is_correct:
                state.item_solved[item_id] = True
                state.hint_tiers[item_id] = 0
                feedback_payload: dict[str, Any] = {
                    "correct": True,
                    "item_id": item_id,
                    "topic_id": raw_item["topic_id"],
                    "attempts": attempts,
                    "explanation": raw_item["correct_explanation"],
                    "misconception": None,
                    "reasoning_trace": [
                        f"AssessmentItem <{raw_item['iri']}> validated against expected answer '{raw_item['expected_answer']}'.",
                        f"Mastery credit recorded for Topic '{raw_item['topic_title']}'.",
                    ],
                }
            else:
                state.item_solved.setdefault(item_id, False)
                next_tier = min(3, state.hint_tiers.get(item_id, 0) + 1)
                state.hint_tiers[item_id] = next_tier

                misc_id = chosen.get("misconception_id")
                if not misc_id and raw_item["misconception_ids"]:
                    misc_id = raw_item["misconception_ids"][0]

                diagnosis = None
                if misc_id:
                    state.last_misconception[item_id] = misc_id
                    state.misconception_counts[misc_id] = (
                        state.misconception_counts.get(misc_id, 0) + 1
                    )
                    diagnosis = self.engine.diagnose_misconception(
                        misc_id, hint_tier=next_tier
                    )

                feedback_payload = {
                    "correct": False,
                    "item_id": item_id,
                    "topic_id": raw_item["topic_id"],
                    "attempts": attempts,
                    "explanation": None,
                    "misconception": diagnosis,
                    "reasoning_trace": (
                        diagnosis["reasoning_trace"]
                        if diagnosis
                        else ["Incorrect option selected; consult topic summary."]
                    ),
                }

            state.history.append(
                {
                    "item_id": item_id,
                    "topic_id": raw_item["topic_id"],
                    "selected_option": selected_option,
                    "correct": is_correct,
                    "misconception_id": (
                        None if is_correct else chosen.get("misconception_id")
                    ),
                }
            )
            feedback_payload["dashboard"] = self._build_dashboard(state)
            return feedback_payload

    def request_next_hint(self, learner_id: str, item_id: str) -> dict[str, Any]:
        """Allow the learner to escalate to the next progressive ontology hint tier."""
        raw_item = self.engine.get_item_raw(item_id)
        if not raw_item:
            raise KeyError(f"Assessment item '{item_id}' does not exist.")

        with self._lock:
            state = self._get_or_create(learner_id)
            next_tier = min(3, state.hint_tiers.get(item_id, 0) + 1)
            state.hint_tiers[item_id] = next_tier
            misc_id = state.last_misconception.get(item_id) or (
                raw_item["misconception_ids"][0]
                if raw_item["misconception_ids"]
                else None
            )
            diagnosis = (
                self.engine.diagnose_misconception(misc_id, hint_tier=next_tier)
                if misc_id
                else None
            )
            return {
                "item_id": item_id,
                "hint_tier": next_tier,
                "diagnosis": diagnosis,
            }

    def get_dashboard(self, learner_id: str) -> dict[str, Any]:
        with self._lock:
            state = self._get_or_create(learner_id)
            return self._build_dashboard(state)

    def _build_dashboard(self, state: LearnerState) -> dict[str, Any]:
        topics = self.engine.get_topics()
        topic_progress: list[dict[str, Any]] = []
        mastered_ids: set[str] = set()

        for topic in topics:
            t_items = self.engine.get_items(topic["id"])
            total = len(t_items)
            solved = sum(1 for it in t_items if state.item_solved.get(it["id"], False))
            # Penalty-adjusted mastery reflects hint/retry effort cleanly
            weighted_sum = 0.0
            for it in t_items:
                if state.item_solved.get(it["id"], False):
                    extra_tries = max(0, state.item_attempts.get(it["id"], 1) - 1)
                    weighted_sum += max(0.55, 1.0 - 0.15 * extra_tries)
            mastery = round(weighted_sum / total, 2) if total else 0.0
            is_mastered = mastery >= topic["mastery_threshold"] and solved == total
            if is_mastered:
                mastered_ids.add(topic["id"])

            topic_progress.append(
                {
                    "topic_id": topic["id"],
                    "title": topic["title"],
                    "difficulty": topic["difficulty"],
                    "order_index": topic["order_index"],
                    "solved_items": solved,
                    "total_items": total,
                    "mastery_score": mastery,
                    "mastery_threshold": topic["mastery_threshold"],
                    "mastered": is_mastered,
                    "prerequisites": topic["prerequisites"],
                    "unlocked": all(p in mastered_ids for p in topic["prerequisites"]),
                }
            )

        # Recommend next topic using ontology prerequisite satisfaction + lowest mastery
        recommended_topic = None
        recommendation_reason = ""
        for tp in topic_progress:
            if not tp["mastered"] and tp["unlocked"]:
                recommended_topic = tp
                recommendation_reason = (
                    f"Prerequisites satisfied ({', '.join(tp['prerequisites']) or 'None'}) "
                    f"and current mastery ({int(tp['mastery_score']*100)}%) is below target ({int(tp['mastery_threshold']*100)}%)."
                )
                break

        if not recommended_topic and topic_progress:
            # Check if any unmastered topic remains, or learner mastered all
            unmastered = [tp for tp in topic_progress if not tp["mastered"]]
            if unmastered:
                recommended_topic = unmastered[0]
                recommendation_reason = "Continue progressing through remaining curriculum topics."
            else:
                recommended_topic = topic_progress[-1]
                recommendation_reason = "All 6 Python Control Flow & Functions topics mastered!"

        overall_mastery = (
            round(
                sum(tp["mastery_score"] for tp in topic_progress) / len(topic_progress),
                2,
            )
            if topic_progress
            else 0.0
        )

        # Classify learner level and pathway aligned with OWL ontology classes
        total_mistakes = sum(state.misconception_counts.values())
        if overall_mastery >= 0.75:
            learner_level = "ProficientLearner"
            pathway = "AcceleratedPathway"
        elif overall_mastery >= 0.35 or len(state.history) >= 3:
            learner_level = "DevelopingLearner"
            pathway = (
                "RemedialPathway"
                if total_mistakes >= 3 and overall_mastery < 0.4
                else "StandardPathway"
            )
        else:
            learner_level = "NoviceLearner"
            pathway = "StandardPathway"

        top_misconceptions = []
        for mid, count in sorted(
            state.misconception_counts.items(), key=lambda kv: kv[1], reverse=True
        ):
            diag = self.engine.diagnose_misconception(mid, hint_tier=1)
            if diag:
                top_misconceptions.append(
                    {
                        "id": mid,
                        "title": diag["title"],
                        "count": count,
                        "owl_classes": diag["owl_classes"],
                        "remediation_topics": diag["remediation_topics"],
                    }
                )

        return {
            "learner_id": state.learner_id,
            "learner_owl_class": learner_level,
            "recommended_pathway": pathway,
            "overall_mastery": overall_mastery,
            "total_attempts": len(state.history),
            "solved_count": sum(1 for v in state.item_solved.values() if v),
            "total_items": len(self.engine.get_items()),
            "topic_progress": topic_progress,
            "recommended_next": {
                "topic_id": recommended_topic["topic_id"] if recommended_topic else None,
                "title": recommended_topic["title"] if recommended_topic else None,
                "reason": recommendation_reason,
            },
            "misconceptions_observed": top_misconceptions,
        }
