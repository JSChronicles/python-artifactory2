"""Clients for Artifactory search APIs."""

from __future__ import annotations

import re

from pyartifactory.models.search import AqlResult, DependencyBuildsResult
from pyartifactory.objects.object import ArtifactoryObject

_SHA1_PATTERN = re.compile(r"^[0-9a-fA-F]{40}$")


class ArtifactorySearch(ArtifactoryObject):
    """Run AQL and supported structured Artifactory searches."""

    def aql(self, query: str) -> AqlResult:
        """Execute an Artifactory Query Language query.

        Args:
            query: Complete AQL expression.

        Returns:
            The AQL result and optional range metadata.

        Raises:
            ValueError: If the query is empty.
        """
        if not query.strip():
            raise ValueError("AQL query must not be empty")
        response = self._post(
            "api/search/aql", data=query, headers={"Content-Type": "text/plain"}
        )
        return AqlResult.model_validate(response.json())

    def dependency_builds(self, sha1: str) -> DependencyBuildsResult:
        """Find builds containing an artifact with the given SHA-1 checksum.

        Args:
            sha1: Full 40-character hexadecimal SHA-1 checksum.

        Returns:
            Builds containing the artifact as a dependency.

        Raises:
            ValueError: If the checksum is not a complete SHA-1 value.
        """
        if not _SHA1_PATTERN.fullmatch(sha1):
            raise ValueError("sha1 must be a 40-character hexadecimal checksum")
        response = self._get("api/search/dependency", params={"sha1": sha1.lower()})
        return DependencyBuildsResult.model_validate(response.json())
