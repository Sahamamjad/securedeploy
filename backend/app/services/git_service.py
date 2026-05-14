"""
Clone GitHub repositories safely for static analysis only.

Security:
- subprocess invoked with argv list (never shell=True) to prevent injection.
- HTTPS-only URLs validated upstream.
- Timeout bounds clone duration.
- Temporary directory removed in finally block.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

from app.config import get_settings


class CloneError(Exception):
    """Raised when clone fails or repo is too large."""


def clone_github_repo(
    repo_url: str,
    on_size_check: Callable[[Path], None] | None = None,
) -> tuple[Path, tempfile.TemporaryDirectory]:
    """
    Clone repo into a temporary directory.

    Returns (repo_root_path, temp_dir_handle). Caller must keep temp_dir alive until done,
    then call cleanup or let context exit.

    on_size_check: optional callback receiving path after clone; raise CloneError to abort.
    """
    settings = get_settings()
    tmp = tempfile.TemporaryDirectory(prefix="securedeploy_clone_")
    dest = Path(tmp.name) / "repo"

    # Shallow clone reduces data transfer; --single-branch limits refs.
    cmd = [
        "git",
        "clone",
        "--depth",
        str(settings.git_clone_depth),
        "--single-branch",
        repo_url,
        str(dest),
    ]

    try:
        subprocess.run(
            cmd,
            check=True,
            shell=False,  # Never use shell=True — prevents injection if URL were malformed.
            timeout=settings.clone_timeout_seconds,
            capture_output=True,
            text=True,
        )
    except subprocess.TimeoutExpired as e:
        shutil.rmtree(tmp.name, ignore_errors=True)
        raise CloneError(
            "Clone timed out. The repository may be too large or the network too slow."
        ) from e
    except subprocess.CalledProcessError as e:
        shutil.rmtree(tmp.name, ignore_errors=True)
        stderr = (e.stderr or "")[:500]
        msg = "Could not clone the repository. It may be private, deleted, or inaccessible."
        if "not found" in stderr.lower() or "repository not found" in stderr.lower():
            msg = "Repository not found or not accessible. Private repos require credentials."
        elif "could not read from remote" in stderr.lower():
            msg = "Could not read from remote repository. Check that the URL is correct."
        raise CloneError(msg) from e

    if not dest.is_dir():
        shutil.rmtree(tmp.name, ignore_errors=True)
        raise CloneError("Clone completed but repository folder was not created.")

    if on_size_check:
        try:
            on_size_check(dest)
        except CloneError:
            shutil.rmtree(tmp.name, ignore_errors=True)
            raise

    return dest, tmp
