"""Secret masking and fallback detection tests."""

import tempfile
from pathlib import Path

from app.services.secret_scanner import _regex_scan_repo, mask_secret


def test_mask_secret_short():
    assert mask_secret("short").startswith("*")
    assert len(mask_secret("short")) >= 8


def test_mask_secret_masks_middle():
    masked = mask_secret("abcdefghijklmnopqrstuvwxyz")
    assert masked.startswith("abcd")
    assert masked.endswith("wxyz")
    assert "*" in masked


def test_regex_detects_fake_api_key_line():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "config.txt").write_text(
            'api_key = "abcdefghijklmnopqrstuvwxyz123"\n', encoding="utf-8"
        )
        findings = _regex_scan_repo(root)
        assert len(findings) >= 1
        assert any("API" in f["title"] or "api" in f["title"].lower() for f in findings)
