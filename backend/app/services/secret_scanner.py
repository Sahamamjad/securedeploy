"""
Secret detection: prefer Gitleaks; fallback to conservative regex scanning.

Matched values are never returned raw — only masked previews (e.g. abcd********wxyz).
"""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any


def mask_secret(value: str, prefix_len: int = 4, suffix_len: int = 4) -> str:
    """Mask a sensitive string for safe display."""
    v = value.strip()
    if len(v) <= prefix_len + suffix_len:
        return "*" * min(max(len(v), 8), 12)
    stars = max(8, len(v) - prefix_len - suffix_len)
    return f"{v[:prefix_len]}{'*' * stars}{v[-suffix_len:]}"


def redact_embedded_credentials(text: str) -> str:
    """
    Best-effort redaction of quoted assignment values in free-form text (e.g. Bandit snippets).
    Does not attempt to execute or interpret code — regex only.
    """

    def _sub(m: re.Match) -> str:
        key, val = m.group(1), m.group(2)
        return f'{key}="{mask_secret(val)}"'

    t = re.sub(
        r'(?i)(password|passwd|pwd|api[_-]?key|secret|token|access_token)\s*=\s*["\']([^"\']{4,})["\']',
        _sub,
        text,
    )
    return t


# Fallback patterns — conservative; reduce false positives vs exhaustive scanning.
_FALLBACK_PATTERNS: list[tuple[str, str, str]] = [
    (
        "AWS Access Key",
        r"(?<![A-Za-z0-9])(AKIA[0-9A-Z]{16})(?![A-Za-z0-9])",
        "Rotate credentials and store secrets in a vault or CI secrets manager.",
    ),
    (
        "Private key block",
        r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "Never commit private keys; use secrets management and rotate exposed keys.",
    ),
    (
        "Password assignment",
        r"(?i)(password|passwd|pwd)\s*=\s*['\"]([^'\"]{8,})['\"]",
        "Avoid hardcoded passwords; use environment variables or a secrets manager.",
    ),
    (
        "API key assignment",
        r"(?i)(api[_-]?key|apikey)\s*[:=]\s*['\"]([A-Za-z0-9_\-]{12,})['\"]",
        "Remove API keys from source; use environment variables or vault references.",
    ),
    (
        "Token assignment",
        r"(?i)(token|access_token|bearer)\s*[:=]\s*['\"]([A-Za-z0-9_\-\.]{16,})['\"]",
        "Do not commit tokens; load them from secure configuration at runtime.",
    ),
    (
        "Generic secret assignment",
        r"(?i)(secret)\s*[:=]\s*['\"]([^'\"]{12,})['\"]",
        "Avoid embedding secrets in code; externalize to secure storage.",
    ),
]


_TEXT_EXTENSIONS = {
    ".py",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".env",
    ".txt",
    ".md",
    ".sh",
    ".Dockerfile",
}
_MAX_FILE_BYTES = 512 * 1024


def _should_scan_file(path: Path) -> bool:
    if path.suffix.lower() in _TEXT_EXTENSIONS:
        return True
    name = path.name.lower()
    return name in ("dockerfile", ".env", "makefile")


def _regex_scan_repo(repo_path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    seen: set[tuple[str, int, str]] = set()

    for file_path in repo_path.rglob("*"):
        if not file_path.is_file() or not _should_scan_file(file_path):
            continue
        try:
            if file_path.stat().st_size > _MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        lines = content.splitlines()
        rel = str(file_path.relative_to(repo_path)).replace("\\", "/")

        for title, pattern, rec in _FALLBACK_PATTERNS:
            for idx, line in enumerate(lines, start=1):
                for m in re.finditer(pattern, line):
                    masked = mask_secret(m.group(0))
                    key = (rel, idx, title)
                    if key in seen:
                        continue
                    seen.add(key)
                    findings.append(
                        {
                            "tool": "SecretScanner",
                            "severity": "HIGH" if "Private key" in title or "AWS" in title else "MEDIUM",
                            "title": title,
                            "description": f"Possible secret pattern matched (masked): {masked}",
                            "file_path": rel,
                            "line_number": idx,
                            "recommendation": rec,
                        }
                    )
    return findings


def _parse_gitleaks_report_json(raw: str) -> list[dict[str, Any]]:
    """Normalize Gitleaks JSON (array or wrapper object) into row dicts."""
    data = json.loads(raw)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("findings", "scans", "Secrets", "secrets"):
            inner = data.get(key)
            if isinstance(inner, list):
                return inner
    return []


def _gitleaks_row_to_finding(row: dict[str, Any]) -> dict[str, Any]:
    """Build a finding with no raw secret material in any text field."""
    secret = str(row.get("Secret") or row.get("secret") or "")
    match = str(row.get("Match") or row.get("match") or "")
    line_content = str(row.get("Line") or row.get("line") or "")

    masked_secret = mask_secret(secret) if secret else "(redacted)"
    masked_match = mask_secret(match) if match else ""
    masked_line = redact_embedded_credentials(line_content) if line_content else ""

    parts = [f"Secret-like material detected (masked): {masked_secret}"]
    if masked_match:
        parts.append(f"Match (masked): {masked_match}")
    if masked_line:
        parts.append(f"Line (masked): {masked_line}")

    return {
        "tool": "Gitleaks",
        "severity": "HIGH",
        "title": str(row.get("RuleID") or row.get("rule") or row.get("Description") or "Potential secret"),
        "description": " ".join(parts),
        "file_path": str(row.get("File") or row.get("file") or ""),
        "line_number": row.get("StartLine") or row.get("startLine") or row.get("lineNumber") or row.get("line"),
        "recommendation": "Remove secrets from history; rotate credentials; use secret scanning in CI.",
    }


def run_gitleaks(repo_path: Path) -> list[dict[str, Any]] | None:
    """
    Return findings when gitleaks runs successfully.
    None means gitleaks is missing or output was unusable — caller should fall back to regex.
    """
    fd, report_path = tempfile.mkstemp(prefix="gitleaks_", suffix=".json")
    os.close(fd)
    try:
        cmd = [
            "gitleaks",
            "detect",
            "--source",
            str(repo_path),
            "--report-path",
            report_path,
            "--report-format",
            "json",
        ]
        try:
            proc = subprocess.run(
                cmd,
                shell=False,
                capture_output=True,
                text=True,
                timeout=120,
            )
        except FileNotFoundError:
            return None
        except subprocess.TimeoutExpired:
            return None

        try:
            report_text = Path(report_path).read_text(encoding="utf-8", errors="ignore").strip()
        except OSError:
            return None

        if not report_text:
            if proc.returncode == 0:
                return []
            return None

        try:
            rows = _parse_gitleaks_report_json(report_text)
        except json.JSONDecodeError:
            return None

        return [_gitleaks_row_to_finding(r) for r in rows if isinstance(r, dict)]
    finally:
        try:
            os.unlink(report_path)
        except OSError:
            pass


def run_secret_scan(repo_path: Path) -> list[dict[str, Any]]:
    """Try Gitleaks first; fall back to regex scanner if unavailable or inconclusive."""
    gl = run_gitleaks(repo_path)
    if gl is not None:
        return gl
    return _regex_scan_repo(repo_path)
