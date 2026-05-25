"""
ir-readiness-score — NIST SP 800-61 Incident Response Readiness Scorer.

Scores incident response preparedness across the 6 NIST phases and
provides prioritized remediation guidance.
"""

from .scorer import (
    estimate_response_time,
    generate_priorities,
    get_assessment_checklist,
    readiness_grade,
    score_readiness,
)

__all__ = [
    "score_readiness",
    "get_assessment_checklist",
    "readiness_grade",
    "generate_priorities",
    "estimate_response_time",
]

__version__ = "1.0.0"
