from __future__ import annotations

import builtins
import logging

from requests import HTTPError, Response

from pyartifactory.exception import ArtifactoryError, GroupAlreadyExistsError, GroupNotFoundError
from pyartifactory.models.group import Group
from pyartifactory.objects.object import ArtifactoryObject

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryGroup(ArtifactoryObject):
    """Manage Artifactory groups."""

    _uri = "security/groups"

    def create(self, group: Group) -> Group:
        """Create an Artifactory group.

        Args:
            group: Group configuration to create.

        Returns:
            The created group returned by Artifactory.

        Raises:
            GroupAlreadyExistsError: If a group with the same name already exists.
        """
        group_name = group.name
        try:
            self.get(group_name)
            __LOGGER__.error(f"Group {group_name} already exists")
            raise GroupAlreadyExistsError(f"Group {group_name} already exists")
        except GroupNotFoundError:
            self._put(f"api/{self._uri}/{group_name}", json=group.model_dump())
            __LOGGER__.debug(f"Group {group_name} successfully created")
            return self.get(group.name)

    def get(self, name: str) -> Group:
        """Retrieve an Artifactory group and its users.

        Args:
            name: Name of the group to retrieve.

        Returns:
            The requested group.

        Raises:
            GroupNotFoundError: If the group does not exist.
            ArtifactoryError: If Artifactory returns another HTTP error.
        """
        try:
            response = self._get(f"api/{self._uri}/{name}", params={"includeUsers": True})
            __LOGGER__.debug(f"Group {name} found")
            return Group(**response.json())
        except HTTPError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code in (404, 400):
                __LOGGER__.debug(f"Group {name} does not exist")
                raise GroupNotFoundError(f"Group {name} does not exist")
            raise ArtifactoryError.from_http_error(error) from error

    def list(self) -> builtins.list[Group]:
        """List all Artifactory groups.

        Returns:
            The available groups.
        """
        response = self._get(f"api/{self._uri}")
        __LOGGER__.debug("List all groups successful")
        return [Group(**group) for group in response.json()]

    def update(self, group: Group) -> Group:
        """Update an existing Artifactory group.

        Args:
            group: Updated group configuration.

        Returns:
            The updated group returned by Artifactory.

        Raises:
            GroupNotFoundError: If the group does not exist.
        """
        group_name = group.name
        self.get(group_name)
        self._post(f"api/{self._uri}/{group_name}", json=group.model_dump())
        __LOGGER__.debug(f"Group {group_name} successfully updated")
        return self.get(group_name)

    def delete(self, name: str) -> None:
        """Delete an Artifactory group.

        Args:
            name: Name of the group to delete.

        Raises:
            GroupNotFoundError: If the group does not exist.
        """
        self.get(name)
        self._delete(f"api/{self._uri}/{name}")
        __LOGGER__.debug(f"Group {name} successfully deleted")
