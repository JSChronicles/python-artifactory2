from __future__ import annotations

from requests import HTTPError, Response

from pyartifactory.exception import ArtifactoryError


def test_http_error_preserves_message_without_response() -> None:
    """Preserve useful request error context when no response exists."""
    error = HTTPError("connection failed")

    converted = ArtifactoryError.from_http_error(error)

    assert str(converted) == "connection failed"


def test_http_error_uses_fallback_without_response_or_message() -> None:
    """Provide an actionable fallback when an HTTP error has no context."""
    converted = ArtifactoryError.from_http_error(HTTPError())

    assert str(converted) == "Artifactory request failed without a response"


def test_http_error_bounds_response_detail() -> None:
    """Bound large server responses included in client exceptions."""
    response = Response()
    response.status_code = 502
    response.reason = "Bad Gateway"
    response._content = b"x" * 600
    error = HTTPError(response=response)

    converted = ArtifactoryError.from_http_error(error)

    message = str(converted)
    prefix = "Artifactory request failed with HTTP 502 Bad Gateway: "
    assert message.startswith(prefix)
    assert message.endswith("...")
    assert len(message.removeprefix(prefix).removesuffix("...")) == 500
