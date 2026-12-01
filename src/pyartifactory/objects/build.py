from __future__ import annotations

import logging
from typing import Never

from requests import Response

from pyartifactory.exception import ArtifactoryError, BuildNotFoundError
from pyartifactory.models.build import (
    BuildCreateRequest,
    BuildDeleteRequest,
    BuildDiffResponse,
    BuildError,
    BuildInfo,
    BuildListResponse,
    BuildPromotionRequest,
    BuildPromotionResult,
    BuildProperties,
    BuildRuns,
)
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryBuild(ArtifactoryObject):
    """Manage Artifactory build information."""

    _uri = "build"

    def get_runs(self, build_name: str) -> BuildRuns:
        """Retrieve the runs for a build.

        Args:
            build_name: Name of the build to retrieve.

        Returns:
            The available build runs.
        """
        try:
            response = self._get(f"api/{self._uri}/{quote_path_segment(build_name)}")
            __LOGGER__.debug(f"Build runs for {build_name} successfully retrieved")
        except ArtifactoryError as error:
            self._raise_exception(error)

        return BuildRuns(**response.json())

    def get(
        self,
        build_name: str,
        build_number: str,
        properties: BuildProperties | None = None,
    ) -> BuildInfo:
        """Retrieve detailed information for one build number.

        Args:
            build_name: Name of the build.
            build_number: Build number to retrieve.
            properties: Optional build-info filters.

        Returns:
            Detailed build information.
        """
        query_params = properties.to_query_params() if properties is not None else {}
        encoded_name = quote_path_segment(build_name)
        encoded_number = quote_path_segment(build_number)
        try:
            response = self._get(
                f"api/{self._uri}/{encoded_name}/{encoded_number}", params=query_params
            )
            __LOGGER__.debug(
                f"Build {build_name}/{build_number} information successfully retrieved"
            )
        except ArtifactoryError as error:
            self._raise_exception(error)

        return BuildInfo(**response.json())

    def create(self, create_build_request: BuildCreateRequest) -> None:
        """Create build information unless the build number already exists."""
        try:
            self.get(create_build_request.name, create_build_request.number)
        except BuildNotFoundError:
            # Other exceptions from get() are forwarded to the caller.
            try:
                # build does not exist, can be created here
                self._put(
                    f"api/{self._uri}",
                    json=create_build_request.model_dump(by_alias=True),
                )
                __LOGGER__.debug(
                    f"Build {create_build_request.number} in {create_build_request.name} successfully created"
                )
            except ArtifactoryError as error:
                self._raise_exception(error)
        else:
            __LOGGER__.error(
                f"Build {create_build_request.number} in {create_build_request.name} already exists"
            )
            raise ArtifactoryError(
                f"Build {create_build_request.number} in {create_build_request.name} already exists"
            )

    def promote(
        self,
        build_name: str,
        build_number: str,
        promotion_request: BuildPromotionRequest,
    ) -> BuildPromotionResult:
        """Promote one build.

        Args:
            build_name: Name of the build to promote.
            build_number: Build number to promote.
            promotion_request: Promotion parameters.

        Returns:
            The promotion result returned by Artifactory.
        """
        encoded_name = quote_path_segment(build_name)
        encoded_number = quote_path_segment(build_number)
        try:
            self._get(f"api/{self._uri}/{encoded_name}/{encoded_number}")
        except ArtifactoryError as error:
            self._raise_exception(error)
        else:
            try:
                response = self._post(
                    f"api/{self._uri}/promote/{encoded_name}/{encoded_number}",
                    json=promotion_request.model_dump(by_alias=True),
                )
                __LOGGER__.debug(
                    f"Build {build_number} in {build_name} promoted from "
                    f"{promotion_request.source_repo} to {promotion_request.target_repo}"
                )
            except ArtifactoryError as error:
                self._raise_exception(error)

        return BuildPromotionResult(**response.json())

    def list(self) -> BuildListResponse:
        """List all builds."""
        response = self._get(f"api/{self._uri}")
        __LOGGER__.debug("List all builds successful")
        return BuildListResponse.model_validate(response.json())

    def delete(self, delete_build: BuildDeleteRequest) -> None:
        """Delete selected build numbers or all runs of a build."""
        try:
            if delete_build.build_numbers:
                for build_number in delete_build.build_numbers:
                    self._get(
                        f"api/{self._uri}/{quote_path_segment(delete_build.build_name)}/"
                        f"{quote_path_segment(build_number)}"
                    )
                # all build numbers exist

            excluded_fields = {"build_numbers"} if delete_build.delete_all else set()
            self._post(
                f"api/{self._uri}/delete",
                json=delete_build.model_dump(by_alias=True, exclude=excluded_fields),
            )

            if delete_build.build_numbers:
                build_numbers = ",".join(delete_build.build_numbers)
                __LOGGER__.debug(
                    f"Builds {build_numbers} deleted from {delete_build.build_name}"
                )
            else:
                __LOGGER__.debug(f"Deleted all builds of {delete_build.build_name}")
        except ArtifactoryError as error:
            self._raise_exception(error)

    def rename(self, build_name: str, new_build_name: str) -> None:
        """Rename a build."""
        encoded_name = quote_path_segment(build_name)
        try:
            self._get(f"api/{self._uri}/{encoded_name}")
        except ArtifactoryError as error:
            self._raise_exception(error)
        else:
            try:
                self._post(
                    f"api/{self._uri}/rename/{encoded_name}",
                    params={"to": new_build_name},
                )
                __LOGGER__.debug(
                    f"Build {build_name} successfully renamed to {new_build_name}"
                )
            except ArtifactoryError as error:
                self._raise_exception(error)

    def diff(
        self, build_name: str, build_number: str, older_build_number: str
    ) -> BuildDiffResponse:
        """Compare two build numbers."""
        try:
            response = self._get(
                f"api/{self._uri}/{quote_path_segment(build_name)}/{quote_path_segment(build_number)}",
                params={"diff": older_build_number},
            )
            __LOGGER__.debug(
                f"Build diff successfully retrieved between {build_number} and {older_build_number}"
            )
        except ArtifactoryError as error:
            self._raise_exception(error)

        return BuildDiffResponse(**response.json())

    def _raise_exception(self, error: ArtifactoryError) -> Never:
        """Translate structured build failures without masking unknown responses."""
        http_response: Response | None = error.response
        if http_response is None:
            raise error
        try:
            build_error = BuildError.model_validate(http_response.json())
        except TypeError, ValueError:
            raise error
        message = build_error.to_error_message()
        if http_response.status_code == 404:
            raise BuildNotFoundError(message, response=http_response) from error
        raise ArtifactoryError(message, response=http_response) from error
