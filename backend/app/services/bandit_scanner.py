"""
Bandit static analysis for Python — subprocess only; never executes application code.

If Bandit is missing or fails, returns an informational LOW finding or empty list.
"""

import json
import subprocess
from pathlib import Path
from typing import Any


def _bandit_severity_to_app(item: dict) -> str:
    """Map Bandit issue_severity to HIGH/MEDIUM/LOW (Bandit does not emit CRITICAL)."""
    sev = (item.get("issue_severity") or "").upper()
    if sev == "HIGH":
        return "HIGH"
    if sev == "MEDIUM":
        return "MEDIUM"
    return "LOW"


def run_bandit(repo_path: Path) -> list[dict[str, Any]]:
    """Run `bandit -r repo -f json` and convert to unified finding dicts."""
    findings: list[dict[str, Any]] = []

    cmd = ["bandit", "-r", str(repo_path), "-f", "json", "-q"]
    try:
        proc = subprocess.run(
            cmd,
            shell=False,
            capture_output=True,
            text=True,
            timeout=180,
        )
    except FileNotFoundError:
        return [
            {
                "tool": "Bandit",
                "severity": "LOW",
                "title": "Bandit not installed",
                "description": "Bandit is not available in this environment; Python static analysis was skipped.",
                "file_path": "",
                "line_number": None,
                "recommendation": "Install Bandit in the backend environment for Python SAST.",
            }
        ]
    except subprocess.TimeoutExpired:
        return [
            {
                "tool": "Bandit",
                "severity": "LOW",
                "title": "Bandit scan timed out",
                "description": "The Bandit scan exceeded its time limit.",
                "file_path": "",
                "line_number": None,
                "recommendation": "Try scanning a smaller repository or increase timeouts.",
            }
        ]

    if proc.returncode not in (0, 1):  # 1 = issues found in bandit
        return [
            {
                "tool": "Bandit",
                "severity": "LOW",
                "title": "Bandit scan did not complete",
                "description": (proc.stderr or proc.stdout or "Unknown error")[:300],
                "file_path": "",
                "line_number": None,
                "recommendation": "Verify Bandit configuration and repository contents.",
            }
        ]

    try:
        data = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        return findings

    for item in data.get("results") or []:
        sev = _bandit_severity_to_app(item)
        findings.append(
            {
                "tool": "Bandit",
                "severity": sev,
                "title": item.get("test_name") or "Bandit finding",
                "description": (item.get("issue_text") or "").strip() or "Security-related pattern detected.",
                "file_path": item.get("filename") or "",
                "line_number": item.get("line_number"),
                "recommendation": "Review the flagged code and follow secure coding guidelines for this issue type.",
            }
        )

    return findings
