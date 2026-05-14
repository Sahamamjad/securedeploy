"""
Static Dockerfile checks — pattern-based; does not build or run images.
"""

import re
from pathlib import Path
from typing import Any

from app.utils.file_utils import find_dockerfiles


def _check_content(path: Path, rel: str, content: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    lines = content.splitlines()

    has_user = any(re.match(r"^\s*USER\s+\S+", line, re.I) for line in lines)
    has_healthcheck = any(re.match(r"^\s*HEALTHCHECK\s", line, re.I) for line in lines)

    for i, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if re.match(r"^\s*USER\s+root\s*$", stripped, re.I):
            findings.append(
                {
                    "tool": "DockerfileScanner",
                    "severity": "HIGH",
                    "title": "Container runs as root",
                    "description": f"USER root detected: {stripped}",
                    "file_path": rel,
                    "line_number": i,
                    "recommendation": "Use a non-root USER for runtime.",
                }
            )

        if re.match(r"^\s*FROM\s+[^\s]+\s*$", stripped, re.I):
            m = re.match(r"^\s*FROM\s+(\S+)", stripped, re.I)
            if m:
                img = m.group(1).lower()
                if ":latest" in img or img.endswith(":latest"):
                    findings.append(
                        {
                            "tool": "DockerfileScanner",
                            "severity": "MEDIUM",
                            "title": "Floating base image tag",
                            "description": "FROM uses :latest which can introduce unexpected changes.",
                            "file_path": rel,
                            "line_number": i,
                            "recommendation": "Pin base images with digest or explicit version tags.",
                        }
                    )

        if re.search(r"COPY\s+\.\s+\.", stripped, re.I):
            findings.append(
                {
                    "tool": "DockerfileScanner",
                    "severity": "LOW",
                    "title": "Broad COPY . .",
                    "description": "Copying entire build context may include secrets or bloat.",
                    "file_path": rel,
                    "line_number": i,
                    "recommendation": "Use .dockerignore and copy specific paths.",
                }
            )

        m_expose = re.match(r"^\s*EXPOSE\s+(.+)", stripped, re.I)
        if m_expose:
            ports = m_expose.group(1)
            if re.search(r"\b22\b|\b3389\b|\b5432\b|\b6379\b", ports):
                findings.append(
                    {
                        "tool": "DockerfileScanner",
                        "severity": "MEDIUM",
                        "title": "Sensitive port exposed",
                        "description": f"EXPOSE includes potentially sensitive services: {ports}",
                        "file_path": rel,
                        "line_number": i,
                        "recommendation": "Expose only required ports; secure admin interfaces.",
                    }
                )

        if re.match(r"^\s*ENV\s+.*(PASSWORD|SECRET|TOKEN|API_KEY)", stripped, re.I):
            findings.append(
                {
                    "tool": "DockerfileScanner",
                    "severity": "HIGH",
                    "title": "Possible secret in ENV",
                    "description": "ENV line references secret-like variable names.",
                    "file_path": rel,
                    "line_number": i,
                    "recommendation": "Pass secrets at runtime via orchestrator secrets, not image ENV.",
                }
            )

    if not has_user:
        findings.append(
            {
                "tool": "DockerfileScanner",
                "severity": "MEDIUM",
                "title": "No USER instruction",
                "description": "Dockerfile does not set a non-root USER.",
                "file_path": rel,
                "line_number": None,
                "recommendation": "Add USER with a non-privileged uid.",
            }
        )

    if not has_healthcheck:
        findings.append(
            {
                "tool": "DockerfileScanner",
                "severity": "LOW",
                "title": "No HEALTHCHECK",
                "description": "No HEALTHCHECK defined for container orchestration probes.",
                "file_path": rel,
                "line_number": None,
                "recommendation": "Add HEALTHCHECK for production deployments.",
            }
        )

    return findings


def run_dockerfile_scan(repo_path: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    paths = find_dockerfiles(repo_path)
    if not paths:
        return [
            {
                "tool": "DockerfileScanner",
                "severity": "LOW",
                "title": "No Dockerfile found",
                "description": "No Dockerfile detected for image hardening review.",
                "file_path": "",
                "line_number": None,
                "recommendation": "If you containerize, add a Dockerfile and apply least privilege.",
            }
        ]

    for p in paths:
        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = str(p.relative_to(repo_path)).replace("\\", "/")
        results.extend(_check_content(p, rel, content))

    return results
