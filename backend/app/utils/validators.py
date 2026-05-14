"""
GitHub URL validation before clone.

Security:
- Reject non-HTTPS schemes (no git:// or http://).
- Restrict host to github.com to avoid open redirect / unexpected clone targets.
- Reject user:pass@host style URLs to reduce credential phishing / log leakage risk.
- Validate owner/repo path segments with a conservative charset to limit parser confusion.
"""

from __future__ import annotations

import re
from urllib.parse import urlparse

_ALLOWED_HOSTS = frozenset({"github.com", "www.github.com"})
_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


def validate_github_repo_url(url: str) -> tuple[bool, str | None]:
    """
    Return (True, None) when url is a clone-safe https://github.com/owner/repo URL.

    Subpaths (e.g. /tree/main) are rejected so the backend always clones the repository root.
    """
    raw = (url or "").strip()
    if not raw:
        return False, "Repository URL is required."

    parsed = urlparse(raw)
    if parsed.scheme.lower() != "https":
        return False, "Only HTTPS GitHub URLs are supported."

    netloc = (parsed.netloc or "").lower()
    if "@" in netloc:
        return False, "URLs with embedded credentials are not allowed."
    if parsed.username is not None or parsed.password is not None:
        return False, "URLs with embedded credentials are not allowed."

    hostname = netloc.split(":")[0]
    if hostname not in _ALLOWED_HOSTS:
        return False, "Only github.com repositories are supported."

    path = (parsed.path or "").strip("/")
    if not path:
        return False, "Invalid repository path."

    parts = [p for p in path.split("/") if p]
    if len(parts) != 2:
        return False, "Use a repository URL like https://github.com/owner/repository (no extra path segments)."

    owner, repo = parts[0], parts[1]
    if not _SEGMENT_RE.match(owner) or not _SEGMENT_RE.match(repo):
        return False, "Repository owner or name contains invalid characters."

    if parsed.query or parsed.fragment:
        return False, "Remove query parameters and fragments from the repository URL."

    return True, None


def repo_name_from_url(url: str) -> str:
    """Return owner/repo for display; caller must validate URL first."""
    parsed = urlparse(url.strip())
    parts = [p for p in (parsed.path or "").strip("/").split("/") if p]
    if len(parts) >= 2:
        return f"{parts[0]}/{parts[1]}"
    return (parsed.path or "").strip("/") or "unknown"
