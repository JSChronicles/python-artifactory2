from __future__ import annotations

import json

import pytest
import responses

from pyartifactory import ArtifactoryUser
from pyartifactory.exception import ArtifactoryError, UserAlreadyExistsError, UserNotFoundError
from pyartifactory.models import AuthModel, NewUser, SimpleUser, User, UserResponse

URL = "http://localhost:8080/artifactory"
AUTH = ("user", "password_or_apiKey")
SIMPLE_USER = SimpleUser(name="test_user", uri="https://some.uri")
USER = UserResponse(name="test_user", email="test.test@test.com")
USER_TO_UPDATE = User(name="test_user", email="test.test2@test.com")
NEW_USER = NewUser(name="test_user", password="test", email="test.test@test.com")  # noqa: S106


@responses.activate
def test_create_user_fail_if_user_already_exists():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER.name}", json=USER.model_dump(), status=200)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(UserAlreadyExistsError):
        artifactory_user.create(NEW_USER)


@responses.activate
def test_create_user_success():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER.name}", status=404)
    responses.add(responses.PUT, f"{URL}/api/security/users/{USER.name}", json=USER.model_dump(), status=201)
    responses.add(responses.GET, f"{URL}/api/security/users/{USER.name}", json=USER.model_dump(), status=200)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    user = artifactory_user.create(NEW_USER)

    assert user.model_dump() == USER.model_dump()


@responses.activate
def test_get_user_error_not_found():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER.name}", status=404)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(UserNotFoundError):
        artifactory_user.get(NEW_USER.name)


@responses.activate
def test_get_user_preserves_generic_http_error_context():
    responses.add(
        responses.GET, f"{URL}/api/security/users/{NEW_USER.name}", body="upstream service unavailable", status=503
    )
    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))

    with pytest.raises(ArtifactoryError, match="HTTP 503.*upstream service unavailable"):
        artifactory_user.get(NEW_USER.name)


@responses.activate
def test_get_user_success():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER.name}", json=USER.model_dump(), status=200)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    user = artifactory_user.get(NEW_USER.name)

    assert user == USER


# Disable because mock can't serialize pydantic2 HttpUrl
@responses.activate
def test_list_user_success():
    responses.add(
        responses.GET, f"{URL}/api/security/users", json=[json.loads(SIMPLE_USER.model_dump_json())], status=200
    )

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    users = artifactory_user.list()

    assert users == [SIMPLE_USER]


@responses.activate
def test_update_user_fail_if_user_not_found():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER_TO_UPDATE.name}", status=404)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(UserNotFoundError):
        artifactory_user.update(USER_TO_UPDATE)


@responses.activate
def test_update_user_success():
    responses.add(responses.GET, f"{URL}/api/security/users/{USER_TO_UPDATE.name}", json=USER.model_dump(), status=200)

    responses.add(responses.POST, f"{URL}/api/security/users/{USER_TO_UPDATE.name}", json=USER.model_dump(), status=200)
    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    updated_user = artifactory_user.update(USER_TO_UPDATE)

    assert updated_user == USER


@responses.activate
def test_delete_user_fail_if_user_not_found():
    responses.add(responses.GET, f"{URL}/api/security/users/{NEW_USER.name}", status=404)

    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(UserNotFoundError):
        artifactory_user.delete(NEW_USER.name)


@responses.activate
def test_delete_user_success():
    responses.add(responses.GET, f"{URL}/api/security/users/{NEW_USER.name}", json=USER.model_dump(), status=200)

    responses.add(responses.DELETE, f"{URL}/api/security/users/{NEW_USER.name}", status=204)
    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))
    artifactory_user.delete(NEW_USER.name)


@responses.activate
def test_unlock_user_success():
    responses.add(responses.POST, f"{URL}/api/security/unlockUsers/{NEW_USER.name}", status=200)
    artifactory_user = ArtifactoryUser(AuthModel(url=URL, auth=AUTH))

    artifactory_user.unlock(NEW_USER.name)
