from __future__ import annotations

import logging

from requests import Response

from pyartifactory.exception import InvalidTokenDataError
from pyartifactory.models.auth import AccessTokenModel, ApiKeyModel, PasswordModel
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactorySecurity(ArtifactoryObject):
    """Manage Artifactory credentials and access tokens."""

    _uri = "security"
    _tokens_uri = "tokens"

    def get_encrypted_password(self) -> PasswordModel:
        """Retrieve the encrypted password of the authenticated user.

        Returns:
            The encrypted password returned by Artifactory.
        """
        response = self._get(f"api/{self._uri}/encryptedPassword")
        __LOGGER__.debug("Encrypted password successfully delivered")
        return PasswordModel(**response.json())

    def create_access_token(
        self,
        user_name: str,
        expires_in: int = 3600,
        refreshable: bool = False,
        scope: str = "applied-permissions/user",
    ) -> AccessTokenModel:
        """Create an Artifactory access token.

        Args:
            user_name: User receiving the token. Artifactory creates a transient
                token when the user does not exist.
            expires_in: Token lifetime in seconds. Use zero for no expiry.
            refreshable: Whether Artifactory should return a refresh token.
            scope: Access scope granted to the token.

        Returns:
            The created access token.

        Raises:
            InvalidTokenDataError: If Artifactory rejects the token request.
        """
        payload = {
            "username": user_name,
            "expires_in": expires_in,
            "refreshable": refreshable,
            "scope": scope,
        }
        response = self._post(
            f"access/api/v1/{self._tokens_uri}", data=payload, raise_for_status=False
        )
        if response.ok:
            return AccessTokenModel(**response.json())
        raise InvalidTokenDataError(
            self._token_error_message(response), response=response
        )

    @staticmethod
    def _token_error_message(response: Response) -> str:
        """Extract a token error without hiding non-JSON server responses."""
        try:
            response_data = response.json()
        except ValueError:
            response_data = None
        if isinstance(response_data, dict):
            description = response_data.get("error_description")
            if isinstance(description, str) and description.strip():
                return description
        response_text = " ".join(response.text.split())
        return (
            response_text[:500]
            if response_text
            else f"Token request failed with HTTP {response.status_code}"
        )

    def revoke_access_token(self, token: str) -> bool:
        """Revoke an Artifactory access token.

        Args:
            token: Token to revoke.

        Returns:
            ``True`` when revocation succeeds or the token does not exist;
            otherwise ``False``.
        """

        response = self._delete(
            f"access/api/v1/{self._tokens_uri}/revoke",
            data={"token": token},
            raise_for_status=False,
        )
        if response.ok:
            __LOGGER__.debug("Token revoked successfully, or token did not exist")
            return True
        __LOGGER__.error(f"Token revocation unsuccessful, response was {response.text}")
        return False

    def create_api_key(self) -> ApiKeyModel:
        """Create an API key for the authenticated user.

        Returns:
            The created API key.
        """
        response = self._post(f"api/{self._uri}/apiKey")
        __LOGGER__.debug("API Key successfully created")
        return ApiKeyModel(**response.json())

    def regenerate_api_key(self) -> ApiKeyModel:
        """Regenerate the authenticated user's API key.

        Returns:
            The regenerated API key.
        """
        response = self._put(f"api/{self._uri}/apiKey")
        __LOGGER__.debug("API Key successfully regenerated")
        return ApiKeyModel(**response.json())

    def get_api_key(self) -> ApiKeyModel:
        """Retrieve the authenticated user's API key.

        Returns:
            The current API key.
        """
        response = self._get(f"api/{self._uri}/apiKey")
        __LOGGER__.debug("API Key successfully delivered")
        return ApiKeyModel(**response.json())

    def revoke_api_key(self) -> None:
        """Revoke the authenticated user's API key."""
        self._delete(f"api/{self._uri}/apiKey")
        __LOGGER__.debug("API Key successfully revoked")

    def revoke_user_api_key(self, name: str) -> None:
        """Revoke another user's API key.

        Args:
            name: Name of the user whose API key should be revoked.
        """
        self._delete(f"api/{self._uri}/apiKey/{quote_path_segment(name)}")
        __LOGGER__.debug(f"API key for user {name} successfully revoked")
