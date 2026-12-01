"""
Definition of all utils.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from pydantic import SecretStr
from pydantic_core import to_jsonable_python


def custom_encoder(obj: Any) -> Any:
    """Encode a Pydantic value for ``json.dumps``.

    Args:
        obj: Pydantic or Python value to encode.

    Returns:
        A JSON-compatible representation of the value.
    """
    if isinstance(obj, SecretStr):
        return obj.get_secret_value()
    return to_jsonable_python(obj)


def quote_path_segment(value: str) -> str:
    """Percent-encode one user-controlled URL path segment.

    Args:
        value: Unencoded path segment.

    Returns:
        The encoded segment, including escaped slash characters.
    """
    return quote(value, safe="")


def quote_artifact_path(value: str) -> str:
    """Percent-encode an artifact path while preserving its separators.

    Args:
        value: Unencoded repository-relative artifact path.

    Returns:
        The encoded path without leading separators.
    """
    return quote(value.lstrip("/"), safe="/")
