"""Client for the JFrog Access groups API v2."""

from __future__ import annotations

import builtins
import logging

from pyartifactory.exception import (
    ArtifactoryError,
    GroupAlreadyExistsError,
    GroupNotFoundError,
)
from pyartifactory.models.group import Group, SimpleGroup
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryGroup(ArtifactoryObject):
    """Manage JFrog Access groups."""

    _uri = "access/api/v2/groups"

    def create(self, group: Group) -> Group:
        """Create an Access group."""
        try:
            response = self._post(
                self._uri, json=group.model_dump(by_alias=True, exclude_none=True)
            )
        except ArtifactoryError as error:
            if error.status_code == 409:
                raise GroupAlreadyExistsError(
                    f"Group {group.name} already exists", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"Group {group.name} successfully created")
        return Group.model_validate(response.json())

    def get(self, name: str) -> Group:
        """Retrieve an Access group and its members."""
        try:
            response = self._get(f"{self._uri}/{quote_path_segment(name)}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise GroupNotFoundError(
                    f"Group {name} does not exist", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"Group {name} found")
        return Group.model_validate(response.json())

    def list(self) -> builtins.list[SimpleGroup]:
        """List all Access groups, following cursor pagination."""
        groups: list[SimpleGroup] = []
        cursor: str | None = None
        while True:
            params: dict[str, str | int] = {"limit": 1000}
            if cursor:
                params["cursor"] = cursor
            response_data = self._get(self._uri, params=params).json()
            groups.extend(
                SimpleGroup.model_validate(group)
                for group in response_data.get("groups", [])
            )
            cursor = response_data.get("cursor")
            if not cursor:
                break
        __LOGGER__.debug("List all groups successful")
        return groups

    def update(self, group: Group) -> Group:
        """Partially update an Access group and optionally replace its members."""
        group_name = group.name
        encoded_group_name = quote_path_segment(group_name)
        current = self.get(group_name)
        data = group.model_dump(
            by_alias=True,
            exclude={"name", "members", "realm"},
            exclude_none=True,
            exclude_unset=True,
        )
        if data:
            self._patch(f"{self._uri}/{encoded_group_name}", json=data)
        if group.members is not None:
            current_members = set(current.members or [])
            requested_members = set(group.members)
            self._patch(
                f"{self._uri}/{encoded_group_name}/members",
                json={
                    "add": sorted(requested_members - current_members),
                    "remove": sorted(current_members - requested_members),
                },
            )
        __LOGGER__.debug(f"Group {group_name} successfully updated")
        return self.get(group_name)

    def delete(self, name: str) -> None:
        """Delete an Access group."""
        try:
            self._delete(f"{self._uri}/{quote_path_segment(name)}")
        except ArtifactoryError as error:
            if error.status_code == 404:
                raise GroupNotFoundError(
                    f"Group {name} does not exist", response=error.response
                ) from error
            raise
        __LOGGER__.debug(f"Group {name} successfully deleted")
