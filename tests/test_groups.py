from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactoryGroup
from pyartifactory.exception import GroupAlreadyExistsError, GroupNotFoundError
from pyartifactory.models import AuthModel, Group, SimpleGroup

URL = "http://localhost:8080/artifactory"
ACCESS_URL = "http://localhost:8080/access/api/v2/groups"
AUTH = ("user", "password_or_apiKey")
GROUP_PAYLOAD = {
    "name": "test_group",
    "description": "Test group",
    "auto_join": False,
    "admin_privileges": False,
    "realm": "internal",
    "members": ["user1"],
    "manage_resources": False,
    "manage_webhook": False,
}
GROUP = Group.model_validate(GROUP_PAYLOAD)


def test_group_model_exposes_only_snake_case_attributes() -> None:
    wire_data = GROUP.model_dump(by_alias=True)

    assert GROUP.auto_join is False
    assert GROUP.members == ["user1"]
    assert wire_data["members"] == ["user1"]
    assert not hasattr(GROUP, "userNames")


@responses.activate
def test_create_group_reports_conflict() -> None:
    responses.add(
        responses.POST, ACCESS_URL, json={"message": "already exists"}, status=409
    )

    with pytest.raises(GroupAlreadyExistsError):
        ArtifactoryGroup(AuthModel(url=URL, auth=AUTH)).create(GROUP)


@responses.activate
def test_create_group_success() -> None:
    responses.add(responses.POST, ACCESS_URL, json=GROUP_PAYLOAD, status=201)

    assert ArtifactoryGroup(AuthModel(url=URL, auth=AUTH)).create(GROUP) == GROUP


@responses.activate
def test_get_group_success_and_not_found() -> None:
    responses.add(
        responses.GET, f"{ACCESS_URL}/{GROUP.name}", json=GROUP_PAYLOAD, status=200
    )
    responses.add(responses.GET, f"{ACCESS_URL}/missing", status=404)
    client = ArtifactoryGroup(AuthModel(url=URL, auth=AUTH))

    assert client.get(GROUP.name) == GROUP
    with pytest.raises(GroupNotFoundError):
        client.get("missing")


@responses.activate
def test_list_groups_follows_cursor_pagination() -> None:
    first = {"group_name": "first", "uri": "/access/api/v2/groups/first"}
    second = {"group_name": "second", "uri": "/access/api/v2/groups/second"}
    responses.add(
        responses.GET,
        ACCESS_URL,
        json={"groups": [first], "cursor": "first"},
        status=200,
    )
    responses.add(
        responses.GET, ACCESS_URL, json={"groups": [second], "cursor": ""}, status=200
    )

    groups = ArtifactoryGroup(AuthModel(url=URL, auth=AUTH)).list()

    assert groups == [
        SimpleGroup.model_validate(first),
        SimpleGroup.model_validate(second),
    ]


@responses.activate
def test_update_group_and_members_success() -> None:
    updated_payload = {**GROUP_PAYLOAD, "description": "Updated", "members": ["user2"]}
    responses.add(
        responses.GET, f"{ACCESS_URL}/{GROUP.name}", json=GROUP_PAYLOAD, status=200
    )
    responses.add(
        responses.PATCH, f"{ACCESS_URL}/{GROUP.name}", json=updated_payload, status=200
    )
    responses.add(
        responses.PATCH,
        f"{ACCESS_URL}/{GROUP.name}/members",
        json=["user2"],
        status=200,
    )
    responses.add(
        responses.GET, f"{ACCESS_URL}/{GROUP.name}", json=updated_payload, status=200
    )
    update = Group(name=GROUP.name, description="Updated", members=["user2"])

    updated = ArtifactoryGroup(AuthModel(url=URL, auth=AUTH)).update(update)

    assert updated.description == "Updated"
    assert updated.members == ["user2"]


@responses.activate
def test_delete_group_success_and_not_found() -> None:
    responses.add(responses.DELETE, f"{ACCESS_URL}/{GROUP.name}", status=204)
    responses.add(responses.DELETE, f"{ACCESS_URL}/missing", status=404)
    client = ArtifactoryGroup(AuthModel(url=URL, auth=AUTH))

    client.delete(GROUP.name)
    with pytest.raises(GroupNotFoundError):
        client.delete("missing")
