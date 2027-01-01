"""Versioned analytical school contracts (research-only until accepted)."""
from radar.schools.engine import (
    SCHOOL_CATALOGUE, SchoolEvaluation, SchoolInputError,
    evaluate_school, evaluate_school_catalogue,
)

__all__ = [
    "SCHOOL_CATALOGUE", "SchoolEvaluation", "SchoolInputError",
    "evaluate_school", "evaluate_school_catalogue",
]
