"""
Definition of all exceptions.
"""

from __future__ import annotations

from typing import Self

from requests import HTTPError, Response


class ArtifactoryError(Exception):
    """Generic Artifactory client exception."""

    def __init__(self, message: str = "", *, response: Response | None = None) -> None:
        """Initialize an Artifactory error.

        Args:
            message: Actionable error description.
            response: Optional HTTP response that caused the failure.
        """
        super().__init__(message)
        self.response = response

    @property
    def status_code(self) -> int | None:
        """Return the HTTP status code when the error has a response."""
        return self.response.status_code if self.response is not None else None

    @classmethod
    def from_http_error(cls, error: HTTPError) -> Self:
        """Create an actionable client exception from an HTTP failure.

        Args:
            error: The requests HTTP error raised for an unsuccessful response.

        Returns:
            An exception containing the HTTP status and a bounded server response.
        """
        response = error.response
        if response is None:
            return cls(str(error) or "Artifactory request failed without a response")

        reason = f" {response.reason}" if response.reason else ""
        message = f"Artifactory request failed with HTTP {response.status_code}{reason}"
        response_detail = " ".join(response.text.split())
        if response_detail:
            maximum_detail_length = 500
            if len(response_detail) > maximum_detail_length:
                response_detail = f"{response_detail[:maximum_detail_length]}..."
            message = f"{message}: {response_detail}"
        return cls(message, response=response)


class UserAlreadyExistsError(ArtifactoryError):
    """User already exists."""


class GroupAlreadyExistsError(ArtifactoryError):
    """Group already exists."""


class RepositoryAlreadyExistsError(ArtifactoryError):
    """Repository already exists."""


class PermissionAlreadyExistsError(ArtifactoryError):
    """Permission already exists."""


class UserNotFoundError(ArtifactoryError):
    """The user was not found."""


class GroupNotFoundError(ArtifactoryError):
    """The group was not found."""


class RepositoryNotFoundError(ArtifactoryError):
    """The repository was not found."""


class PermissionNotFoundError(ArtifactoryError):
    """A permission object was not found."""


class ArtifactNotFoundError(ArtifactoryError):
    """An artifact was not found"""


class BadPropertiesError(ArtifactoryError):
    """Property value includes invalid characters"""


class PropertyNotFoundError(ArtifactoryError):
    """All requested properties were not found"""


class InvalidTokenDataError(ArtifactoryError):
    """The token contains invalid data."""


class BuildNotFoundError(ArtifactoryError):
    """Requested build were not found"""
