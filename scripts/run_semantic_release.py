"""Run python-semantic-release with SHA-256 repository compatibility."""

from __future__ import annotations

from importlib import import_module
import re

_COMMIT_SHA_PATTERN = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def validate_commit_sha(value: object) -> str:
    """Validate a SHA-1 or SHA-256 Git object identifier.

    Args:
        value: Candidate Git object identifier.

    Returns:
        The validated object identifier.

    Raises:
        TypeError: If the value is not a string.
        ValueError: If the value is not a 40- or 64-character hexadecimal SHA.
    """
    if not isinstance(value, str):
        raise TypeError("output 'commit_sha' should be a string")

    if _COMMIT_SHA_PATTERN.fullmatch(value) is None:
        raise ValueError(
            "output 'commit_sha' should be a valid 40- or 64-hex-character SHA"
        )

    return value


def _set_commit_sha(instance: object, value: str) -> None:
    """Set a validated commit SHA on a semantic-release output object."""
    setattr(instance, "_commit_sha", validate_commit_sha(value))


def install_commit_sha_compatibility() -> None:
    """Allow semantic-release GitHub outputs to contain SHA-256 object IDs."""
    output_module = import_module("semantic_release.cli.github_actions_output")
    output_type = getattr(output_module, "VersionGitHubActionsOutput")

    commit_sha_property = output_type.commit_sha
    if not isinstance(commit_sha_property, property):
        raise RuntimeError("semantic-release commit_sha output is not a property")

    setattr(output_type, "commit_sha", commit_sha_property.setter(_set_commit_sha))


def main() -> None:
    """Patch semantic-release's SHA validator and invoke its CLI."""
    install_commit_sha_compatibility()

    release_module = import_module("semantic_release.__main__")
    semantic_release_main = getattr(release_module, "main")

    semantic_release_main()


if __name__ == "__main__":
    main()
