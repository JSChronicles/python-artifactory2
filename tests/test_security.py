from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactorySecurity
from pyartifactory.exception import InvalidTokenDataError
from pyartifactory.models import ApiKeyModel, AuthModel, PasswordModel

URL = "http://localhost:8080/artifactory"
PLATFORM_URL = "http://localhost:8080"
AUTH = ("user", "password_or_apiKey")
PASSWORD = PasswordModel(password="test_password")  # noqa: S106
API_KEY = ApiKeyModel(api_key="test_api_key")


def test_api_key_model_uses_snake_case_attribute_and_jfrog_alias() -> None:
    api_key = ApiKeyModel.model_validate({"apiKey": "test_api_key"})

    assert api_key.api_key.get_secret_value() == "test_api_key"
    assert not hasattr(api_key, "apiKey")
    assert (
        api_key.model_dump(by_alias=True)["apiKey"].get_secret_value() == "test_api_key"
    )


@responses.activate
def test_get_encrypted_password():
    data = PASSWORD.model_dump()
    data["password"] = PASSWORD.password.get_secret_value()
    responses.add(
        responses.GET, f"{URL}/api/security/encryptedPassword", json=data, status=200
    )

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    enc_pass = artifactory_security.get_encrypted_password()
    assert enc_pass.password.get_secret_value() == PASSWORD.password.get_secret_value()


@responses.activate
def test_create_api_key():
    data = API_KEY.model_dump(by_alias=True)
    data["apiKey"] = API_KEY.api_key.get_secret_value()
    responses.add(responses.POST, f"{URL}/api/security/apiKey", json=data, status=200)

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    api_key = artifactory_security.create_api_key()
    assert api_key.api_key.get_secret_value() == API_KEY.api_key.get_secret_value()


@responses.activate
def test_regenerate_api_key():
    data = API_KEY.model_dump(by_alias=True)
    data["apiKey"] = API_KEY.api_key.get_secret_value()
    responses.add(responses.PUT, f"{URL}/api/security/apiKey", json=data, status=200)

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    api_key = artifactory_security.regenerate_api_key()
    assert api_key.api_key.get_secret_value() == API_KEY.api_key.get_secret_value()


@responses.activate
def test_get_api_key():
    data = API_KEY.model_dump(by_alias=True)
    data["apiKey"] = API_KEY.api_key.get_secret_value()
    responses.add(responses.GET, f"{URL}/api/security/apiKey", json=data, status=200)

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    api_key = artifactory_security.get_api_key()
    assert api_key.api_key.get_secret_value() == API_KEY.api_key.get_secret_value()


@responses.activate
def test_revoke_api_key():
    responses.add(responses.DELETE, f"{URL}/api/security/apiKey", status=200)

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    artifactory_security.revoke_api_key()


@responses.activate
def test_revoke_user_api_key():
    responses.add(responses.DELETE, f"{URL}/api/security/apiKey/test_user", status=200)

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    artifactory_security.revoke_user_api_key("test_user")


@responses.activate
def test_create_access_token():
    responses.add(
        responses.POST,
        f"{PLATFORM_URL}/access/api/v1/tokens",
        status=200,
        json={
            "access_token": "<the access token>",
            "expires_in": 3600,
            "scope": "applied-permissions/user",
            "token_type": "access_token",
        },
    )

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    access_token = artifactory_security.create_access_token(
        user_name="my-username", expires_in=3600, refreshable=False
    )
    assert access_token.scope == "applied-permissions/user"


@responses.activate
def test_create_access_token_preserves_plain_text_error() -> None:
    responses.add(
        responses.POST,
        f"{PLATFORM_URL}/access/api/v1/tokens",
        status=503,
        body="identity service unavailable",
    )

    with pytest.raises(
        InvalidTokenDataError, match="identity service unavailable"
    ) as exc_info:
        ArtifactorySecurity(AuthModel(url=URL, auth=AUTH)).create_access_token(
            user_name="my-username"
        )

    assert exc_info.value.status_code == 503


@responses.activate
def test_revoke_access_token_success():
    responses.add(
        responses.DELETE, f"{PLATFORM_URL}/access/api/v1/tokens/revoke", status=200
    )

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    result = artifactory_security.revoke_access_token(token="my-token")  # noqa: S106
    assert result is True


@responses.activate
def test_revoke_access_token_fail_no_token_provided():
    responses.add(
        responses.DELETE, f"{PLATFORM_URL}/access/api/v1/tokens/revoke", status=400
    )

    artifactory_security = ArtifactorySecurity(AuthModel(url=URL, auth=AUTH))
    result = artifactory_security.revoke_access_token(token="my-token")  # noqa: S106
    assert result is False
