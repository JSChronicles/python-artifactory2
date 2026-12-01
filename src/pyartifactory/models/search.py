"""Models for Artifactory search APIs."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class AqlRange(BaseModel):
    """Pagination metadata returned by an AQL query."""

    start_pos: int | None = None
    end_pos: int | None = None
    total: int | None = None


class AqlResult(BaseModel):
    """Result returned by the Artifactory Query Language endpoint."""

    results: list[dict[str, Any]]
    range: AqlRange | None = None


class DependencyBuild(BaseModel):
    """A build containing the requested artifact as a dependency."""

    uri: str


class DependencyBuildsResult(BaseModel):
    """Builds containing an artifact identified by SHA-1."""

    results: list[DependencyBuild]
