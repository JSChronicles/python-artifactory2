"""
Definition of all user related models.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class SimpleUser(BaseModel):
    """Models a simple user."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(alias="username")
    uri: str
    realm: str | None = None
    status: str | None = None


class BaseUserModel(BaseModel):
    """
    Models a base user.
    https://www.jfrog.com/confluence/display/JFROG/Security+Configuration+JSON#SecurityConfigurationJSON-application/vnd.org.jfrog.artifactory.security.User+json
    """

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(alias="username")
    admin: bool | None = False
    profile_updatable: bool | None = True
    disable_ui_access: bool | None = False
    internal_password_disabled: bool | None = False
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
    last_logged_in: datetime | None = None
    realm: str | None = None
    status: str | None = None
    effective_admin: bool | None = None
    password_expired: bool | None = None
    password_last_modified: datetime | None = None
