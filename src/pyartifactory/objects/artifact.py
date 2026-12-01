from __future__ import annotations

import builtins
import logging
import os
import urllib.parse
from collections.abc import Iterator
from pathlib import Path
from typing import Literal, overload

from pydantic import ValidationError
from requests import Response

from pyartifactory.exception import (
    ArtifactNotFoundError,
    ArtifactoryError,
    BadPropertiesError,
    PropertyNotFoundError,
)
from pyartifactory.models.artifact import (
    ArtifactFileInfoResponse,
    ArtifactFolderInfoResponse,
    ArtifactInfoResponse,
    ArtifactListResponse,
    ArtifactPropertiesResponse,
    ArtifactStatsResponse,
    Checksums,
    CopyMoveResult,
)
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import quote_artifact_path

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryArtifact(ArtifactoryObject):
    """Manage files, folders, and their metadata in Artifactory."""

    def _walk(
        self, artifact_path: str, topdown: bool = True
    ) -> Iterator[ArtifactInfoResponse]:
        """Iterate over an artifact tree recursively.

        Args:
            artifact_path: Path to a file or folder in Artifactory.
            topdown: Whether to yield folders before their children.

        Yields:
            Information for each file and folder in the tree.
        """
        info = self.info(artifact_path)
        if not isinstance(info, ArtifactFolderInfoResponse):
            yield info
        else:
            if topdown:
                yield info
            for subdir in (child for child in info.children if child.folder is True):
                yield from self._walk(artifact_path + subdir.uri, topdown=topdown)
            for file in (child for child in info.children if child.folder is not True):
                yield from self._walk(artifact_path + file.uri, topdown=topdown)
            if not topdown:
                yield info

    def info(self, artifact_path: Path | str) -> ArtifactInfoResponse:
        """Retrieve information about a file or folder.

        Args:
            artifact_path: Repository-relative path to the artifact.

        Returns:
            File or folder metadata returned by Artifactory.

        Raises:
            ArtifactNotFoundError: If the artifact does not exist.
        """
        if isinstance(artifact_path, str):
            artifact_path = Path(artifact_path.lstrip("/"))

        try:
            artifact_as_posix = artifact_path.as_posix()
            artifact_as_url = quote_artifact_path(artifact_as_posix)
            response = self._get(f"api/storage/{artifact_as_url}")
            try:
                artifact_info: ArtifactInfoResponse = (
                    ArtifactFolderInfoResponse.model_validate(response.json())
                )
            except ValidationError:
                artifact_info = ArtifactFileInfoResponse.model_validate(response.json())
            return artifact_info
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            raise

    def deploy(
        self,
        local_file_location: Path | str,
        artifact_path: Path | str,
        properties: dict[str, builtins.list[str]] | None = None,
        checksum_enabled: bool = False,
    ) -> ArtifactInfoResponse:
        """Deploy a local file or directory.

        Args:
            local_file_location: Local file or directory to deploy.
            artifact_path: Destination path in Artifactory.
            properties: Optional artifact properties to attach.
            checksum_enabled: Whether to request checksum deployment without
                uploading content.

        Returns:
            Metadata for the deployed artifact.
        """
        local_file = Path(local_file_location)
        artifact_folder = Path(artifact_path)

        if local_file.is_dir():
            for root, _, files in os.walk(local_file.as_posix()):
                new_root = f"{artifact_folder}/{root[len(local_file.as_posix()) :]}"
                for file in files:
                    self.deploy(
                        Path(f"{root}/{file}"),
                        Path(f"{new_root}/{file}"),
                        properties,
                        checksum_enabled,
                    )
        else:
            properties_param_str = ""
            if properties is not None:
                properties_param_str = ";".join(
                    f"{urllib.parse.quote(key, safe='')}={urllib.parse.quote(value, safe='')}"
                    for key, values in properties.items()
                    for value in values
                )
            route = ";".join(
                value
                for value in [
                    quote_artifact_path(artifact_folder.as_posix()),
                    properties_param_str,
                ]
                if value
            )
            artifact_check_sums = Checksums.generate(local_file)
            headers = {
                "X-Checksum-Sha1": artifact_check_sums.sha1,
                "X-Checksum-Sha256": artifact_check_sums.sha256,
                "X-Checksum": artifact_check_sums.md5,
            }
            if checksum_enabled:
                headers["X-Checksum-Deploy"] = "true"
                try:
                    self._put(route=route, headers=headers)
                except ArtifactoryError as error:
                    if error.response is not None and error.response.status_code == 404:
                        message = (
                            f"Artifact {artifact_path} does not exist in Artifactory,"
                            f" content is expected to deploy by checksum"
                        )
                        __LOGGER__.error(message)
                        raise ArtifactNotFoundError(
                            message, response=error.response
                        ) from error
                    raise
            else:
                headers["X-Checksum-Deploy"] = "false"
                with local_file.open("rb") as stream:
                    self._put(route=route, headers=headers, data=stream)

            __LOGGER__.debug(f"Artifact {local_file} successfully deployed")
        return self.info(artifact_folder)

    @staticmethod
    def _get_path_prefix(artifact_path: str) -> str:
        """Return the directory prefix of an artifact path."""
        if artifact_path.startswith("/"):
            artifact_path = artifact_path[1:]
        return artifact_path.rsplit("/", 1)[0] + "/" if "/" in artifact_path else ""

    @staticmethod
    def _remove_prefix(_str: str, prefix: str) -> str:
        """Remove an expected prefix from a string."""
        if _str.startswith(prefix):
            return _str[len(prefix) :]
        raise ValueError(f"Input string, '{_str}', doesn't have the prefix: '{prefix}'")

    @staticmethod
    def _safe_local_path(destination_root: Path, relative_path: str) -> Path:
        """Resolve a download path and ensure it stays below its destination.

        Args:
            destination_root: Root directory selected by the caller.
            relative_path: Server-derived path below the destination.

        Returns:
            The validated absolute local path.

        Raises:
            ValueError: If the path would escape the destination directory.
        """
        resolved_root = destination_root.resolve()
        resolved_path = (resolved_root / relative_path).resolve()
        if not resolved_path.is_relative_to(resolved_root):
            raise ValueError(
                f"Artifact path escapes the download destination: {relative_path}"
            )
        return resolved_path

    def _download(
        self, artifact_path: str, local_directory_path: Path | None = None
    ) -> Path:
        """Download one artifact file into a local directory."""
        local_filename = artifact_path.split("/")[-1]

        if local_directory_path:
            local_directory_path.mkdir(parents=True, exist_ok=True)
            local_file_full_path = local_directory_path / local_filename
        else:
            local_file_full_path = Path(local_filename)

        with local_file_full_path.open("wb") as file:
            for chunk in self.stream(artifact_path):
                file.write(chunk)
        __LOGGER__.debug(f"Artifact {local_filename} successfully downloaded")
        return local_file_full_path

    def stream(self, artifact_path: str, chunk_size: int = 8192) -> Iterator[bytes]:
        """Stream an artifact file in byte chunks.

        Args:
            artifact_path: Repository-relative path to the file.
            chunk_size: Maximum size of each returned chunk.

        Returns:
            An iterator of non-empty byte chunks.
        """
        artifact_path_url = quote_artifact_path(artifact_path)
        # Filter out keep-alive new chunks with a filter function
        return filter(
            lambda chunk: chunk,
            self._get(f"{artifact_path_url}", stream=True).iter_content(
                chunk_size=chunk_size
            ),
        )

    def download(self, artifact_path: str, local_directory_path: str = ".") -> Path:
        """Download an artifact file or directory.

        Args:
            artifact_path: Repository-relative path to download.
            local_directory_path: Local destination directory.

        Returns:
            The downloaded file or directory path.

        Raises:
            ValueError: If server metadata attempts to escape the destination.
        """
        artifact_path = artifact_path.rstrip("/")
        basename = artifact_path.split("/")[-1]
        prefix = self._get_path_prefix(artifact_path)
        destination_root = Path(local_directory_path).resolve()
        for art in self._walk(artifact_path):
            full_path = art.repo + art.path
            local_artifact_path = self._remove_prefix(full_path, prefix)
            local_path = self._safe_local_path(destination_root, local_artifact_path)
            if isinstance(art, ArtifactFolderInfoResponse):
                local_path.mkdir(parents=True, exist_ok=True)
            else:
                self._download(full_path, local_path.parent)
        return self._safe_local_path(destination_root, basename)

    def list(
        self,
        artifact_path: str,
        recursive: bool = True,
        depth: int | None = None,
        list_folders: bool = True,
    ) -> ArtifactListResponse:
        """List files and folders below an artifact path.

        Args:
            artifact_path: Repository-relative folder path.
            recursive: Whether to recursively retrieve children.
            depth: Optional maximum traversal depth.
            list_folders: Whether to include folders in the response.

        Returns:
            The matching artifact entries.

        Raises:
            ArtifactNotFoundError: If the requested folder does not exist.
        """
        try:
            params = {"deep": int(recursive), "listFolders": int(list_folders)}
            if depth is not None:
                params.update(depth=depth)
            response = self._get(
                f"api/storage/{quote_artifact_path(artifact_path)}?list", params=params
            )
            artifact_list: ArtifactListResponse = ArtifactListResponse.model_validate(
                response.json()
            )
            return artifact_list
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            raise

    def _format_properties(self, properties: dict[str, builtins.list[str]]) -> str:
        """Format artifact properties for the storage API."""
        properties_param_str = ""
        for property_name, property_values in properties.items():
            values_str = ",".join(property_values)
            properties_param_str += f"{property_name}={values_str};"
        return properties_param_str.rstrip(";")

    def properties(
        self, artifact_path: str, properties: builtins.list[str] | None = None
    ) -> ArtifactPropertiesResponse:
        """Retrieve artifact properties.

        Args:
            artifact_path: Repository-relative artifact path.
            properties: Optional property names to retrieve.

        Returns:
            The requested artifact properties.

        Raises:
            PropertyNotFoundError: If Artifactory cannot find the properties.
        """
        if properties is None:
            properties = []
        artifact_path = artifact_path.lstrip("/")
        try:
            response = self._get(
                f"api/storage/{quote_artifact_path(artifact_path)}",
                params={"properties": ",".join(properties)},
            )
            __LOGGER__.debug(
                f"Properties for artifact {artifact_path} successfully retrieved"
            )
            return ArtifactPropertiesResponse(**response.json())
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                raise PropertyNotFoundError(
                    f"Properties {properties} were not found on artifact {artifact_path}",
                    response=error.response,
                ) from error
            raise

    def set_properties(
        self,
        artifact_path: str,
        properties: dict[str, builtins.list[str]],
        recursive: bool = True,
    ) -> ArtifactPropertiesResponse:
        """Replace properties on an artifact.

        Args:
            artifact_path: Repository-relative file or folder path.
            properties: Property values to set.
            recursive: Whether to apply properties to descendants.

        Returns:
            The current artifact properties after the update.

        Raises:
            ArtifactNotFoundError: If the artifact does not exist.
            BadPropertiesError: If a property contains forbidden characters.
        """
        artifact_path = artifact_path.lstrip("/")
        properties_param_str = self._format_properties(properties)
        try:
            self._put(
                f"api/storage/{quote_artifact_path(artifact_path)}",
                params={
                    "recursive": int(recursive),
                    "properties": properties_param_str,
                },
            )
            __LOGGER__.debug(
                f"Properties for artifact {artifact_path} successfully set"
            )
            return self.properties(artifact_path)
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            if isinstance(http_response, Response) and http_response.status_code == 400:
                __LOGGER__.error(
                    "A property value includes forbidden special characters"
                )
                raise BadPropertiesError(
                    "A property value includes forbidden special characters"
                )
            raise

    def update_properties(
        self,
        artifact_path: str,
        properties: dict[str, builtins.list[str]],
        recursive: bool = True,
    ) -> ArtifactPropertiesResponse:
        """Patch properties on an artifact.

        Args:
            artifact_path: Repository-relative file or folder path.
            properties: Property values to update.
            recursive: Whether to apply properties to descendants.

        Returns:
            The current artifact properties after the update.
        """
        artifact_path = artifact_path.lstrip("/")
        try:
            self._patch(
                f"api/metadata/{quote_artifact_path(artifact_path)}",
                params={"recursiveProperties": int(recursive)},
                headers={"Content-Type": "application/json"},
                json={"props": properties},
            )
            __LOGGER__.debug(
                f"Properties for artifact {artifact_path} successfully updated"
            )
            return self.properties(artifact_path)
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code == 400:
                __LOGGER__.error(
                    f"Error updating properties for artifact {artifact_path}"
                )
                raise ArtifactoryError(
                    "Error updating artifact properties", response=error.response
                ) from error
            raise

    def stats(self, artifact_path: str) -> ArtifactStatsResponse:
        """Retrieve download statistics for an artifact."""
        artifact_path = artifact_path.lstrip("/")
        response = self._get(f"api/storage/{quote_artifact_path(artifact_path)}?stats")
        __LOGGER__.debug(
            f"Statistics for artifact {artifact_path} successfully retrieved"
        )
        return ArtifactStatsResponse(**response.json())

    @overload
    def copy(
        self,
        artifact_current_path: str,
        artifact_new_path: str,
        dryrun: Literal[False] = False,
    ) -> ArtifactInfoResponse: ...

    @overload
    def copy(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[True]
    ) -> CopyMoveResult: ...

    def copy(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: bool = False
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Copy an artifact or preview the operation with a dry run."""
        return self._copy_or_move(
            "copy", artifact_current_path, artifact_new_path, dryrun
        )

    @overload
    def move(
        self,
        artifact_current_path: str,
        artifact_new_path: str,
        dryrun: Literal[False] = False,
    ) -> ArtifactInfoResponse: ...

    @overload
    def move(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[True]
    ) -> CopyMoveResult: ...

    def move(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: bool = False
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Move an artifact or preview the operation with a dry run."""
        return self._copy_or_move(
            "move", artifact_current_path, artifact_new_path, dryrun
        )

    def _copy_or_move(
        self,
        operation: Literal["copy", "move"],
        artifact_current_path: str,
        artifact_new_path: str,
        dryrun: bool,
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Run a copy or move operation and validate its server messages."""
        current_path = artifact_current_path.lstrip("/")
        new_path = artifact_new_path.lstrip("/")
        response = self._post(
            f"api/{operation}/{quote_artifact_path(current_path)}",
            params={"to": f"/{new_path}", "dry": int(dryrun)},
        )
        result = (
            CopyMoveResult.model_validate(response.json())
            if response.content
            else CopyMoveResult(messages=[])
        )
        error_messages = [
            message.message
            for message in result.messages
            if message.level.upper() == "ERROR"
        ]
        if error_messages:
            raise ArtifactoryError("; ".join(error_messages), response=response)
        past_tense = "copied" if operation == "copy" else "moved"
        __LOGGER__.debug(
            f"Artifact {current_path} successfully {past_tense} to {new_path}"
        )
        if dryrun:
            return result
        return self.info(new_path)

    def delete(self, artifact_path: str) -> None:
        """Delete an artifact file or folder."""
        artifact_path = artifact_path.lstrip("/")
        self._delete(quote_artifact_path(artifact_path))
        __LOGGER__.debug(f"Artifact {artifact_path} successfully deleted")
