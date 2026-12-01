"""Models for the JFrog Access permissions API v2."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class PermissionAction(str, Enum):
    """Actions supported by Access permission resources."""

    read = "READ"
    annotate = "ANNOTATE"
    write = "WRITE"
    delete = "DELETE"
    manage = "MANAGE"
    distribute = "DISTRIBUTE"
    managed_xray_metadata = "MANAGED_XRAY_METADATA"


class PermissionActions(BaseModel):
    """User and group action grants for a permission resource."""

    users: dict[str, list[PermissionAction]] = Field(default_factory=dict)
    groups: dict[str, list[PermissionAction]] = Field(default_factory=dict)


class PermissionTarget(BaseModel):
    """Patterns and attributes selecting a permission target."""

    include_patterns: list[str] = Field(default_factory=lambda: ["**"])
    exclude_patterns: list[str] = Field(default_factory=list)
    include_attributes: dict[str, list[str]] = Field(default_factory=dict)
    exclude_attributes: dict[str, list[str]] = Field(default_factory=dict)


class PermissionResource(BaseModel):
    """Actions and targets for one permission resource type."""

    actions: PermissionActions = Field(default_factory=PermissionActions)
    targets: dict[str, PermissionTarget] = Field(default_factory=dict)


class PermissionResources(BaseModel):
    """Resources controlled by an Access permission."""

    artifact: PermissionResource | None = None
    build: PermissionResource | None = None
    release_bundle: PermissionResource | None = None


class PermissionV2(BaseModel):
    """Models an Access API v2 permission."""

    name: str
    description: str | None = None
    resources: PermissionResources
    created_by: str | None = None
    modified_by: str | None = None


class SimplePermission(BaseModel):
    """Models a permission list entry."""

    name: str
    uri: str


Permission = PermissionV2
