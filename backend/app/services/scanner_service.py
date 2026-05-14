"""
Orchestrate static scanners on a cloned repository.

Never executes code from the repository — external tools only analyze files.
"""

from pathlib import Path
from typing import Any

from app.services import bandit_scanner, dependency_scanner, dockerfile_scanner, repo_risk_scanner
from app.services.secret_scanner import run_secret_scan
from app.services.scoring_service import calculate_security_score
from app.utils.file_utils import has_python_files


def _normalize_severity(sev: str) -> str:
    s = (sev or "LOW").upper()
    if s in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        return s
    return "LOW"


def _count_severities(findings: list[dict[str, Any]]) -> tuple[int, int, int, int]:
    c = h = m = l = 0
    for f in findings:
        s = _normalize_severity(f.get("severity", "LOW"))
        if s == "CRITICAL":
            c += 1
        elif s == "HIGH":
            h += 1
        elif s == "MEDIUM":
            m += 1
        else:
            l += 1
    return c, h, m, l


def run_all_scanners(repo_path: Path) -> dict[str, Any]:
    """Run configured scanners and return findings + aggregated counts + score."""
    findings: list[dict[str, Any]] = []

    findings.extend(repo_risk_scanner.run_repo_risk_scan(repo_path))
    findings.extend(run_secret_scan(repo_path))
    findings.extend(dependency_scanner.run_dependency_scan(repo_path))
    findings.extend(dockerfile_scanner.run_dockerfile_scan(repo_path))

    if has_python_files(repo_path):
        findings.extend(bandit_scanner.run_bandit(repo_path))

    critical, high, medium, low = _count_severities(findings)
    score = calculate_security_score(critical, high, medium, low)

    return {
        "findings": findings,
        "critical_count": critical,
        "high_count": high,
        "medium_count": medium,
        "low_count": low,
        "total_findings": len(findings),
        "security_score": score,
    }
