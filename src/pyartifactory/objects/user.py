"""Client for the JFrog Access users API v2."""

from __future__ import annotations

import builtins
import logging

from pyartifactory.exception import (
    ArtifactoryError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from pyartifactory.models.user import NewUser, SimpleUser, User, UserResponse
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryUser(ArtifactoryObject):
    """Manage JFrog Access users."""

    _uri = "access/api/v2/users"

    def create(self, user: NewUser) -> UserResponse:
        """Create an Access user."""
        data = user.model_dump(by_alias=True, exclude_none=True)
        data["password"] = user.password.get_secret_value()
        try:
            response = self._post(self._uri, json=data)
        except ArtifactoryError as error:
            if error.status_code == 409:
                raise UserAlreadyExistsError(
                    f"User {user.name} already exists", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"User {user.name} successfully created")
        return UserResponse.model_validate(response.json())

    def get(self, name: str) -> UserResponse:
        """Retrieve an Access user by username."""
        encoded_name = quote_path_segment(name)
        try:
            response = self._get(f"{self._uri}/{encoded_name}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise UserNotFoundError(
                    f"User {name} does not exist", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"User {name} found")
        return UserResponse.model_validate(response.json())

    def list(self) -> builtins.list[SimpleUser]:
        """List all Access users, following cursor pagination."""
        users: list[SimpleUser] = []
        cursor: str | None = None
        while True:
            params: dict[str, str | int] = {"limit": 1000}
            if cursor:
                params["cursor"] = cursor
            response_data = self._get(self._uri, params=params).json()
            users.extend(
                SimpleUser.model_validate(user)
                for user in response_data.get("users", [])
            )
            cursor = response_data.get("cursor")
            if not cursor:
                break
        __LOGGER__.debug("List all users successful")
        return users

    def update(self, user: User | UserResponse) -> UserResponse:
        """Partially update an Access user and optionally replace its groups."""
        username = user.name
        encoded_username = quote_path_segment(username)
        current = self.get(username)
        data = user.model_dump(
            by_alias=True,
            exclude={
                "name",
                "groups",
                "last_logged_in",
                "realm",
                "status",
                "effective_admin",
                "password_expired",
                "password_last_modified",
            },
            exclude_none=True,
            exclude_unset=True,
        )
        password = getattr(user, "password", None)
        if password is not None:
            data["password"] = password.get_secret_value()
        if data:
            self._patch(f"{self._uri}/{encoded_username}", json=data)
        if user.groups is not None:
            current_groups = set(current.groups or [])
            requested_groups = set(user.groups)
            self._patch(
                f"{self._uri}/{encoded_username}/groups",
                json={
                    "add": sorted(requested_groups - current_groups),
                    "remove": sorted(current_groups - requested_groups),
                },
            )
        __LOGGER__.debug(f"User {username} successfully updated")
        return self.get(username)

    def delete(self, name: str) -> None:
        """Delete an Access user."""
        try:
            self._delete(f"{self._uri}/{quote_path_segment(name)}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise UserNotFoundError(
                    f"User {name} does not exist", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"User {name} successfully deleted")

    def unlock(self, name: str) -> None:
        """Unlock an Access user."""
        try:
            self._post(f"{self._uri}/{quote_path_segment(name)}/unlock")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise UserNotFoundError(
                    f"User {name} does not exist", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"User {name} successfully unlocked")
