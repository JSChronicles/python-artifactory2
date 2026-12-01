"""
Definition of all build models.
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, Field, model_serializer, model_validator
from pydantic_core import PydanticCustomError


class BuildProperties(BaseModel):
    """Optional filters accepted by the build-info endpoint."""

    started: str | None = None
    diff: str | None = None
    project: str | None = None

    def to_query_params(self) -> dict[str, str]:
        """Return non-empty build filters as request query parameters."""
        return self.model_dump(exclude_none=True)


class SimpleBuild(BaseModel):
    """Models an artifactory single build."""

    uri: str
    lastStarted: str


class BuildListResponse(BaseModel):
    """Models all artifactory builds."""

    uri: str = ""
    builds: list[SimpleBuild] | None = None


class Run(BaseModel):
    """Models an artifactory single build run."""

    uri: str
    started: str


class BuildRuns(BaseModel):
    """Models artifactory build runs."""

    uri: str
    buildsNumbers: list[Run] | None = None


class BuildArtifact(BaseModel):
    """Models artifactory build artifact."""

    type: str | None = None
    sha1: str
    sha256: str
    md5: str
    name: str
    path: str


class BuildModules(BaseModel):
    """Models artifactory's build modules."""

    properties: dict[str, str] | None = None
    type: str | None = None
    id: str
    artifacts: list[BuildArtifact]


class BuildAgent(BaseModel):
    """Identifies the agent that produced a build."""

    name: str = ""
    version: str = ""


class Vcs(BaseModel):
    """Describes source-control metadata associated with a build."""

    revision: str | None = None
    message: str | None = None
    branch: str | None = None
    url: str | None = None


class BuildInfoDetail(BaseModel):
    """Models artifactory buildInfo dict."""

    properties: dict[str, str] | None = None
    version: str = ""
    name: str = ""
    number: str = ""
    buildAgent: BuildAgent = Field(default_factory=BuildAgent)
    agent: BuildAgent = Field(default_factory=BuildAgent)
    started: str = ""
    durationMillis: int = 0
    artifactoryPrincipal: str = ""
    vcs: list[Vcs] | None = None
    modules: list[BuildModules] = Field(default_factory=list)


class BuildInfo(BaseModel):
    """Models artifactory build."""

    uri: str = ""
    buildInfo: BuildInfoDetail = Field(default_factory=BuildInfoDetail)


class BuildPromotionResult(BaseModel):
    """Contains messages returned by a build promotion."""

    messages: list[dict[str, str]] = Field(default_factory=list)


class BuildPromotionRequest(BaseModel):
    """Defines a build-promotion request."""

    status: str = ""
    comment: str = ""
    ciUser: str = ""
    timestamp: str = ""
    dryRun: bool = False
    sourceRepo: str
    targetRepo: str
    copyArtifact: bool = Field(False, alias="copy")
    artifacts: bool = True
    dependencies: bool = False
    scopes: list[str] = Field(default_factory=list)
    properties: dict[str, list[str]] = Field(default_factory=dict)
    failFast: bool = True


class BuildDeleteRequest(BaseModel):
    """Selects build numbers or an entire build for deletion."""

    project: str = ""
    buildName: str
    buildNumbers: list[str] = Field(default_factory=list)
    deleteArtifacts: bool = False
    deleteAll: bool = False

    @model_validator(mode="after")
    def check_numbers_or_delete_all(self) -> Self:
        """Require build numbers or the all-builds flag."""
        if self.buildNumbers or self.deleteAll:
            return self
        raise PydanticCustomError("request_schema_error", "Either buildNumbers or deleteAll must be specified", None)

    @model_serializer()
    def serialize_model(self) -> dict[str, str | bool | list[str]]:
        """Serialize the mutually exclusive build deletion options."""
        d = {
            "project": self.project,
            "buildName": self.buildName,
            "buildNumbers": self.buildNumbers,
            "deleteArtifacts": self.deleteArtifacts,
            "deleteAll": self.deleteAll,
        }
        if self.deleteAll:
            d.pop("buildNumbers")
        return d


class BuildDiffResponseDetail(BaseModel):
    """Groups changed and unchanged entries in a build comparison."""

    updated: list[str] = Field(default_factory=list)
    unchanged: list[str] = Field(default_factory=list)
    removed: list[str] = Field(default_factory=list)
    new: list[str] = Field(default_factory=list)


class BuildDiffResponse(BaseModel):
    """Contains artifact, dependency, and property build differences."""

    artifacts: BuildDiffResponseDetail = Field(default_factory=BuildDiffResponseDetail)
    dependencies: BuildDiffResponseDetail = Field(default_factory=BuildDiffResponseDetail)
    properties: BuildDiffResponseDetail = Field(default_factory=BuildDiffResponseDetail)


class BuildErrorDetail(BaseModel):
    """Describes one Artifactory build error."""

    status: int = 0
    message: str = ""


class BuildError(BaseModel):
    """Contains structured errors returned by build endpoints."""

    errors: list[BuildErrorDetail]

    def to_error_message(self) -> str:
        """Format all build errors as a readable message."""
        return "\n".join(f"Error status: {error.status} - {error.message}" for error in self.errors)


class LicenseControl(BaseModel):
    """Build's license."""

    runChecks: bool | None = None
    includePublishedArtifacts: bool | None = None
    autoDiscover: bool | None = None
    scopesList: str | None = None
    licenseViolationsRecipientsList: str | None = None


class BuildRetention(BaseModel):
    """Build's retention."""

    deleteBuildArtifacts: bool | None = None
    count: int | None = None
    minimumBuildDate: int | None = None
    buildNumbersNotToBeDiscarded: list[str] | None = None


class Artifacts(BaseModel):
    """Build's artifacts."""

    type: str | None = None
    sha1: str | None = None
    md5: str | None = None
    name: str | None = None


class Dependencies(BaseModel):
    """Build's dependency."""

    type: str | None = None
    sha1: str | None = None
    md5: str | None = None
    id: str | None = None
    scopes: list[str] | None = None


class BuildSingleModule(BaseModel):
    """Build's module model."""

    properties: dict[str, str] | None = None
    id: str | None = None
    artifacts: list[Artifacts] | None = None
    dependencies: list[Dependencies] | None = None


class Tracker(BaseModel):
    """Build's issue tracker."""

    name: str | None = None
    version: str | None = None


class AffectedIssue(BaseModel):
    """Build's affected issue."""

    key: str | None = None
    url: str | None = None
    summary: str | None = None
    aggregated: bool | None = None


class Issue(BaseModel):
    """Build's issue."""

    tracker: Tracker | None = None
    aggregateBuildIssues: bool | None = None
    aggregationBuildStatus: str | None = None
    affectedIssues: list[AffectedIssue] | None = None


class BuildCreateRequest(BaseModel):
    """Models artifactory build creation data."""

    properties: dict[str, str] = Field(default_factory=dict)
    version: str = "1.0.1"
    name: str
    number: str
    type: str | None = None
    buildAgent: BuildAgent | None = None
    agent: BuildAgent | None = None
    started: str
    artifactoryPluginVersion: str | None = None
    durationMillis: int | None = None
    artifactoryPrincipal: str | None = None
    url: str | None = None
    vcs: list[Vcs] | None = None
    licenseControl: LicenseControl | None = None
    buildRetention: BuildRetention | None = None
    modules: list[BuildSingleModule] | None = None
    issues: Issue | None = None
