"""
Definition of all group models.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Group(BaseModel):
    """Models a group."""

    model_config = ConfigDict(populate_by_name=True)

    name: str
    description: str | None = None
    auto_join: bool = False
    admin_privileges: bool = False
    realm: str | None = None
    external_id: str | None = None
    watch_manager: bool = False
    policy_manager: bool = False
    policy_viewer: bool = False
    reports_manager: bool = False
    manage_resources: bool = False
    manage_webhook: bool = False
    members: list[str] | None = None


class SimpleGroup(BaseModel):
    """Models a simple group."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(alias="group_name")
    uri: str
