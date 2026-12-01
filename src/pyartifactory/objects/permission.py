"""Client for the JFrog Access permissions API v2."""

from __future__ import annotations

import builtins
import logging

from pyartifactory.exception import (
    ArtifactoryError,
    PermissionAlreadyExistsError,
    PermissionNotFoundError,
)
from pyartifactory.models.permission import PermissionV2, SimplePermission
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryPermission(ArtifactoryObject):
    """Manage JFrog Access permissions."""

    _uri = "access/api/v2/permissions"

    def create(self, permission: PermissionV2) -> PermissionV2:
        """Create an Access permission."""
        try:
            response = self._post(
                self._uri, json=permission.model_dump(exclude_none=True)
            )
        except ArtifactoryError as error:
            if error.status_code == 409:
                raise PermissionAlreadyExistsError(
                    f"Permission {permission.name} already exists",
                    response=error.response,
                ) from error
            raise
        __LOGGER__.debug(f"Permission {permission.name} successfully created")
        return PermissionV2.model_validate(response.json())

    def get(self, permission_name: str) -> PermissionV2:
        """Retrieve an Access permission by name."""
        try:
            response = self._get(f"{self._uri}/{quote_path_segment(permission_name)}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise PermissionNotFoundError(
                    f"Permission {permission_name} does not exist",
                    response=error.response,
                ) from error
            raise
        __LOGGER__.debug(f"Permission {permission_name} found")
        return PermissionV2.model_validate(response.json())

    def list(self) -> builtins.list[SimplePermission]:
        """List all Access permissions, following cursor pagination."""
        permissions: list[SimplePermission] = []
        cursor: str | None = None
        while True:
            params: dict[str, str | int] = {"limit": 1000}
            if cursor:
                params["cursor"] = cursor
            response_data = self._get(self._uri, params=params).json()
            permissions.extend(
                SimplePermission.model_validate(permission)
                for permission in response_data.get("permissions", [])
            )
            cursor = response_data.get("cursor")
            if not cursor:
                break
        __LOGGER__.debug("List all permissions successful")
        return permissions

    def update(self, permission: PermissionV2) -> PermissionV2:
        """Replace an existing Access permission."""
        try:
            response = self._put(
                f"{self._uri}/{quote_path_segment(permission.name)}",
                json=permission.model_dump(exclude_none=True),
            )
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise PermissionNotFoundError(
                    f"Permission {permission.name} does not exist",
                    response=error.response,
                ) from error
            raise
        __LOGGER__.debug(f"Permission {permission.name} successfully updated")
        if response.content:
            return PermissionV2.model_validate(response.json())
        return self.get(permission.name)

    def delete(self, permission_name: str) -> None:
        """Delete an Access permission."""
        try:
            self._delete(f"{self._uri}/{quote_path_segment(permission_name)}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise PermissionNotFoundError(
                    f"Permission {permission_name} does not exist",
                    response=error.response,
                ) from error
            raise
        __LOGGER__.debug(f"Permission {permission_name} successfully deleted")
