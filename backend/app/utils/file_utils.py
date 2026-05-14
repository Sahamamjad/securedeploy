"""
Filesystem helpers for repository inspection.

Security:
- Walks the cloned tree read-only from callers' perspective (no execution).
- Used for size guards before expensive scans (mitigates disk exhaustion).
"""

from __future__ import annotations

from pathlib import Path


def directory_size_bytes(root: Path) -> int:
    """Sum file sizes under root (follows symlinks only as stat targets; does not execute them)."""
    total = 0
    for p in root.rglob("*"):
        try:
            if p.is_file():
                total += p.stat().st_size
        except OSError:
            continue
    return total


def has_python_files(root: Path) -> bool:
    """True if any .py file exists — used to skip Bandit when there is nothing to analyze."""
    for p in root.rglob("*.py"):
        try:
            if p.is_file():
                return True
        except OSError:
            continue
    return False


def find_dockerfiles(root: Path) -> list[Path]:
    """Return paths to Dockerfiles (Dockerfile or Dockerfile.*), skipping common dependency dirs."""
    skip = {"node_modules", ".venv", "venv", "__pycache__", ".git"}
    out: list[Path] = []
    for p in root.rglob("*"):
        try:
            if not p.is_file():
                continue
        except OSError:
            continue
        if skip.intersection(p.parts):
            continue
        name = p.name
        if name == "Dockerfile" or name.lower().startswith("dockerfile."):
            out.append(p)
    return sorted(out, key=lambda x: str(x).lower())
