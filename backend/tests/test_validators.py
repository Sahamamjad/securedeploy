"""GitHub URL validation tests."""

import pytest

from app.utils.validators import repo_name_from_url, validate_github_repo_url


@pytest.mark.parametrize(
    "url,ok",
    [
        ("https://github.com/octocat/Hello-World", True),
        ("https://www.github.com/org/repo", True),
        ("http://github.com/org/repo", False),
        ("https://gitlab.com/org/repo", False),
        ("https://github.com/org", False),
        ("https://github.com/org/repo/tree/main", False),
        ("https://user:pass@github.com/org/repo", False),
        ("", False),
    ],
)
def test_validate_github_repo_url(url: str, ok: bool):
    valid, err = validate_github_repo_url(url)
    assert valid is ok
    if not ok:
        assert err


def test_repo_name_from_url():
    assert repo_name_from_url("https://github.com/acme/widget") == "acme/widget"
