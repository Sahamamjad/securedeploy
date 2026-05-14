"""Compute security score from severity counts."""

from typing import Mapping


# Deductions per finding by severity — tuned for portfolio demo (starts at 100, floor 0).
_DEDUCTIONS: Mapping[str, int] = {
    "CRITICAL": 25,
    "HIGH": 15,
    "MEDIUM": 8,
    "LOW": 3,
}


def calculate_security_score(
    critical: int,
    high: int,
    medium: int,
    low: int,
) -> int:
    """Score from 100 minus weighted deductions; minimum 0."""
    total = (
        critical * _DEDUCTIONS["CRITICAL"]
        + high * _DEDUCTIONS["HIGH"]
        + medium * _DEDUCTIONS["MEDIUM"]
        + low * _DEDUCTIONS["LOW"]
    )
    return max(0, 100 - total)
