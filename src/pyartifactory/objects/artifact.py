from __future__ import annotations

import logging
import os
import urllib.parse
from collections.abc import Iterator
from pathlib import Path
from typing import Dict, List, Literal, Optional, Union, overload

from pydantic import ValidationError
from requests import Response

from pyartifactory.exception import ArtifactNotFoundError, ArtifactoryError, BadPropertiesError, PropertyNotFoundError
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

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryArtifact(ArtifactoryObject):
    """Models an artifactory artifact."""

    def _walk(self, artifact_path: str, topdown: bool = True) -> Iterator[ArtifactInfoResponse]:
        """Iterate over artifact (file or directory) recursively.

        :param artifact_path: Path to file or folder in Artifactory
        :param topdown: True for a top-down (directory first) traversal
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

    def info(self, artifact_path: Union[Path, str]) -> ArtifactInfoResponse:
        """
        Retrieve information about a file or a folder

        See https://www.jfrog.com/confluence/display/JFROG/Artifactory+REST+API#ArtifactoryRESTAPI-FolderInfo
        and https://www.jfrog.com/confluence/display/JFROG/Artifactory+REST+API#ArtifactoryRESTAPI-FileInfo

        :param artifact_path: Path to file or folder in Artifactory
        """
        if isinstance(artifact_path, str):
            artifact_path = Path(artifact_path.lstrip("/"))

        try:
            artifact_as_posix = artifact_path.as_posix()
            artifact_as_url = urllib.parse.quote(artifact_as_posix)
            response = self._get(f"api/storage/{artifact_as_url}")
            try:
                artifact_info: ArtifactInfoResponse = ArtifactFolderInfoResponse.model_validate(response.json())
            except ValidationError:
                artifact_info = ArtifactFileInfoResponse.model_validate(response.json())
            return artifact_info
        except ArtifactoryError as error:
            http_response: Union[Response, None] = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            raise

    def deploy(
        self,
        local_file_location: Union[Path, str],
        artifact_path: Union[Path, str],
        properties: Optional[Dict[str, List[str]]] = None,
        checksum_enabled: bool = False,
    ) -> ArtifactInfoResponse:
        """
        Deploy a file or directory.
        :param artifact_path: Path to artifactory in Artifactory
        :param local_file_location: Location of the file or folder to deploy
        :param checksum_enabled: Enable checksum generation and use it for validation of the deployment
        """
        local_file = Path(local_file_location)
        artifact_folder = Path(artifact_path)

        if local_file.is_dir():
            for root, _, files in os.walk(local_file.as_posix()):
                new_root = f"{artifact_folder}/{root[len(local_file.as_posix()) :]}"
                for file in files:
                    self.deploy(Path(f"{root}/{file}"), Path(f"{new_root}/{file}"), properties, checksum_enabled)
        else:
            properties_param_str = ""
            if properties is not None:
                properties_param_str = ";".join(f"{k}={value}" for k, values in properties.items() for value in values)
            route = ";".join(s for s in [artifact_folder.as_posix(), properties_param_str] if s)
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
                        raise ArtifactNotFoundError(message, response=error.response) from error
                    raise
            else:
                headers["X-Checksum-Deploy"] = "false"
                with local_file.open("rb") as stream:
                    self._put(route=route, headers=headers, data=stream)

            __LOGGER__.debug(f"Artifact {local_file} successfully deployed")
        return self.info(artifact_folder)

    @staticmethod
    def _get_path_prefix(artifact_path: str):
        if artifact_path.startswith("/"):
            artifact_path = artifact_path[1:]
        return artifact_path.rsplit("/", 1)[0] + "/" if "/" in artifact_path else ""

    @staticmethod
    def _remove_prefix(_str: str, prefix: str) -> str:
        if _str.startswith(prefix):
            return _str[len(prefix) :]
        raise ValueError(f"Input string, '{_str}', doesn't have the prefix: '{prefix}'")

    def _download(self, artifact_path: str, local_directory_path: Optional[Path] = None) -> Path:
        """
        Download artifact (file) into local directory.
        :param artifact_path: Path to file in Artifactory
        :param local_directory_path: Local path to where the artifact will be downloaded
        :return: File name
        """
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
        """
        Open an Iterator stream of an artifact (file).
        :param artifact_path: Path to file in Artifactory
        :param chunk_size: Size of bytes in a chunk
        :return: Iterator of byte chunks
        """
        artifact_path = artifact_path.lstrip("/")

        artifact_path_url = urllib.parse.quote(artifact_path)
        # Filter out keep-alive new chunks with a filter function
        return filter(
            lambda chunk: chunk, self._get(f"{artifact_path_url}", stream=True).iter_content(chunk_size=chunk_size)
        )

    def download(self, artifact_path: str, local_directory_path: str = ".") -> Path:
        """
        Download artifact (file or directory) into local directory.
        :param artifact_path: Path to file or directory in Artifactory
        :param local_directory_path: Local path to where the artifact will be downloaded
        :return: File name
        """
        artifact_path = artifact_path.rstrip("/")
        basename = artifact_path.split("/")[-1]
        prefix = self._get_path_prefix(artifact_path)
        for art in self._walk(artifact_path):
            full_path = art.repo + art.path
            local_artifact_path = self._remove_prefix(full_path, prefix)
            local_path = Path(local_directory_path) / local_artifact_path
            if isinstance(art, ArtifactFolderInfoResponse):
                local_path.mkdir(exist_ok=True)
            else:
                self._download(full_path, local_path.parent)
        return Path(local_directory_path).joinpath(basename)

    def list(
        self, artifact_path: str, recursive: bool = True, depth: Optional[int] = None, list_folders: bool = True
    ) -> ArtifactListResponse:
        """
        Retrieve a list of files or a folders

        See https://www.jfrog.com/confluence/display/JFROG/Artifactory+REST+API#ArtifactoryRESTAPI-FileList

        :param artifact_path: Path to folder in Artifactory
        :param recursive: Recursively retrieve files and folders
        :param depth: The depth to recursively retrieve
        :param list_folders: Whether or not to include folders in the response
        :return: A list of artifacts in Artifactory
        """
        try:
            params = {"deep": int(recursive), "listFolders": int(list_folders)}
            if depth is not None:
                params.update(depth=depth)
            response = self._get(f"api/storage/{artifact_path}?list", params=params)
            artifact_list: ArtifactListResponse = ArtifactListResponse.model_validate(response.json())
            return artifact_list
        except ArtifactoryError as error:
            http_response: Union[Response, None] = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            raise

    def _format_properties(self, properties: Dict[str, List[str]]):
        properties_param_str = ""
        for k, v in properties.items():
            values_str = ",".join(v)
            properties_param_str += f"{k}={values_str};"
        return properties_param_str.rstrip(";")

    def properties(self, artifact_path: str, properties: Optional[List[str]] = None) -> ArtifactPropertiesResponse:
        """
        :param artifact_path: Path to file in Artifactory
        :param properties: List of properties to retrieve
        :return: Artifact properties
        """
        if properties is None:
            properties = []
        artifact_path = artifact_path.lstrip("/")
        try:
            response = self._get(f"api/storage/{artifact_path}", params={"properties": ",".join(properties)})
            __LOGGER__.debug(f"Properties for artifact {artifact_path} successfully retrieved")
            return ArtifactPropertiesResponse(**response.json())
        except ArtifactoryError as error:
            http_response: Union[Response, None] = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                raise PropertyNotFoundError(
                    f"Properties {properties} were not found on artifact {artifact_path}", response=error.response
                ) from error
            raise

    def set_properties(
        self, artifact_path: str, properties: Dict[str, List[str]], recursive: bool = True
    ) -> ArtifactPropertiesResponse:
        """
        :param artifact_path: Path to file or folder in Artifactory
        :param properties: List of properties to update
        :param recursive: If set to true, properties will be applied recursively to subfolders and files
        :return: None
        """
        if properties is None:
            properties = {}
        artifact_path = artifact_path.lstrip("/")
        properties_param_str = self._format_properties(properties)
        try:
            self._put(
                f"api/storage/{artifact_path}", params={"recursive": int(recursive), "properties": properties_param_str}
            )
            __LOGGER__.debug(f"Properties for artifact {artifact_path} successfully set")
            return self.properties(artifact_path)
        except ArtifactoryError as error:
            http_response: Union[Response, None] = error.response
            if isinstance(http_response, Response) and http_response.status_code == 404:
                __LOGGER__.error(f"Artifact {artifact_path} does not exist")
                raise ArtifactNotFoundError(
                    f"Artifact {artifact_path} does not exist", response=error.response
                ) from error
            if isinstance(http_response, Response) and http_response.status_code == 400:
                __LOGGER__.error("A property value includes forbidden special characters")
                raise BadPropertiesError("A property value includes forbidden special characters")
            raise

    def update_properties(
        self, artifact_path: str, properties: Dict[str, List[str]], recursive: bool = True
    ) -> ArtifactPropertiesResponse:
        """
        :param artifact_path: Path to file or folder in Artifactory
        :param properties: List of properties to update
        :param recursive: If set to true, properties will be applied recursively to subfolders and files
        :return: None
        """
        if properties is None:
            properties = {}
        artifact_path = artifact_path.lstrip("/")
        try:
            self._patch(
                f"api/metadata/{artifact_path}",
                params={"recursiveProperties": int(recursive)},
                headers={"Content-Type": "application/json"},
                json={"props": properties},
            )
            __LOGGER__.debug(f"Properties for artifact {artifact_path} successfully updated")
            return self.properties(artifact_path)
        except ArtifactoryError as error:
            http_response: Union[Response, None] = error.response
            if isinstance(http_response, Response) and http_response.status_code == 400:
                __LOGGER__.error(f"Error updating properties for artifact {artifact_path}")
                raise ArtifactoryError("Error updating artifact properties", response=error.response) from error
            raise

    def stats(self, artifact_path: str) -> ArtifactStatsResponse:
        """
        :param artifact_path: Path to file in Artifactory
        :return: Artifact Stats
        """
        artifact_path = artifact_path.lstrip("/")
        response = self._get(f"api/storage/{artifact_path}?stats")
        __LOGGER__.debug(f"Statistics for artifact {artifact_path} successfully retrieved")
        return ArtifactStatsResponse(**response.json())

    @overload
    def copy(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[False] = False
    ) -> ArtifactInfoResponse: ...

    @overload
    def copy(self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[True]) -> CopyMoveResult: ...

    def copy(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: bool = False
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Copy an artifact or preview the operation with a dry run."""
        return self._copy_or_move("copy", artifact_current_path, artifact_new_path, dryrun)

    @overload
    def move(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[False] = False
    ) -> ArtifactInfoResponse: ...

    @overload
    def move(self, artifact_current_path: str, artifact_new_path: str, dryrun: Literal[True]) -> CopyMoveResult: ...

    def move(
        self, artifact_current_path: str, artifact_new_path: str, dryrun: bool = False
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Move an artifact or preview the operation with a dry run."""
        return self._copy_or_move("move", artifact_current_path, artifact_new_path, dryrun)

    def _copy_or_move(
        self, operation: Literal["copy", "move"], artifact_current_path: str, artifact_new_path: str, dryrun: bool
    ) -> ArtifactInfoResponse | CopyMoveResult:
        """Run a copy or move operation and validate its server messages."""
        current_path = artifact_current_path.lstrip("/")
        new_path = artifact_new_path.lstrip("/")
        response = self._post(f"api/{operation}/{current_path}", params={"to": f"/{new_path}", "dry": int(dryrun)})
        result = CopyMoveResult.model_validate(response.json()) if response.content else CopyMoveResult(messages=[])
        error_messages = [message.message for message in result.messages if message.level.upper() == "ERROR"]
        if error_messages:
            raise ArtifactoryError("; ".join(error_messages), response=response)
        past_tense = "copied" if operation == "copy" else "moved"
        __LOGGER__.debug(f"Artifact {current_path} successfully {past_tense} to {new_path}")
        if dryrun:
            return result
        return self.info(new_path)

    def delete(self, artifact_path: str) -> None:
        """
        :param artifact_path: Path to file in Artifactory
        """
        artifact_path = artifact_path.lstrip("/")
        self._delete(f"{artifact_path}")
        __LOGGER__.debug(f"Artifact {artifact_path} successfully deleted")
