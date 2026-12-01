"""
Definition of all auth models.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, SecretStr


class AuthModel(BaseModel):
    """Models an auth response."""

    url: str
    auth: tuple[str, SecretStr] | None = None
    access_token: str | None = None
    verify: bool | str = True
    cert: str | None = None
    platform_url: str | None = None
    timeout: int | None = None


class ApiKeyModel(BaseModel):
    """Models an api key."""

    model_config = ConfigDict(validate_by_alias=True, validate_by_name=True)

    api_key: SecretStr = Field(alias="apiKey")


class PasswordModel(BaseModel):
    """Models a password."""

    password: SecretStr


class AccessTokenModel(BaseModel):
    """Model an access token."""

    access_token: str
    expires_in: int | None = 3600
    scope: str
    refresh_token: str | None = None
    token_type: str
