from __future__ import annotations

import builtins
import json
import logging
from typing import overload

from requests import Response

from pyartifactory.exception import (
    ArtifactoryError,
    RepositoryAlreadyExistsError,
    RepositoryNotFoundError,
)
from pyartifactory.models import AnyRepository, AnyRepositoryResponse
from pyartifactory.models.repository import (
    FederatedRepository,
    FederatedRepositoryResponse,
    LocalRepository,
    LocalRepositoryResponse,
    RClassEnum,
    RemoteRepository,
    RemoteRepositoryResponse,
    SimpleRepository,
    VirtualRepository,
    VirtualRepositoryResponse,
)
from pyartifactory.objects.object import ArtifactoryObject
from pyartifactory.utils import custom_encoder, quote_path_segment

__LOGGER__ = logging.getLogger(__name__)


class ArtifactoryRepository(ArtifactoryObject):
    """Manage Artifactory repositories."""

    _uri = "repositories"

    def get(self, repo_name: str) -> AnyRepositoryResponse:
        """Retrieve an Artifactory repository.

        Args:
            repo_name: Name of the repository to retrieve.

        Returns:
            The local, virtual, remote, or federated repository returned by
            Artifactory.

        Raises:
            RepositoryNotFoundError: If the repository does not exist.
            ArtifactoryError: If the response contains an unknown repository
                type or Artifactory returns another HTTP error.
            KeyError: If the response omits its repository type.
        """
        try:
            response = self._get(f"api/{self._uri}/{quote_path_segment(repo_name)}")
            response_data = response.json()
            try:
                rclass = response_data["rclass"]
            except KeyError as error:
                raise KeyError(
                    '"rclass" key not found in the response data received by Artifactory.'
                ) from error

            if rclass == RClassEnum.local:
                return LocalRepositoryResponse.model_validate(response_data)
            if rclass == RClassEnum.virtual:
                return VirtualRepositoryResponse.model_validate(response_data)
            if rclass == RClassEnum.remote:
                return RemoteRepositoryResponse.model_validate(response_data)
            if rclass == RClassEnum.federated:
                return FederatedRepositoryResponse.model_validate(response_data)
            raise ArtifactoryError(
                f"Unknown repository type found in response: {rclass}. Please report this issue."
            )
        except ArtifactoryError as error:
            http_response: Response | None = error.response
            if isinstance(http_response, Response) and http_response.status_code in (
                404,
                400,
            ):
                __LOGGER__.debug(f"Repository {repo_name} does not exist")
                raise RepositoryNotFoundError(
                    f"Repository {repo_name} does not exist", response=error.response
                ) from error
            raise

    @overload
    def create(self, repo: LocalRepository) -> LocalRepositoryResponse: ...

    @overload
    def create(self, repo: VirtualRepository) -> VirtualRepositoryResponse: ...

    @overload
    def create(self, repo: RemoteRepository) -> RemoteRepositoryResponse: ...

    @overload
    def create(self, repo: FederatedRepository) -> FederatedRepositoryResponse: ...

    def create(self, repo: AnyRepository) -> AnyRepositoryResponse:
        """Create an Artifactory repository.

        Args:
            repo: Local, virtual, remote, or federated repository configuration.

        Returns:
            The created repository returned by Artifactory.

        Raises:
            RepositoryAlreadyExistsError: If the repository already exists.
        """
        repo_name = repo.key
        try:
            self.get(repo_name)
            __LOGGER__.error(f"Repository {repo_name} already exists")
            raise RepositoryAlreadyExistsError(f"Repository {repo_name} already exists")
        except RepositoryNotFoundError:
            data = json.dumps(repo.model_dump(by_alias=True), default=custom_encoder)
            self._put(
                f"api/{self._uri}/{quote_path_segment(repo_name)}",
                headers={"Content-Type": "application/json"},
                data=data,
            )
            __LOGGER__.debug(f"Repository {repo_name} successfully created")
            return self.get(repo_name)

    @overload
    def update(self, repo: LocalRepository) -> LocalRepositoryResponse: ...

    @overload
    def update(self, repo: VirtualRepository) -> VirtualRepositoryResponse: ...

    @overload
    def update(self, repo: RemoteRepository) -> RemoteRepositoryResponse: ...

    @overload
    def update(self, repo: FederatedRepository) -> FederatedRepositoryResponse: ...

    def update(self, repo: AnyRepository) -> AnyRepositoryResponse:
        """Update an existing Artifactory repository.

        Args:
            repo: Updated local, virtual, remote, or federated repository
                configuration.

        Returns:
            The updated repository returned by Artifactory.

        Raises:
            RepositoryNotFoundError: If the repository does not exist.
        """
        repo_name = repo.key
        self.get(repo_name)

        repo_dict = json.dumps(
            repo.model_dump(by_alias=True, exclude_unset=True), default=custom_encoder
        )

        self._post(
            f"api/{self._uri}/{quote_path_segment(repo_name)}",
            headers={"Content-Type": "application/json"},
            data=repo_dict,
        )
        __LOGGER__.debug(f"Repository {repo_name} successfully updated")
        return self.get(repo_name)

    def list(self) -> builtins.list[SimpleRepository]:
        """List all Artifactory repositories.

        Returns:
            Summaries of the available repositories.
        """
        response = self._get(f"api/{self._uri}")
        __LOGGER__.debug("List all repositories successful")
        return [SimpleRepository(**repository) for repository in response.json()]

    def delete(self, repo_name: str) -> None:
        """Delete an Artifactory repository.

        Args:
            repo_name: Name of the repository to delete.
        """
        self._delete(f"api/{self._uri}/{quote_path_segment(repo_name)}")
        __LOGGER__.debug(f"Repository {repo_name} successfully deleted")
