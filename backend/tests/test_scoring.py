"""Scoring service unit tests."""

from app.services.scoring_service import calculate_security_score


def test_perfect_score_when_no_findings():
    assert calculate_security_score(0, 0, 0, 0) == 100


def test_critical_deduction():
    # One critical: 100 - 25 = 75
    assert calculate_security_score(1, 0, 0, 0) == 75


def test_mixed_severities_and_floor():
    # critical 1 (-25), high 1 (-15), medium 1 (-8), low 1 (-3) => 49
    assert calculate_security_score(1, 1, 1, 1) == 49


def test_score_floors_at_zero():
    assert calculate_security_score(10, 10, 10, 10) == 0
