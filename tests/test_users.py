from __future__ import annotations

import json

import pytest
import responses

from pyartifactory import ArtifactoryUser
from pyartifactory.exception import (
    ArtifactoryError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from pyartifactory.models import AuthModel, NewUser, SimpleUser, User, UserResponse

URL = "http://localhost:8080/artifactory"
ACCESS_URL = "http://localhost:8080/access/api/v2/users"
AUTH = ("user", "password_or_apiKey")
USER_PAYLOAD = {
    "username": "test_user",
    "email": "test.test@test.com",
    "admin": False,
    "profile_updatable": True,
    "disable_ui_access": False,
    "internal_password_disabled": False,
    "groups": ["readers"],
    "realm": "internal",
    "status": "enabled",
}
USER = UserResponse.model_validate(USER_PAYLOAD)
NEW_USER = NewUser(name="test_user", password="test", email="test.test@test.com")  # noqa: S106


def test_user_model_exposes_only_snake_case_attributes() -> None:
    wire_data = USER.model_dump(by_alias=True)

    assert USER.profile_updatable is True
    assert USER.disable_ui_access is False
    assert wire_data["profile_updatable"] is True
    assert not hasattr(USER, "profileUpdatable")


@responses.activate
def test_create_user_reports_conflict() -> None:
    responses.add(
        responses.POST, ACCESS_URL, json={"message": "already exists"}, status=409
    )

    with pytest.raises(UserAlreadyExistsError, match="already exists"):
        ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).create(NEW_USER)


@responses.activate
def test_create_user_success() -> None:
    responses.add(responses.POST, ACCESS_URL, json=USER_PAYLOAD, status=201)

    user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).create(NEW_USER)

    assert user == USER


@responses.activate
def test_get_user_error_not_found() -> None:
    responses.add(responses.GET, f"{ACCESS_URL}/{USER.name}", status=404)

    with pytest.raises(UserNotFoundError):
        ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).get(USER.name)


@responses.activate
def test_get_user_preserves_generic_http_error_context() -> None:
    responses.add(
        responses.GET,
        f"{ACCESS_URL}/{USER.name}",
        body="upstream service unavailable",
        status=503,
    )

    with pytest.raises(
        ArtifactoryError, match="HTTP 503.*upstream service unavailable"
    ):
        ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).get(USER.name)


@responses.activate
def test_get_user_success() -> None:
    responses.add(
        responses.GET, f"{ACCESS_URL}/{USER.name}", json=USER_PAYLOAD, status=200
    )

    assert ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).get(USER.name) == USER


@responses.activate
def test_get_user_encodes_username_path_segment() -> None:
    payload = {**USER_PAYLOAD, "username": "team/user name"}
    responses.add(
        responses.GET, f"{ACCESS_URL}/team%2Fuser%20name", json=payload, status=200
    )

    user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).get("team/user name")

    assert user.name == "team/user name"


@responses.activate
def test_list_users_follows_cursor_pagination() -> None:
    first = {
        "username": "first",
        "uri": "/access/api/v2/users/first",
        "status": "enabled",
    }
    second = {
        "username": "second",
        "uri": "/access/api/v2/users/second",
        "status": "enabled",
    }
    responses.add(
        responses.GET,
        ACCESS_URL,
        json={"users": [first], "cursor": "first"},
        status=200,
    )
    responses.add(
        responses.GET, ACCESS_URL, json={"users": [second], "cursor": ""}, status=200
    )

    users = ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).list()

    assert users == [
        SimpleUser.model_validate(first),
        SimpleUser.model_validate(second),
    ]


@responses.activate
def test_update_user_and_groups_success() -> None:
    updated_payload = {
        **USER_PAYLOAD,
        "email": "new@example.com",
        "groups": ["developers"],
    }
    responses.add(
        responses.GET, f"{ACCESS_URL}/{USER.name}", json=USER_PAYLOAD, status=200
    )
    responses.add(
        responses.PATCH, f"{ACCESS_URL}/{USER.name}", json=updated_payload, status=200
    )
    responses.add(
        responses.PATCH,
        f"{ACCESS_URL}/{USER.name}/groups",
        json=["developers"],
        status=200,
    )
    responses.add(
        responses.GET, f"{ACCESS_URL}/{USER.name}", json=updated_payload, status=200
    )
    update = USER.model_copy(deep=True)
    update.email = "new@example.com"
    update.groups = ["developers"]

    updated_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).update(update)

    assert str(updated_user.email) == "new@example.com"
    assert updated_user.groups == ["developers"]
    request_data = json.loads(responses.calls[1].request.body)
    assert "realm" not in request_data
    assert "status" not in request_data


@responses.activate
def test_update_user_fail_if_user_not_found() -> None:
    responses.add(responses.GET, f"{ACCESS_URL}/{USER.name}", status=404)

    with pytest.raises(UserNotFoundError):
        ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).update(User(name=USER.name))


@responses.activate
def test_delete_user_success_and_not_found() -> None:
    responses.add(responses.DELETE, f"{ACCESS_URL}/{USER.name}", status=204)
    responses.add(responses.DELETE, f"{ACCESS_URL}/missing", status=404)
    client = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))

    client.delete(USER.name)
    with pytest.raises(UserNotFoundError):
        client.delete("missing")


@responses.activate
def test_unlock_user_success() -> None:
    responses.add(responses.POST, f"{ACCESS_URL}/{USER.name}/unlock", status=204)

    ArtifactoryUser(AuthModel(url=URL, auth=AUTH)).unlock(USER.name)
