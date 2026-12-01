from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from requests import Session

from pyartifactory import Artifactory, ArtifactoryArtifact
from pyartifactory.models import AuthModel
from pyartifactory.objects.object import ArtifactoryObject, BearerAuth

URL = "http://localhost:8080/artifactory"
AUTH = ("user", "password_or_apiKey")
ARTIFACT_REPO = "my_repository"


def test_get_artifact_folder_info_timeout(mocker) -> None:
    """Pass the configured timeout to the shared request method."""
    artifactory = ArtifactoryArtifact(AuthModel(url=URL, auth=AUTH, timeout=1))
    artifactory.session = mocker.MagicMock()
    mocker.patch("pyartifactory.models.artifact.ArtifactFolderInfoResponse.model_validate")
    artifactory.info("ARTIFACT_REPO")
    assert artifactory.session.request.call_args.kwargs["timeout"] == 1


def test_bearer_auth_preserves_caller_headers() -> None:
    """Add bearer authentication without mutating caller-owned headers."""
    session = MagicMock(spec=Session)
    response = session.request.return_value
    headers = {"X-Request-ID": "request-id"}
    artifactory = ArtifactoryObject(AuthModel(url=f"{URL}/", access_token="secret"), session)

    artifactory._get("/api/system/version", headers=headers)

    assert headers == {"X-Request-ID": "request-id"}
    request_arguments = session.request.call_args.kwargs
    assert request_arguments["method"] == "GET"
    assert request_arguments["url"] == f"{URL}/api/system/version"
    assert request_arguments["headers"] == {"X-Request-ID": "request-id"}
    assert isinstance(request_arguments["auth"], BearerAuth)
    assert request_arguments["auth"].token == "secret"
    response.raise_for_status.assert_called_once_with()


def test_artifactory_reuses_injected_session() -> None:
    """Reuse one caller-owned session across every API namespace."""
    session = MagicMock(spec=Session)

    with Artifactory(url=URL, session=session) as artifactory:
        namespaces = (
            artifactory.users,
            artifactory.groups,
            artifactory.security,
            artifactory.repositories,
            artifactory.artifacts,
            artifactory.permissions,
            artifactory.builds,
            artifactory.search,
        )
        assert all(namespace.session is session for namespace in namespaces)

    session.close.assert_not_called()


def test_artifactory_closes_owned_session(mocker) -> None:
    """Close the internally created shared session on context exit."""
    session = mocker.MagicMock(spec=Session)
    mocker.patch("pyartifactory.objects.artifactory.Session", return_value=session)

    with Artifactory(url=URL) as artifactory:
        assert artifactory.users.session is session

    session.close.assert_called_once_with()


def test_artifactory_accepts_plain_text_basic_auth() -> None:
    """Convert public string credentials into the internal secret type."""
    artifactory = Artifactory(url=URL, auth=AUTH)

    assert artifactory.artifactory.auth is not None
    assert artifactory.artifactory.auth[0] == "user"
    assert artifactory.artifactory.auth[1].get_secret_value() == "password_or_apiKey"
    artifactory.close()


def test_artifactory_rejects_unknown_permission_api_version() -> None:
    """Reject unsupported permission API versions during initialization."""
    with pytest.raises(ValidationError):
        Artifactory(url=URL, api_version=3)


def test_access_route_uses_derived_platform_url() -> None:
    """Route Access calls outside the Artifactory service context."""
    session = MagicMock(spec=Session)
    client = ArtifactoryObject(AuthModel(url=URL), session)

    client._get("access/api/v2/users")

    assert session.request.call_args.kwargs["url"] == "http://localhost:8080/access/api/v2/users"
