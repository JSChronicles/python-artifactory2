from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactoryPermission
from pyartifactory.exception import (
    ArtifactoryError,
    PermissionAlreadyExistsError,
    PermissionNotFoundError,
)
from pyartifactory.models import (
    AuthModel,
    PermissionAction,
    PermissionActions,
    PermissionResource,
    PermissionResources,
    PermissionTarget,
    PermissionV2,
    SimplePermission,
)

URL = "http://localhost:8080/artifactory"
ACCESS_URL = "http://localhost:8080/access/api/v2/permissions"
AUTH = ("user", "password_or_apiKey")
PERMISSION = PermissionV2(
    name="test_permission",
    resources=PermissionResources(
        artifact=PermissionResource(
            actions=PermissionActions(
                users={"test_user": [PermissionAction.read, PermissionAction.write]}
            ),
            targets={"test_repository": PermissionTarget()},
        )
    ),
)
PERMISSION_PAYLOAD = PERMISSION.model_dump(mode="json", exclude_none=True)


@responses.activate
def test_create_permission_reports_conflict() -> None:
    responses.add(
        responses.POST, ACCESS_URL, json={"message": "already exists"}, status=409
    )

    with pytest.raises(PermissionAlreadyExistsError):
        ArtifactoryPermission(AuthModel(url=URL, auth=AUTH)).create(PERMISSION)


@responses.activate
def test_create_and_get_permission_success() -> None:
    responses.add(responses.POST, ACCESS_URL, json=PERMISSION_PAYLOAD, status=201)
    responses.add(
        responses.GET,
        f"{ACCESS_URL}/{PERMISSION.name}",
        json=PERMISSION_PAYLOAD,
        status=200,
    )
    client = ArtifactoryPermission(AuthModel(url=URL, auth=AUTH))

    assert client.create(PERMISSION) == PERMISSION
    assert client.get(PERMISSION.name) == PERMISSION


@responses.activate
def test_get_permission_not_found() -> None:
    responses.add(responses.GET, f"{ACCESS_URL}/missing", status=404)

    with pytest.raises(PermissionNotFoundError):
        ArtifactoryPermission(AuthModel(url=URL, auth=AUTH)).get("missing")


@responses.activate
def test_list_permissions_success() -> None:
    item = {
        "name": PERMISSION.name,
        "uri": f"/access/api/v2/permissions/{PERMISSION.name}",
    }
    responses.add(
        responses.GET,
        ACCESS_URL,
        json={"permissions": [item], "cursor": ""},
        status=200,
    )

    permissions = ArtifactoryPermission(AuthModel(url=URL, auth=AUTH)).list()

    assert permissions == [SimplePermission.model_validate(item)]


@responses.activate
def test_update_permission_preserves_server_error() -> None:
    responses.add(
        responses.PUT,
        f"{ACCESS_URL}/{PERMISSION.name}",
        json={"errors": [{"status": 400, "message": "useful server detail"}]},
        status=400,
    )

    with pytest.raises(ArtifactoryError, match="useful server detail"):
        ArtifactoryPermission(AuthModel(url=URL, auth=AUTH)).update(PERMISSION)


@responses.activate
def test_update_and_delete_permission_success() -> None:
    responses.add(
        responses.PUT,
        f"{ACCESS_URL}/{PERMISSION.name}",
        json=PERMISSION_PAYLOAD,
        status=200,
    )
    responses.add(responses.DELETE, f"{ACCESS_URL}/{PERMISSION.name}", status=204)
    client = ArtifactoryPermission(AuthModel(url=URL, auth=AUTH))

    assert client.update(PERMISSION) == PERMISSION
    client.delete(PERMISSION.name)
