"""
Definition of all build models.
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel
from pydantic_core import PydanticCustomError


class BuildModel(BaseModel):
    """Base model translating snake_case attributes to JFrog camelCase keys."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class BuildProperties(BuildModel):
    """Optional filters accepted by the build-info endpoint."""

    started: str | None = None
    diff: str | None = None
    project: str | None = None

    def to_query_params(self) -> dict[str, str]:
        """Return non-empty build filters as request query parameters."""
        return self.model_dump(exclude_none=True)


class SimpleBuild(BuildModel):
    """Models an artifactory single build."""

    uri: str
    last_started: str


class BuildListResponse(BuildModel):
    """Models all artifactory builds."""

    uri: str = ""
    builds: list[SimpleBuild] | None = None


class Run(BuildModel):
    """Models an artifactory single build run."""

    uri: str
    started: str


class BuildRuns(BuildModel):
    """Models artifactory build runs."""

    uri: str
    builds_numbers: list[Run] | None = None


class BuildArtifact(BuildModel):
    """Models artifactory build artifact."""

    type: str | None = None
    sha1: str
    sha256: str
    md5: str
    name: str
    path: str


class BuildModules(BuildModel):
    """Models artifactory's build modules."""

    properties: dict[str, str] | None = None
    type: str | None = None
    id: str
    artifacts: list[BuildArtifact]


class BuildAgent(BuildModel):
    """Identifies the agent that produced a build."""

    name: str = ""
    version: str = ""


class Vcs(BuildModel):
    """Describes source-control metadata associated with a build."""

    revision: str | None = None
    message: str | None = None
    branch: str | None = None
    url: str | None = None


class BuildInfoDetail(BuildModel):
    """Models artifactory buildInfo dict."""

    properties: dict[str, str] | None = None
    version: str = ""
    name: str = ""
    number: str = ""
    build_agent: BuildAgent = Field(default_factory=BuildAgent)
    agent: BuildAgent = Field(default_factory=BuildAgent)
    started: str = ""
    duration_millis: int = 0
    artifactory_principal: str = ""
    vcs: list[Vcs] | None = None
    modules: list[BuildModules] = Field(default_factory=list)


class BuildInfo(BuildModel):
    """Models artifactory build."""

    uri: str = ""
    build_info: BuildInfoDetail = Field(default_factory=BuildInfoDetail)


class BuildPromotionResult(BuildModel):
    """Contains messages returned by a build promotion."""

    messages: list[dict[str, str]] = Field(default_factory=list)


class BuildPromotionRequest(BuildModel):
    """Defines a build-promotion request."""

    status: str = ""
    comment: str = ""
    ci_user: str = ""
    timestamp: str = ""
    dry_run: bool = False
    source_repo: str
    target_repo: str
    copy_artifact: bool = Field(False, alias="copy")
    artifacts: bool = True
    dependencies: bool = False
    scopes: list[str] = Field(default_factory=list)
    properties: dict[str, list[str]] = Field(default_factory=dict)
    fail_fast: bool = True


class BuildDeleteRequest(BuildModel):
    """Selects build numbers or an entire build for deletion."""

    project: str = ""
    build_name: str
    build_numbers: list[str] = Field(default_factory=list)
    delete_artifacts: bool = False
    delete_all: bool = False

    @model_validator(mode="after")
    def check_numbers_or_delete_all(self) -> Self:
        """Require build numbers or the all-builds flag."""
        if self.build_numbers or self.delete_all:
            return self
        raise PydanticCustomError(
            "request_schema_error",
            "Either build_numbers or delete_all must be specified",
            None,
        )


class BuildDiffResponseDetail(BuildModel):
    """Groups changed and unchanged entries in a build comparison."""

    updated: list[str] = Field(default_factory=list)
    unchanged: list[str] = Field(default_factory=list)
    removed: list[str] = Field(default_factory=list)
    new: list[str] = Field(default_factory=list)


class BuildDiffResponse(BuildModel):
    """Contains artifact, dependency, and property build differences."""

    artifacts: BuildDiffResponseDetail = Field(default_factory=BuildDiffResponseDetail)
    dependencies: BuildDiffResponseDetail = Field(
        default_factory=BuildDiffResponseDetail
    )
    properties: BuildDiffResponseDetail = Field(default_factory=BuildDiffResponseDetail)


class BuildErrorDetail(BuildModel):
    """Describes one Artifactory build error."""

    status: int = 0
    message: str = ""


class BuildError(BuildModel):
    """Contains structured errors returned by build endpoints."""

    errors: list[BuildErrorDetail]

    def to_error_message(self) -> str:
        """Format all build errors as a readable message."""
        return "\n".join(
            f"Error status: {error.status} - {error.message}" for error in self.errors
        )


class LicenseControl(BuildModel):
    """Build's license."""

    run_checks: bool | None = None
    include_published_artifacts: bool | None = None
    auto_discover: bool | None = None
    scopes_list: str | None = None
    license_violations_recipients_list: str | None = None


class BuildRetention(BuildModel):
    """Build's retention."""

    delete_build_artifacts: bool | None = None
    count: int | None = None
    minimum_build_date: int | None = None
    build_numbers_not_to_be_discarded: list[str] | None = None


class Artifacts(BuildModel):
    """Build's artifacts."""

    type: str | None = None
    sha1: str | None = None
    md5: str | None = None
    name: str | None = None


class Dependencies(BuildModel):
    """Build's dependency."""

    type: str | None = None
    sha1: str | None = None
    md5: str | None = None
    id: str | None = None
    scopes: list[str] | None = None


class BuildSingleModule(BuildModel):
    """Build's module model."""

    properties: dict[str, str] | None = None
    id: str | None = None
    artifacts: list[Artifacts] | None = None
    dependencies: list[Dependencies] | None = None


class Tracker(BuildModel):
    """Build's issue tracker."""

    name: str | None = None
    version: str | None = None


class AffectedIssue(BuildModel):
    """Build's affected issue."""

    key: str | None = None
    url: str | None = None
    summary: str | None = None
    aggregated: bool | None = None


class Issue(BuildModel):
    """Build's issue."""

    tracker: Tracker | None = None
    aggregate_build_issues: bool | None = None
    aggregation_build_status: str | None = None
    affected_issues: list[AffectedIssue] | None = None


class BuildCreateRequest(BuildModel):
    """Models artifactory build creation data."""

    properties: dict[str, str] = Field(default_factory=dict)
    version: str = "1.0.1"
    name: str
    number: str
    type: str | None = None
    build_agent: BuildAgent | None = None
    agent: BuildAgent | None = None
    started: str
    artifactory_plugin_version: str | None = None
    duration_millis: int | None = None
    artifactory_principal: str | None = None
    url: str | None = None
    vcs: list[Vcs] | None = None
    license_control: LicenseControl | None = None
    build_retention: BuildRetention | None = None
    modules: list[BuildSingleModule] | None = None
    issues: Issue | None = None
