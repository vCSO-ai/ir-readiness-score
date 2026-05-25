"""
IR Readiness Scorer — scores incident response preparedness across the
6 NIST SP 800-61 phases.
"""

from .checklist import (
    CHECKLIST,
    MTTC_BENCHMARKS,
    PHASES,
    PHASE_LABELS,
    REMEDIATION_EFFORTS,
)


def get_assessment_checklist():
    """Return the 28 checklist items grouped by NIST phase.

    Returns:
        list[dict]: One entry per phase with keys ``phase``, ``label``,
        and ``items`` (list of checklist dicts).
    """
    grouped = {}
    for item in CHECKLIST:
        phase = item["phase"]
        if phase not in grouped:
            grouped[phase] = []
        grouped[phase].append(item)

    return [
        {
            "phase": phase,
            "label": PHASE_LABELS[phase],
            "items": grouped.get(phase, []),
        }
        for phase in PHASES
    ]


def readiness_grade(score):
    """Map a readiness percentage (0-100) to a letter grade.

    Args:
        score (int | float): Overall readiness percentage.

    Returns:
        str: Letter grade A/B/C/D/F.
    """
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def score_readiness(responses):
    """Score incident response readiness from phase responses.

    Args:
        responses (dict): Mapping of checklist item IDs to scores (0-3).
            Example: ``{"prep-01": 3, "prep-02": 2, ...}``

    Returns:
        dict: Contains ``phase_scores`` (per-phase percentage dict),
        ``overall_score`` (0-100 float), and ``grade`` (letter).

    Raises:
        ValueError: If a response references an unknown checklist item or
            uses a score outside 0-3.
    """
    valid_ids = {item["id"] for item in CHECKLIST}

    for item_id, score in responses.items():
        if item_id not in valid_ids:
            raise ValueError(f"Unknown checklist item: {item_id}")
        if not isinstance(score, (int, float)) or score < 0 or score > 3:
            raise ValueError(
                f"Score for {item_id} must be 0-3, got {score}"
            )

    # Group items by phase and compute per-phase scores
    phase_items = {}
    for item in CHECKLIST:
        phase = item["phase"]
        if phase not in phase_items:
            phase_items[phase] = []
        phase_items[phase].append(item["id"])

    phase_scores = {}
    total_earned = 0
    total_possible = 0

    for phase in PHASES:
        items = phase_items.get(phase, [])
        phase_possible = len(items) * 3  # max score per item is 3
        phase_earned = sum(responses.get(item_id, 0) for item_id in items)

        if phase_possible > 0:
            phase_scores[phase] = round(
                (phase_earned / phase_possible) * 100, 1
            )
        else:
            phase_scores[phase] = 0.0

        total_earned += phase_earned
        total_possible += phase_possible

    overall = round((total_earned / total_possible) * 100, 1) if total_possible > 0 else 0.0

    return {
        "phase_scores": phase_scores,
        "overall_score": overall,
        "grade": readiness_grade(overall),
    }


def generate_priorities(responses):
    """Identify gaps and return prioritized remediation actions.

    Items are prioritized by: high-impact items first, then by gap size
    (largest gap first), then by effort (quickest wins first).

    Args:
        responses (dict): Same format as ``score_readiness``.

    Returns:
        list[dict]: Prioritized list of remediation actions, each with
        ``id``, ``title``, ``phase``, ``phase_label``, ``current_score``,
        ``gap``, ``effort_days``, ``impact``, and ``recommendation``.
    """
    priorities = []
    item_lookup = {item["id"]: item for item in CHECKLIST}

    for item in CHECKLIST:
        item_id = item["id"]
        current = responses.get(item_id, 0)
        gap = 3 - current

        if gap <= 0:
            continue

        effort_info = REMEDIATION_EFFORTS.get(item_id, {"effort_days": 7, "impact": "medium"})

        # Generate recommendation based on current score
        next_level = current + 1
        recommendation = item["scoring"].get(next_level, item["scoring"].get(3, ""))

        priorities.append({
            "id": item_id,
            "title": item["title"],
            "phase": item["phase"],
            "phase_label": PHASE_LABELS[item["phase"]],
            "current_score": current,
            "gap": gap,
            "effort_days": effort_info["effort_days"],
            "impact": effort_info["impact"],
            "recommendation": f"Next step: {recommendation}",
        })

    # Sort: high impact first, then largest gap, then quickest effort
    impact_order = {"high": 0, "medium": 1, "low": 2}
    priorities.sort(key=lambda p: (
        impact_order.get(p["impact"], 1),
        -p["gap"],
        p["effort_days"],
    ))

    return priorities


def estimate_response_time(readiness_score):
    """Estimate mean time to contain (MTTC) based on readiness level.

    Uses industry benchmark data (IBM X-Force, Ponemon, SANS composites)
    mapped to readiness score bands.

    Args:
        readiness_score (int | float): Overall readiness percentage (0-100).

    Returns:
        dict: Contains ``mttc_hours``, ``mttc_days`` (rounded),
        ``readiness_band`` label, and ``benchmark_comparison`` text.
    """
    # Clamp to 0-100
    clamped = max(0, min(100, readiness_score))

    matched = MTTC_BENCHMARKS[-1]  # default to worst band
    for band in MTTC_BENCHMARKS:
        if band["min_score"] <= clamped <= band["max_score"]:
            matched = band
            break

    mttc_hours = matched["mttc_hours"]
    mttc_days = round(mttc_hours / 24, 1)

    # Industry average MTTC is ~73 days / ~1752 hours (IBM 2024 report for
    # breach containment). Organizations with tested IR plans and teams
    # average significantly lower.
    industry_avg_hours = 1752
    comparison = ""
    if mttc_hours < industry_avg_hours:
        pct_better = round(
            ((industry_avg_hours - mttc_hours) / industry_avg_hours) * 100
        )
        comparison = f"{pct_better}% faster than the industry average of {industry_avg_hours} hours"
    else:
        comparison = f"At or above the industry average of {industry_avg_hours} hours — significant improvement needed"

    return {
        "mttc_hours": mttc_hours,
        "mttc_days": mttc_days,
        "readiness_band": matched["label"],
        "benchmark_comparison": comparison,
    }
