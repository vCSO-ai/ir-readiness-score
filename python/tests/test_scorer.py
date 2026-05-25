"""Tests for ir-readiness-score Python package."""

import pytest

from ir_readiness_score import (
    estimate_response_time,
    generate_priorities,
    get_assessment_checklist,
    readiness_grade,
    score_readiness,
)
from ir_readiness_score.checklist import CHECKLIST, PHASES, PHASE_LABELS


# ── Helpers ──────────────────────────────────────────────────────────────

def _all_ids():
    return [item["id"] for item in CHECKLIST]


def _make_responses(score):
    """Create a responses dict where every item gets the same score."""
    return {item_id: score for item_id in _all_ids()}


# ── get_assessment_checklist ─────────────────────────────────────────────

class TestGetAssessmentChecklist:
    def test_returns_six_phases(self):
        checklist = get_assessment_checklist()
        assert len(checklist) == 6

    def test_phase_order_matches_nist(self):
        checklist = get_assessment_checklist()
        phases = [p["phase"] for p in checklist]
        assert phases == PHASES

    def test_total_items_is_28(self):
        checklist = get_assessment_checklist()
        total = sum(len(p["items"]) for p in checklist)
        assert total == 28

    def test_each_item_has_required_fields(self):
        checklist = get_assessment_checklist()
        for phase_group in checklist:
            assert "phase" in phase_group
            assert "label" in phase_group
            assert "items" in phase_group
            for item in phase_group["items"]:
                assert "id" in item
                assert "title" in item
                assert "description" in item
                assert "scoring" in item
                assert set(item["scoring"].keys()) == {0, 1, 2, 3}

    def test_phase_labels_are_human_readable(self):
        checklist = get_assessment_checklist()
        labels = [p["label"] for p in checklist]
        assert "Preparation" in labels
        assert "Detection & Analysis" in labels
        assert "Lessons Learned" in labels


# ── readiness_grade ──────────────────────────────────────────────────────

class TestReadinessGrade:
    def test_grade_a(self):
        assert readiness_grade(90) == "A"
        assert readiness_grade(95) == "A"
        assert readiness_grade(100) == "A"

    def test_grade_b(self):
        assert readiness_grade(80) == "B"
        assert readiness_grade(89) == "B"
        assert readiness_grade(89.9) == "B"

    def test_grade_c(self):
        assert readiness_grade(70) == "C"
        assert readiness_grade(79) == "C"

    def test_grade_d(self):
        assert readiness_grade(60) == "D"
        assert readiness_grade(69) == "D"

    def test_grade_f(self):
        assert readiness_grade(0) == "F"
        assert readiness_grade(59) == "F"
        assert readiness_grade(59.9) == "F"


# ── score_readiness ──────────────────────────────────────────────────────

class TestScoreReadiness:
    def test_perfect_score(self):
        result = score_readiness(_make_responses(3))
        assert result["overall_score"] == 100.0
        assert result["grade"] == "A"
        for score in result["phase_scores"].values():
            assert score == 100.0

    def test_zero_score(self):
        result = score_readiness(_make_responses(0))
        assert result["overall_score"] == 0.0
        assert result["grade"] == "F"
        for score in result["phase_scores"].values():
            assert score == 0.0

    def test_partial_scores(self):
        responses = _make_responses(1)
        result = score_readiness(responses)
        expected = round((1 / 3) * 100, 1)
        assert result["overall_score"] == expected
        assert result["grade"] == "F"

    def test_half_scores(self):
        """Score 2 on all items => 66.7% => grade D."""
        result = score_readiness(_make_responses(2))
        expected = round((2 / 3) * 100, 1)
        assert result["overall_score"] == expected
        assert result["grade"] == "D"

    def test_empty_responses_treated_as_zero(self):
        result = score_readiness({})
        assert result["overall_score"] == 0.0
        assert result["grade"] == "F"

    def test_partial_responses(self):
        """Only answering some items; unanswered default to 0."""
        responses = {"prep-01": 3, "prep-02": 3}
        result = score_readiness(responses)
        assert result["overall_score"] > 0
        assert result["overall_score"] < 100

    def test_invalid_item_id_raises(self):
        with pytest.raises(ValueError, match="Unknown checklist item"):
            score_readiness({"fake-item": 2})

    def test_invalid_score_value_raises(self):
        with pytest.raises(ValueError, match="must be 0-3"):
            score_readiness({"prep-01": 5})

    def test_negative_score_raises(self):
        with pytest.raises(ValueError, match="must be 0-3"):
            score_readiness({"prep-01": -1})

    def test_phase_scores_keys(self):
        result = score_readiness(_make_responses(2))
        assert set(result["phase_scores"].keys()) == set(PHASES)

    def test_mixed_scores_across_phases(self):
        """High prep, low everything else."""
        responses = {}
        for item in CHECKLIST:
            if item["phase"] == "preparation":
                responses[item["id"]] = 3
            else:
                responses[item["id"]] = 0
        result = score_readiness(responses)
        assert result["phase_scores"]["preparation"] == 100.0
        assert result["phase_scores"]["detection_and_analysis"] == 0.0
        assert 0 < result["overall_score"] < 100


