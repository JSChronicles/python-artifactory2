"""Tests for the semantic-release SHA-256 compatibility launcher."""

from __future__ import annotations

import pytest

from scripts.run_semantic_release import validate_commit_sha


@pytest.mark.parametrize("length", [40, 64])
def test_validate_commit_sha_accepts_git_object_formats(length: int) -> None:
    """Accept SHA-1 and SHA-256 object identifiers."""
    value = "a" * length

    assert validate_commit_sha(value) == value


@pytest.mark.parametrize("length", [39, 41, 63, 65])
def test_validate_commit_sha_rejects_invalid_lengths(length: int) -> None:
    """Reject hexadecimal identifiers with unsupported lengths."""
    with pytest.raises(ValueError, match="40- or 64-hex-character"):
        validate_commit_sha("a" * length)


def test_validate_commit_sha_rejects_non_hexadecimal_text() -> None:
    """Reject identifiers containing non-hexadecimal characters."""
    with pytest.raises(ValueError, match="40- or 64-hex-character"):
        validate_commit_sha("g" * 64)


def test_validate_commit_sha_rejects_non_string_values() -> None:
    """Reject non-string identifiers."""
    with pytest.raises(TypeError, match="should be a string"):
        validate_commit_sha(None)
