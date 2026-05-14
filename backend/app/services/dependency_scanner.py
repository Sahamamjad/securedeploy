"""
Dependency risk checks for Python projects.

Uses pip-audit when available; otherwise performs requirements.txt hygiene checks.
"""

import json
import re
import subprocess
from pathlib import Path
from typing import Any


def _parse_requirements_lines(content: str) -> list[str]:
    lines = []
    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        lines.append(s)
    return lines


def _basic_requirements_checks(repo_path: Path, findings: list[dict[str, Any]]) -> None:
    req = repo_path / "requirements.txt"
    py_files = list(repo_path.rglob("*.py"))
    if py_files and not req.is_file():
        findings.append(
            {
                "tool": "DependencyScanner",
                "severity": "MEDIUM",
                "title": "Missing requirements.txt",
                "description": "Python files were found but no requirements.txt at repository root.",
                "file_path": "",
                "line_number": None,
                "recommendation": "Pin dependencies in requirements.txt or pyproject.toml for reproducible builds.",
            }
        )
        return

    if not req.is_file():
        return

    try:
        text = req.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return

    lines = _parse_requirements_lines(text)
    if not lines:
        findings.append(
            {
                "tool": "DependencyScanner",
                "severity": "LOW",
                "title": "Empty requirements.txt",
                "description": "requirements.txt exists but contains no dependency pins.",
                "file_path": "requirements.txt",
                "line_number": None,
                "recommendation": "Declare dependencies with pinned versions.",
            }
        )
        return

    unpinned_reported = False
    wildcard_reported = False
    for i, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "==" in stripped or "@" in stripped or stripped.startswith("-r "):
            continue
        if "*" in stripped or stripped.endswith("latest"):
            if not wildcard_reported:
                wildcard_reported = True
                findings.append(
                    {
                        "tool": "DependencyScanner",
                        "severity": "MEDIUM",
                        "title": "Wildcard or floating dependency",
                        "description": "One or more lines use wildcards or non-specific versions.",
                        "file_path": "requirements.txt",
                        "line_number": i,
                        "recommendation": "Pin exact versions (==) or use a lock file.",
                    }
                )
        elif not unpinned_reported:
            unpinned_reported = True
            findings.append(
                {
                    "tool": "DependencyScanner",
                    "severity": "LOW",
                    "title": "Unpinned dependencies",
                    "description": "Some dependencies may not use strict pins (==).",
                    "file_path": "requirements.txt",
                    "line_number": i,
                    "recommendation": "Pin versions to reduce supply-chain drift.",
                }
            )

    # Suspicious package names (illustrative — extend as needed).
    suspicious = re.compile(r"(?i)(requests[s]?-fake|malicious|evil)[-_]?pkg")
    for line in lines:
        if suspicious.search(line):
            findings.append(
                {
                    "tool": "DependencyScanner",
                    "severity": "HIGH",
                    "title": "Suspicious package name pattern",
                    "description": "A dependency name matches a suspicious pattern (typosquatting check).",
                    "file_path": "requirements.txt",
                    "line_number": None,
                    "recommendation": "Verify package provenance on PyPI and use dependency review.",
                }
            )


def _run_pip_audit(repo_path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    req = repo_path / "requirements.txt"
    if not req.is_file():
        return out

    cmd = ["pip-audit", "-r", str(req), "--format", "json"]
    try:
        proc = subprocess.run(
            cmd,
            shell=False,
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(repo_path),
        )
    except FileNotFoundError:
        return []

    if proc.returncode not in (0, 1):
        return []

    try:
        data = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        return []

    for vuln in data if isinstance(data, list) else []:
        dep = vuln.get("dependency") or {}
        name = dep.get("name") or "dependency"
        vulns = vuln.get("vulns") or []
        for v in vulns:
            vid = v.get("id") or "CVE"
            desc = v.get("description") or "Known vulnerability reported by pip-audit."
            out.append(
                {
                    "tool": "pip-audit",
                    "severity": "HIGH",
                    "title": f"Vulnerable dependency: {name} ({vid})",
                    "description": desc[:500],
                    "file_path": "requirements.txt",
                    "line_number": None,
                    "recommendation": "Upgrade the dependency to a patched version.",
                }
            )
    return out


def run_dependency_scan(repo_path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    _basic_requirements_checks(repo_path, findings)
    findings.extend(_run_pip_audit(repo_path))
    return findings
