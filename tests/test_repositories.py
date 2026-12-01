from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactoryRepository
from pyartifactory.exception import (
    ArtifactoryError,
    RepositoryAlreadyExistsError,
    RepositoryNotFoundError,
)
from pyartifactory.models import (
    AuthModel,
    FederatedRepository,
    FederatedRepositoryResponse,
    LocalRepository,
    LocalRepositoryResponse,
    RemoteRepository,
    RemoteRepositoryResponse,
    SimpleRepository,
    VirtualRepository,
    VirtualRepositoryResponse,
)

URL = "http://localhost:8080/artifactory"
AUTH = ("user", "password_or_apiKey")

SIMPLE_REPOSITORY = SimpleRepository(
    key="test_repository", type="local", url="some-url", package_type="docker"
)
LOCAL_REPOSITORY = LocalRepository(key="test_local_repository")
LOCAL_REPOSITORY_RESPONSE = LocalRepositoryResponse(key="test_local_repository")
UPDATED_LOCAL_REPOSITORY = LocalRepository(
    key="test_local_repository", description="updated"
)
UPDATED_LOCAL_REPOSITORY_RESPONSE = LocalRepositoryResponse(
    key="test_local_repository", description="updated"
)
VIRTUAL_REPOSITORY = VirtualRepository(key="test_virtual_repository")
VIRTUAL_REPOSITORY_RESPONSE = VirtualRepositoryResponse(key="test_virtual_repository")
UPDATED_VIRTUAL_REPOSITORY = VirtualRepository(
    key="test_virtual_repository", description="updated"
)
UPDATED_VIRTUAL_REPOSITORY_RESPONSE = VirtualRepositoryResponse(
    key="test_virtual_repository", description="updated"
)
REMOTE_REPOSITORY = RemoteRepository(
    key="test_remote_repository", url="http://test-url.com"
)
REMOTE_REPOSITORY_RESPONSE = RemoteRepositoryResponse(
    key="test_remote_repository", url="http://test-url.com"
)
UPDATED_REMOTE_REPOSITORY = RemoteRepository(
    key="test_remote_repository", url="http://test-url.com", description="updated"
)
UPDATED_REMOTE_REPOSITORY_RESPONSE = RemoteRepositoryResponse(
    key="test_remote_repository", url="http://test-url.com", description="updated"
)

FEDERATED_REPOSITORY = FederatedRepository(
    key="test_federated_repository",
    url="http://test-url.com",
    members=[{"url": "member1.domain.com", "enabled": "true"}],
)
FEDERATED_REPOSITORY_RESPONSE = FederatedRepositoryResponse(
    key="test_federated_repository",
    url="http://test-url.com",
    members=[{"url": "member1.domain.com", "enabled": "true"}],
)


def test_repository_model_serializes_environments() -> None:
    """Include project environments in repository configuration payloads."""
    repository = LocalRepository(
        key="project-repository", project_key="PROJ", environments=["DEV", "PROD"]
    )

    assert repository.model_dump()["environments"] == ["DEV", "PROD"]


def test_repository_model_uses_snake_case_attributes_and_jfrog_aliases() -> None:
    repository = RemoteRepository.model_validate(
        {
            "key": "remote-repository",
            "url": "https://example.com/repository",
            "packageType": "pypi",
            "pyPIRegistryUrl": "https://pypi.example.com",
        }
    )

    assert repository.package_type.value == "pypi"
    assert repository.pypi_registry_url == "https://pypi.example.com"
    assert not hasattr(repository, "packageType")
    assert not hasattr(repository, "pyPIRegistryUrl")
    wire_data = repository.model_dump(by_alias=True)
    assert wire_data["packageType"] == repository.package_type
    assert wire_data["pyPIRegistryUrl"] == "https://pypi.example.com"


