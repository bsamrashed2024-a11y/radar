"""Supplementary prototype school evaluator; canonical registry lives in radar.analytics.school_signals."""
from radar.schools.engine import (
    SCHOOL_CATALOGUE, SchoolEvaluation, SchoolInputError,
    evaluate_school, evaluate_school_catalogue,
)

__all__ = [
    "SCHOOL_CATALOGUE", "SchoolEvaluation", "SchoolInputError",
    "evaluate_school", "evaluate_school_catalogue",
]
