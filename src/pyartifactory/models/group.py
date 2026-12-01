"""
Definition of all group models.
"""

from __future__ import annotations

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class Group(BaseModel):
    """Models a group."""

    model_config = ConfigDict(populate_by_name=True)

    name: str
    description: str | None = None
    autoJoin: bool = Field(
        default=False, validation_alias=AliasChoices("auto_join", "autoJoin"), serialization_alias="auto_join"
    )
    adminPrivileges: bool = Field(
        default=False,
        validation_alias=AliasChoices("admin_privileges", "adminPrivileges"),
        serialization_alias="admin_privileges",
    )
    realm: str | None = None
    externalId: str | None = Field(
        default=None, validation_alias=AliasChoices("external_id", "externalId"), serialization_alias="external_id"
    )
    watchManager: bool = Field(
        default=False,
        validation_alias=AliasChoices("watch_manager", "watchManager"),
        serialization_alias="watch_manager",
    )
    policyManager: bool = Field(
        default=False,
        validation_alias=AliasChoices("policy_manager", "policyManager"),
        serialization_alias="policy_manager",
    )
    policyViewer: bool = Field(
        default=False,
        validation_alias=AliasChoices("policy_viewer", "policyViewer"),
        serialization_alias="policy_viewer",
    )
    reportsManager: bool = Field(
        default=False,
        validation_alias=AliasChoices("reports_manager", "reportsManager"),
        serialization_alias="reports_manager",
    )
    manageResources: bool = Field(
        default=False, validation_alias="manage_resources", serialization_alias="manage_resources"
    )
    manageWebhook: bool = Field(default=False, validation_alias="manage_webhook", serialization_alias="manage_webhook")
    userNames: list[str] | None = Field(
        default=None, validation_alias=AliasChoices("members", "userNames"), serialization_alias="members"
    )


class SimpleGroup(BaseModel):
    """Models a simple group."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(validation_alias=AliasChoices("group_name", "name"), serialization_alias="group_name")
    uri: str