UPDATED_FEDERATED_REPOSITORY = FederatedRepository(
    key="test_federated_repository",
    url="http://test-url.com",
    description="updated",
    members=[{"url": "member1.domain.com", "enabled": "true"}],
)
UPDATED_FEDERATED_REPOSITORY_RESPONSE = FederatedRepositoryResponse(
    key="test_federated_repository",
    url="http://test-url.com",
    description="updated",
    members=[{"url": "member1.domain.com", "enabled": "true"}],
)


@responses.activate
def test_create_local_repository_fail_if_repository_already_exists():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}",
        json=LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryAlreadyExistsError):
        artifactory_repo.create(LOCAL_REPOSITORY)


@responses.activate
def test_create_virtual_repository_fail_if_repository_already_exists():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}",
        json=VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryAlreadyExistsError):
        artifactory_repo.create(VIRTUAL_REPOSITORY)


@responses.activate
def test_create_remote_repository_fail_if_repository_already_exists():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}",
        json=REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryAlreadyExistsError):
        artifactory_repo.create(REMOTE_REPOSITORY)


@responses.activate
def test_create_federated_repository_fail_if_repository_already_exists():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}",
        json=FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryAlreadyExistsError):
        artifactory_repo.create(FEDERATED_REPOSITORY)


@responses.activate
def test_create_local_repository_success():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}", status=404
    )
    responses.add(
        responses.PUT,
        f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}",
        json=LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=201,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}",
        json=LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    local_repo = artifactory_repo.create(LOCAL_REPOSITORY)

    assert isinstance(local_repo, LocalRepositoryResponse)
    assert local_repo == LOCAL_REPOSITORY_RESPONSE


@responses.activate
def test_create_virtual_repository_repo_success():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}", status=404
    )
    responses.add(
        responses.PUT,
        f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}",
        json=VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=201,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}",
        json=VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    virtual_repo = artifactory_repo.create(VIRTUAL_REPOSITORY)

    assert virtual_repo == VIRTUAL_REPOSITORY_RESPONSE


@responses.activate
def test_create_remote_repository_success():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}", status=404
    )
    responses.add(
        responses.PUT,
        f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}",
        json=REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=201,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}",
        json=REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    remote_repo = artifactory_repo.create(REMOTE_REPOSITORY)

    assert remote_repo == REMOTE_REPOSITORY_RESPONSE


@responses.activate
def test_create_federated_repository_success():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}", status=404
    )
    responses.add(
        responses.PUT,
        f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}",
        json=FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=201,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}",
        json=FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    federated_repo = artifactory_repo.create(FEDERATED_REPOSITORY)

    assert federated_repo == FEDERATED_REPOSITORY_RESPONSE


@responses.activate
def test_get_local_repository_error_not_found():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryNotFoundError):
        artifactory_repo.get(LOCAL_REPOSITORY.key)


@responses.activate
def test_get_local_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}",
        json=LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    local_repo = artifactory_repo.get(LOCAL_REPOSITORY.key)

    assert local_repo == LOCAL_REPOSITORY_RESPONSE


@responses.activate
def test_get_virtual_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}",
        json=VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    virtual_repo = artifactory_repo.get(VIRTUAL_REPOSITORY.key)

    assert virtual_repo == VIRTUAL_REPOSITORY_RESPONSE


@responses.activate
def test_get_remote_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}",
        json=REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    remote_repo = artifactory_repo.get(REMOTE_REPOSITORY.key)

    assert remote_repo == REMOTE_REPOSITORY_RESPONSE


@responses.activate
def test_get_federated_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}",
        json=FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    remote_repo = artifactory_repo.get(FEDERATED_REPOSITORY.key)

    assert remote_repo == FEDERATED_REPOSITORY_RESPONSE


@responses.activate
def test_list_repositories_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories",
        json=[SIMPLE_REPOSITORY.model_dump()],
        status=200,
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    repositories = artifactory_repo.list()

    assert repositories == [SIMPLE_REPOSITORY]


