from __future__ import annotations

import builtins
import logging
from typing import overload

from requests import HTTPError, Response, Session

from pyartifactory.exception import ArtifactoryError, PermissionAlreadyExistsError, PermissionNotFoundError
from pyartifactory.models import AnyPermission
from pyartifactory.models.auth import AuthModel
from pyartifactory.models.permission import Permission, PermissionV2, SimplePermission
from pyartifactory.objects.object import ArtifactoryObject

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryPermission(ArtifactoryObject):
    """Manage Artifactory permission targets."""

    def __init__(self, artifactory: AuthModel, session: Session | None = None) -> None:
        """Initialize a permission API client.

        Args:
            artifactory: Validated connection and authentication settings.
            session: Optional shared requests session.
        """
        super().__init__(artifactory, session)
        self._uri = "v2/security/permissions" if self._api_version == 2 else "security/permissions"

    @overload
    def create(self, permission: Permission) -> Permission: ...

    @overload
    def create(self, permission: PermissionV2) -> PermissionV2: ...

    def create(self, permission: AnyPermission) -> AnyPermission:
        """Create an Artifactory permission target.

        Args:
            permission: Version 1 or version 2 permission configuration.

        Returns:
            The created permission returned by Artifactory.

        Raises:
            PermissionAlreadyExistsError: If the permission already exists.
        """
        permission_name = permission.name
        try:
            self.get(permission_name)
            __LOGGER__.debug(f"Permission {permission_name} already exists")
            raise PermissionAlreadyExistsError(f"Permission {permission_name} already exists")
        except PermissionNotFoundError:
            self._put(f"api/{self._uri}/{permission_name}", json=permission.model_dump(by_alias=True))
            __LOGGER__.debug(f"Permission {permission_name} successfully created")
            return self.get(permission_name)

    def get(self, permission_name: str) -> AnyPermission:
        """Retrieve an Artifactory permission target.

        Args:
            permission_name: Name of the permission to retrieve.

        Returns:
            A version 1 or version 2 permission model, matching the configured
            permission API version.

        Raises:
            PermissionNotFoundError: If the permission does not exist.
            ArtifactoryError: If Artifactory returns another HTTP error.
        """
        try:
            response = self._get(f"api/{self._uri}/{permission_name}")
            __LOGGER__.debug(f"Permission {permission_name} found")
            return (
                Permission(**response.json()) if self._artifactory.api_version == 1 else PermissionV2(**response.json())
            )
        except HTTPError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code in (404, 400):
                __LOGGER__.debug(f"Permission {permission_name} does not exist")
                raise PermissionNotFoundError(f"Permission {permission_name} does not exist")
            raise ArtifactoryError.from_http_error(error) from error

    def list(self) -> builtins.list[SimplePermission]:
        """List all Artifactory permission targets.

        Returns:
            Summaries of the available permissions.
        """
        response = self._get(f"api/{self._uri}")
        __LOGGER__.debug("List all permissions successful")
        return [SimplePermission(**permission) for permission in response.json()]

    @overload
    def update(self, permission: Permission) -> Permission: ...

    @overload
    def update(self, permission: PermissionV2) -> PermissionV2: ...

    def update(self, permission: AnyPermission) -> AnyPermission:
        """Update an Artifactory permission target.

        Args:
            permission: Updated version 1 or version 2 permission configuration.

        Returns:
            The updated permission returned by Artifactory.
        """
        permission_name = permission.name
        self._put(f"api/{self._uri}/{permission_name}", json=permission.model_dump(by_alias=True))
        __LOGGER__.debug(f"Permission {permission_name} successfully updated")
        return self.get(permission_name)

    def delete(self, permission_name: str) -> None:
        """Delete an Artifactory permission target.

        Args:
            permission_name: Name of the permission to delete.

        Raises:
            PermissionNotFoundError: If the permission does not exist.
        """
        self.get(permission_name)
        self._delete(f"api/{self._uri}/{permission_name}")
        __LOGGER__.debug(f"Permission {permission_name} successfully deleted")