# ── generate_priorities ──────────────────────────────────────────────────

class TestGeneratePriorities:
    def test_perfect_score_no_priorities(self):
        priorities = generate_priorities(_make_responses(3))
        assert len(priorities) == 0

    def test_zero_score_returns_all_items(self):
        priorities = generate_priorities(_make_responses(0))
        assert len(priorities) == 28

    def test_priorities_have_required_fields(self):
        priorities = generate_priorities(_make_responses(1))
        for p in priorities:
            assert "id" in p
            assert "title" in p
            assert "phase" in p
            assert "phase_label" in p
            assert "current_score" in p
            assert "gap" in p
            assert "effort_days" in p
            assert "impact" in p
            assert "recommendation" in p

    def test_high_impact_items_come_first(self):
        priorities = generate_priorities(_make_responses(0))
        # First item should be high impact
        assert priorities[0]["impact"] == "high"
        # Find first medium — all before it should be high
        first_medium = None
        for i, p in enumerate(priorities):
            if p["impact"] == "medium":
                first_medium = i
                break
        if first_medium is not None:
            for i in range(first_medium):
                assert priorities[i]["impact"] == "high"

    def test_partial_responses_only_gaps(self):
        responses = _make_responses(3)
        responses["prep-01"] = 1  # create one gap
        priorities = generate_priorities(responses)
        assert len(priorities) == 1
        assert priorities[0]["id"] == "prep-01"
        assert priorities[0]["gap"] == 2

    def test_effort_days_are_positive(self):
        for p in generate_priorities(_make_responses(0)):
            assert p["effort_days"] > 0

    def test_recommendation_contains_next_step(self):
        priorities = generate_priorities({"prep-01": 0})
        prep_priority = [p for p in priorities if p["id"] == "prep-01"][0]
        assert "Next step" in prep_priority["recommendation"]


# ── estimate_response_time ───────────────────────────────────────────────

class TestEstimateResponseTime:
    def test_excellent_band(self):
        result = estimate_response_time(95)
        assert result["mttc_hours"] == 24
        assert result["readiness_band"] == "Excellent"

    def test_strong_band(self):
        result = estimate_response_time(85)
        assert result["mttc_hours"] == 48
        assert result["readiness_band"] == "Strong"

    def test_moderate_band(self):
        result = estimate_response_time(75)
        assert result["mttc_hours"] == 96
        assert result["readiness_band"] == "Moderate"

    def test_weak_band(self):
        result = estimate_response_time(65)
        assert result["mttc_hours"] == 168
        assert result["readiness_band"] == "Weak"

    def test_critical_band(self):
        result = estimate_response_time(30)
        assert result["mttc_hours"] == 336
        assert result["readiness_band"] == "Critical"

    def test_zero_score(self):
        result = estimate_response_time(0)
        assert result["mttc_hours"] == 336
        assert result["readiness_band"] == "Critical"

    def test_perfect_score(self):
        result = estimate_response_time(100)
        assert result["mttc_hours"] == 24
        assert result["readiness_band"] == "Excellent"

    def test_mttc_days_calculated(self):
        result = estimate_response_time(95)
        assert result["mttc_days"] == 1.0

    def test_benchmark_comparison_present(self):
        result = estimate_response_time(85)
        assert "benchmark_comparison" in result
        assert len(result["benchmark_comparison"]) > 0

    def test_clamping_above_100(self):
        result = estimate_response_time(150)
        assert result["readiness_band"] == "Excellent"

    def test_clamping_below_0(self):
        result = estimate_response_time(-10)
        assert result["readiness_band"] == "Critical"

    def test_boundary_90(self):
        result = estimate_response_time(90)
        assert result["readiness_band"] == "Excellent"

    def test_boundary_89(self):
        result = estimate_response_time(89)
        assert result["readiness_band"] == "Strong"


# ── Integration ──────────────────────────────────────────────────────────

class TestIntegration:
    def test_full_workflow(self):
        """Score -> priorities -> MTTC estimate."""
        responses = {item["id"]: 2 for item in CHECKLIST}
        # Set a few to 0 to create gaps
        responses["prep-01"] = 0
        responses["detect-01"] = 1
        responses["contain-01"] = 0

        result = score_readiness(responses)
        assert 0 < result["overall_score"] < 100

        priorities = generate_priorities(responses)
        assert len(priorities) > 0
        # The gap items should appear
        gap_ids = {p["id"] for p in priorities}
        assert "prep-01" in gap_ids
        assert "detect-01" in gap_ids
        assert "contain-01" in gap_ids

        mttc = estimate_response_time(result["overall_score"])
        assert mttc["mttc_hours"] > 0
