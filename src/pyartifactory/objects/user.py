from __future__ import annotations

import builtins
import logging

from requests import HTTPError, Response

from pyartifactory.exception import ArtifactoryError, UserAlreadyExistsError, UserNotFoundError
from pyartifactory.models.user import NewUser, SimpleUser, User, UserResponse
from pyartifactory.objects.object import ArtifactoryObject

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryUser(ArtifactoryObject):
    """Manage Artifactory users."""

    _uri = "security/users"

    def create(self, user: NewUser) -> UserResponse:
        """Create an Artifactory user.

        Args:
            user: User configuration, including the initial password.

        Returns:
            The created user returned by Artifactory.

        Raises:
            UserAlreadyExistsError: If a user with the same name already exists.
        """
        username = user.name
        try:
            self.get(username)
            __LOGGER__.error(f"User {username} already exists")
            raise UserAlreadyExistsError(f"User {username} already exists")
        except UserNotFoundError:
            data = user.model_dump()
            data["password"] = user.password.get_secret_value()
            self._put(f"api/{self._uri}/{username}", json=data)
            __LOGGER__.debug(f"User {username} successfully created")
            return self.get(user.name)

    def get(self, name: str) -> UserResponse:
        """Retrieve an Artifactory user.

        Args:
            name: Name of the user to retrieve.

        Returns:
            The requested user.

        Raises:
            UserNotFoundError: If the user does not exist.
            ArtifactoryError: If Artifactory returns another HTTP error.
        """
        try:
            response = self._get(f"api/{self._uri}/{name}")
            __LOGGER__.debug(f"User {name} found")
            return UserResponse(**response.json())
        except HTTPError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code in (404, 400):
                __LOGGER__.debug(f"User {name} does not exist")
                raise UserNotFoundError(f"{name} does not exist")
            raise ArtifactoryError.from_http_error(error) from error

    def list(self) -> builtins.list[SimpleUser]:
        """List all Artifactory users.

        Returns:
            The available users.
        """
        response = self._get(f"api/{self._uri}")
        __LOGGER__.debug("List all users successful")
        return [SimpleUser(**user) for user in response.json()]

    def update(self, user: User) -> UserResponse:
        """Update an existing Artifactory user.

        Args:
            user: Updated user configuration.

        Returns:
            The updated user returned by Artifactory.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        username = user.name
        self.get(username)
        self._post(f"api/{self._uri}/{username}", json=user.model_dump(exclude={"lastLoggedIn", "realm"}))
        __LOGGER__.debug(f"User {username} successfully updated")
        return self.get(username)

    def delete(self, name: str) -> None:
        """Delete an Artifactory user.

        Args:
            name: Name of the user to delete.

        Raises:
            UserNotFoundError: If the user does not exist.
        """
        self.get(name)
        self._delete(f"api/{self._uri}/{name}")
        __LOGGER__.debug(f"User {name} successfully deleted")

    def unlock(self, name: str) -> None:
        """Unlock an Artifactory user.

        Artifactory treats a request for a nonexistent user as successful.

        Args:
            name: Name of the user to unlock.
        """
        self._post(f"api/security/unlockUsers/{name}")
        __LOGGER__.debug(f"User {name} successfully unlocked")
