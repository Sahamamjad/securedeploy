"""Basic repository hygiene signals (static file presence only)."""

from pathlib import Path
from typing import Any


def run_repo_risk_scan(repo_path: Path) -> list[dict[str, Any]]:
    """Flag common risky committed artifacts."""
    findings: list[dict[str, Any]] = []

    env_files = list(repo_path.rglob(".env")) + list(repo_path.rglob(".env.*"))
    # Exclude .env.example style files
    for ef in env_files:
        if not ef.is_file():
            continue
        name = ef.name.lower()
        if "example" in name or "sample" in name:
            continue
        rel = str(ef.relative_to(repo_path)).replace("\\", "/")
        findings.append(
            {
                "tool": "RepoRisk",
                "severity": "HIGH",
                "title": "Environment file present in repository",
                "description": f"File {rel} may contain secrets if committed.",
                "file_path": rel,
                "line_number": None,
                "recommendation": "Remove secrets from VCS; use .gitignore and secret scanning in CI.",
            }
        )
        break

    for pattern in ("id_rsa", "id_dsa", "credentials.json", "serviceAccount.json"):
        for p in repo_path.rglob(pattern):
            if p.is_file():
                rel = str(p.relative_to(repo_path)).replace("\\", "/")
                findings.append(
                    {
                        "tool": "RepoRisk",
                        "severity": "CRITICAL",
                        "title": "Sensitive filename in repository",
                        "description": f"Found {rel} — verify it is not a real credential file.",
                        "file_path": rel,
                        "line_number": None,
                        "recommendation": "Never commit keys or cloud credentials; rotate if exposed.",
                    }
                )

    return findings