@responses.activate
def test_update_local_repository_fail_if_repo_not_found():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{LOCAL_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryNotFoundError):
        artifactory_repo.update(LOCAL_REPOSITORY)


@responses.activate
def test_update_virtual_repository_fail_if_repo_not_found():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryNotFoundError):
        artifactory_repo.update(VIRTUAL_REPOSITORY)


@responses.activate
def test_update_remote_repository_fail_if_repo_not_found():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryNotFoundError):
        artifactory_repo.update(REMOTE_REPOSITORY)


@responses.activate
def test_update_federated_repository_fail_if_repo_not_found():
    responses.add(
        responses.GET, f"{URL}/api/repositories/{FEDERATED_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(RepositoryNotFoundError):
        artifactory_repo.update(FEDERATED_REPOSITORY)


@responses.activate
def test_update_local_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_LOCAL_REPOSITORY.key}",
        json=UPDATED_LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    responses.add(
        responses.POST,
        f"{URL}/api/repositories/{UPDATED_LOCAL_REPOSITORY.key}",
        status=200,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_LOCAL_REPOSITORY.key}",
        json=UPDATED_LOCAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )
    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    updated_repo = artifactory_repo.update(UPDATED_LOCAL_REPOSITORY)

    assert isinstance(updated_repo, LocalRepositoryResponse)
    assert updated_repo == UPDATED_LOCAL_REPOSITORY_RESPONSE


@responses.activate
def test_update_virtual_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_VIRTUAL_REPOSITORY.key}",
        json=VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    responses.add(
        responses.POST,
        f"{URL}/api/repositories/{UPDATED_VIRTUAL_REPOSITORY.key}",
        status=200,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_VIRTUAL_REPOSITORY.key}",
        json=UPDATED_VIRTUAL_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )
    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    updated_repo = artifactory_repo.update(UPDATED_VIRTUAL_REPOSITORY)
    assert updated_repo == UPDATED_VIRTUAL_REPOSITORY_RESPONSE


@responses.activate
def test_update_remote_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_REMOTE_REPOSITORY.key}",
        json=UPDATED_REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    responses.add(
        responses.POST,
        f"{URL}/api/repositories/{UPDATED_REMOTE_REPOSITORY.key}",
        status=200,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_REMOTE_REPOSITORY.key}",
        json=UPDATED_REMOTE_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )
    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    updated_repo = artifactory_repo.update(UPDATED_REMOTE_REPOSITORY)
    assert updated_repo == UPDATED_REMOTE_REPOSITORY_RESPONSE


@responses.activate
def test_update_federated_repository_success():
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_FEDERATED_REPOSITORY.key}",
        json=UPDATED_FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )

    responses.add(
        responses.POST,
        f"{URL}/api/repositories/{UPDATED_FEDERATED_REPOSITORY.key}",
        status=200,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/repositories/{UPDATED_FEDERATED_REPOSITORY.key}",
        json=UPDATED_FEDERATED_REPOSITORY_RESPONSE.model_dump(),
        status=200,
    )
    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    updated_repo = artifactory_repo.update(UPDATED_FEDERATED_REPOSITORY)
    assert updated_repo == UPDATED_FEDERATED_REPOSITORY_RESPONSE


@responses.activate
def test_delete_repo_fail_if_repo_not_found():
    responses.add(
        responses.DELETE, f"{URL}/api/repositories/{REMOTE_REPOSITORY.key}", status=404
    )

    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))

    with pytest.raises(ArtifactoryError):
        artifactory_repo.delete(REMOTE_REPOSITORY.key)


@responses.activate
def test_delete_repo_success():
    responses.add(
        responses.DELETE, f"{URL}/api/repositories/{VIRTUAL_REPOSITORY.key}", status=204
    )
    artifactory_repo = ArtifactoryRepository(AuthModel(url=URL, auth=AUTH))
    artifactory_repo.delete(VIRTUAL_REPOSITORY.key)
