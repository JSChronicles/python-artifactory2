from __future__ import annotations

from types import TracebackType
from typing import Literal, Self

from pydantic import SecretStr
from requests import Session

from pyartifactory.models.auth import AuthModel
from pyartifactory.objects.artifact import ArtifactoryArtifact
from pyartifactory.objects.build import ArtifactoryBuild
from pyartifactory.objects.group import ArtifactoryGroup
from pyartifactory.objects.permission import ArtifactoryPermission
from pyartifactory.objects.repository import ArtifactoryRepository
from pyartifactory.objects.search import ArtifactorySearch
from pyartifactory.objects.security import ArtifactorySecurity
from pyartifactory.objects.user import ArtifactoryUser


class Artifactory:
    """Entry point for the supported Artifactory API namespaces."""

    def __init__(
        self,
        url: str,
        auth: tuple[str, str | SecretStr] | None = None,
        verify: bool | str = True,
        cert: str | None = None,
        api_version: Literal[1, 2] = 2,
        timeout: int | None = None,
        access_token: str | None = None,
        platform_url: str | None = None,
        session: Session | None = None,
    ) -> None:
        """Initialize an Artifactory client.

        Args:
            url: Base URL of the Artifactory instance.
            auth: Optional username and password or API key.
            verify: TLS verification setting passed to requests.
            cert: Optional client certificate path.
            api_version: Deprecated compatibility argument. Access API v2 is
                always used for users, groups, and permissions.
            timeout: Optional request timeout in seconds.
            access_token: Optional bearer token. This takes precedence over
                basic authentication.
            platform_url: Optional JFrog platform URL for Access APIs. When
                omitted, it is derived from an Artifactory URL ending in
                ``/artifactory``.
            session: Optional requests session to reuse. An injected session is
                owned by the caller and is not closed by this client.
        """
        validated_auth = None
        if auth is not None:
            username, password = auth
            validated_auth = (username, password if isinstance(password, SecretStr) else SecretStr(password))

        self.artifactory = AuthModel(
            url=url,
            auth=validated_auth,
            access_token=access_token,
            platform_url=platform_url,
            verify=verify,
            cert=cert,
            api_version=api_version,
            timeout=timeout,
        )
        self._owns_session = session is None
        self._session = session if session is not None else Session()
        self.users = ArtifactoryUser(self.artifactory, self._session)
        self.groups = ArtifactoryGroup(self.artifactory, self._session)
        self.security = ArtifactorySecurity(self.artifactory, self._session)
        self.repositories = ArtifactoryRepository(self.artifactory, self._session)
        self.artifacts = ArtifactoryArtifact(self.artifactory, self._session)
        self.permissions = ArtifactoryPermission(self.artifactory, self._session)
        self.builds = ArtifactoryBuild(self.artifactory, self._session)
        self.search = ArtifactorySearch(self.artifactory, self._session)

    def __enter__(self) -> Self:
        """Return this client as a context manager."""
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc_value: BaseException | None, traceback: TracebackType | None
    ) -> None:
        """Release the internally created HTTP session."""
        self.close()

    def close(self) -> None:
        """Close the shared HTTP session when this client created it."""
        if self._owns_session:
            self._session.close()
