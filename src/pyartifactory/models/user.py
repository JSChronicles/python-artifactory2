"""
Definition of all user related models.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import AliasChoices, BaseModel, ConfigDict, EmailStr, Field, SecretStr


class SimpleUser(BaseModel):
    """Models a simple user."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(validation_alias=AliasChoices("username", "name"), serialization_alias="username")
    uri: str
    realm: str | None = None
    status: str | None = None


class BaseUserModel(BaseModel):
    """
    Models a base user.
    https://www.jfrog.com/confluence/display/JFROG/Security+Configuration+JSON#SecurityConfigurationJSON-application/vnd.org.jfrog.artifactory.security.User+json
    """

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(validation_alias=AliasChoices("username", "name"), serialization_alias="username")
    admin: bool | None = False
    profileUpdatable: bool | None = Field(
        default=True,
        validation_alias=AliasChoices("profile_updatable", "profileUpdatable"),
        serialization_alias="profile_updatable",
    )
    disableUIAccess: bool | None = Field(
        default=False,
        validation_alias=AliasChoices("disable_ui_access", "disableUIAccess"),
        serialization_alias="disable_ui_access",
    )
    internalPasswordDisabled: bool | None = Field(
        default=False,
        validation_alias=AliasChoices("internal_password_disabled", "internalPasswordDisabled"),
        serialization_alias="internal_password_disabled",
    )
    groups: list[str] | None = None


class NewUser(BaseUserModel):
    """Models a new user."""

    email: EmailStr
    password: SecretStr


class User(BaseUserModel):
    """Models a user."""

    email: EmailStr | None = None
    password: SecretStr | None = None


class UserResponse(BaseUserModel):
    """Models a user response."""

    email: EmailStr
    lastLoggedIn: datetime | None = Field(
        default=None,
        validation_alias=AliasChoices("last_logged_in", "lastLoggedIn"),
        serialization_alias="last_logged_in",
    )
    realm: str | None = None
    status: str | None = None
    effectiveAdmin: bool | None = Field(default=None, validation_alias="effective_admin")
    passwordExpired: bool | None = Field(default=None, validation_alias="password_expired")
    passwordLastModified: datetime | None = Field(default=None, validation_alias="password_last_modified")
