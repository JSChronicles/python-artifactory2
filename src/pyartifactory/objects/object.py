"""
Definition of artifactory base object.
"""

from __future__ import annotations

from types import TracebackType
from typing import Any, Self

from requests import Response, Session

from pyartifactory.models import AuthModel


class ArtifactoryObject:
    """Base client for an Artifactory API namespace."""

    def __init__(self, artifactory: AuthModel, session: Session | None = None) -> None:
        """Initialize an Artifactory API namespace.

        Args:
            artifactory: Validated connection and authentication settings.
            session: Optional shared requests session. The caller retains ownership
                of an injected session.
        """
        self._artifactory = artifactory
        self._auth: tuple[str, str] | None = None

        if self._artifactory.auth is not None:
            self._auth = (self._artifactory.auth[0], self._artifactory.auth[1].get_secret_value())

        self._access_token = self._artifactory.access_token
        self._api_version = self._artifactory.api_version
        self._verify = self._artifactory.verify
        self._cert = self._artifactory.cert
        self._timeout = self._artifactory.timeout
        self._owns_session = session is None
        self.session = session if session is not None else Session()

    def __enter__(self) -> Self:
        """Return this client as a context manager."""
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_value: BaseException | None, traceback: TracebackType | None
    ) -> None:
        """Release an internally created HTTP session."""
        self.close()

    def close(self) -> None:
        """Close the HTTP session when this client created it."""
        if self._owns_session:
            self.session.close()

    def _get(self, route: str, **kwargs: Any) -> Response:
        """Send a GET request to an Artifactory API route."""
        return self._generic_http_method_request("get", route, **kwargs)

    def _post(self, route: str, **kwargs: Any) -> Response:
        """Send a POST request to an Artifactory API route."""
        return self._generic_http_method_request("post", route, **kwargs)

    def _put(self, route: str, **kwargs: Any) -> Response:
        """Send a PUT request to an Artifactory API route."""
        return self._generic_http_method_request("put", route, **kwargs)

    def _delete(self, route: str, **kwargs: Any) -> Response:
        """Send a DELETE request to an Artifactory API route."""
        return self._generic_http_method_request("delete", route, **kwargs)

    def _patch(self, route: str, **kwargs: Any) -> Response:
        """Send a PATCH request to an Artifactory API route."""
        return self._generic_http_method_request("patch", route, **kwargs)

    def _generic_http_method_request(
        self, method: str, route: str, raise_for_status: bool = True, **kwargs: Any
    ) -> Response:
        """Send an HTTP request using the configured connection settings.

        Args:
            method: HTTP method to use.
            route: API route relative to the configured Artifactory URL.
            raise_for_status: Whether to raise for non-successful responses.
            **kwargs: Additional arguments passed to ``requests.Session.request``.

        Returns:
            The HTTP response.
        """
        if self._access_token is not None:
            headers = dict(kwargs.get("headers") or {})
            headers["Authorization"] = f"Bearer {self._access_token}"
            kwargs["headers"] = headers
            auth = None
        else:
            auth = self._auth

        url = f"{self._artifactory.url.rstrip('/')}/{route.lstrip('/')}"
        response = self.session.request(
            method=method.upper(),
            url=url,
            auth=auth,
            **kwargs,
            verify=self._verify,
            cert=self._cert,
            timeout=self._timeout,
        )
        if raise_for_status:
            response.raise_for_status()
        return response
