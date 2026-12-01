"""
Definition of all repository models.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, SecretStr
from pydantic.alias_generators import to_camel


class _RepositoryModel(BaseModel):
    """Expose Pythonic attributes while preserving JFrog wire keys."""

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_alias=True, validate_by_name=True
    )


class PackageTypeEnum(str, Enum):
    """Enumerates package types."""

    alpine = "alpine"
    ansible = "ansible"
    bower = "bower"
    cargo = "cargo"
    chef = "chef"
    cocoapods = "cocoapods"
    composer = "composer"
    conan = "conan"
    conda = "conda"
    cran = "cran"
    debian = "debian"
    docker = "docker"
    gems = "gems"
    generic = "generic"
    gitlfs = "gitlfs"
    go = "go"
    gradle = "gradle"
    helm = "helm"
    helmoci = "helmoci"
    huggingfaceml = "huggingfaceml"
    ivy = "ivy"
    maven = "maven"
    npm = "npm"
    nuget = "nuget"
    oci = "oci"
    opkg = "opkg"
    p2 = "p2"
    pub = "pub"
    puppet = "puppet"
    pypi = "pypi"
    rpm = "rpm"
    sbt = "sbt"
    swift = "swift"
    terraform = "terraform"
    terraformbackend = "terraformbackend"
    vagrant = "vagrant"
    vcs = "vcs"
    yum = "yum"


class RClassEnum(str, Enum):
    """Enumerates remote types."""

    local = "local"
    virtual = "virtual"
    remote = "remote"
    federated = "federated"


class ChecksumPolicyType(str, Enum):
    """Enumerates checksum policy types."""

    client_checksums = "client-checksums"
    server_generated_checksums = "server-generated-checksums"


class SnapshotVersionBehavior(str, Enum):
    """Enumerates snapshot version behavior options."""

    unique = "unique"
    non_unique = "non-unique"
    deployer = "deployer"


class PomRepoRefCleanupPolicy(str, Enum):
    """Models a repo reference cleanup policy."""

    discard_active_reference = "discard_active_reference"
    discard_any_reference = "discard_any_reference"
    nothing = "nothing"


class VcsGitProviderEnum(str, Enum):
    """Enumerates the available vcs providers."""

    github = "GITHUB"
    bitbucket = "BITBUCKET"
    oldstash = "OLDSTASH"
    stash = "STASH"
    artifactory = "ARTIFACTORY"
    custom = "CUSTOM"


class Statistics(_RepositoryModel):
    """Models statistics."""

    enabled: bool = False


class Properties(_RepositoryModel):
    """Models properties."""

    enabled: bool = False


class Source(_RepositoryModel):
    """Models a source."""

    origin_absence_detection: bool = False


class ContentSynchronisation(_RepositoryModel):
    """Models a content synchronization."""

    enabled: bool = False
    statistics: Statistics = Statistics()
    properties: Properties = Properties()
    source: Source = Source()


class FederatedMembers(_RepositoryModel):
    url: str = ""
    enabled: Literal["true", "false"] = "true"


class FederatedMembersResponse(_RepositoryModel):
    """Models a federated member response."""

    url: str = ""
    enabled: bool = True


class SimpleRepository(_RepositoryModel):
    """Models a simple repository."""

    key: str
    type: str
    description: Optional[str] = None
    url: str
    package_type: str


class BaseRepositoryModel(_RepositoryModel):
    """Models a base repository."""

    key: str
    project_key: Optional[str] = None
    environments: Optional[List[str]] = None
    rclass: RClassEnum
    package_type: PackageTypeEnum = PackageTypeEnum.generic
    description: Optional[str] = None
    notes: Optional[str] = None
    includes_pattern: str = "**/*"
    excludes_pattern: str = ""
    repo_layout_ref: str = "maven-2-default"


class LocalRepository(BaseRepositoryModel):
    """Models a local repository."""

    rclass: Literal[RClassEnum.local] = RClassEnum.local
    checksum_policy_type: ChecksumPolicyType = ChecksumPolicyType.client_checksums
    handle_releases: bool = True
    handle_snapshots: bool = True
    max_unique_snapshots: int = 0
    max_unique_tags: int = 0
    debian_trivial_layout: bool = False
    snapshot_version_behavior: SnapshotVersionBehavior = (
        SnapshotVersionBehavior.non_unique
    )
    suppress_pom_consistency_checks: bool = False
    blacked_out: bool = False
    xray_index: bool = False
    property_sets: Optional[List[str]] = None
    docker_api_version: str = "V2"
    archive_browsing_enabled: bool = False
    calculate_yum_metadata: bool = False
    yum_root_depth: int = 0
    enable_file_lists_indexing: bool = False
    optional_index_compression_formats: Optional[List[str]] = None
    download_redirect: bool = False
    cdn_redirect: bool = False
    block_pushing_schema1: bool = False
    primary_key_pair_ref: Optional[str] = None
    secondary_key_pair_ref: Optional[str] = None
    priority_resolution: bool = False
    cargo_internal_index: bool = False
    terraform_type: Literal["MODULE", "PROVIDER"] = "MODULE"


class LocalRepositoryResponse(LocalRepository):
    """Models a local repository response."""

    enable_composer_support: bool = False
    enable_nu_get_support: bool = False
    enable_gems_support: bool = False
    enable_npm_support: bool = False
    enable_bower_support: bool = False
    enable_cocoa_pods_support: bool = False
    enable_conan_support: bool = False
    enable_debian_support: bool = False
    enable_pypi_support: bool = False
    enable_puppet_support: bool = False
    enable_docker_support: bool = False
    force_nuget_authentication: bool = False
    enable_vagrant_support: bool = False
    enable_git_lfs_support: bool = False
    enable_dist_repo_support: bool = False


class VirtualRepository(BaseRepositoryModel):
    """Models a virtual repository."""

    rclass: Literal[RClassEnum.virtual] = RClassEnum.virtual
    repositories: Optional[List[str]] = None
    artifactory_requests_can_retrieve_remote_artifacts: bool = False
    debian_trivial_layout: bool = False
    key_pair: Optional[str] = None
    pom_repository_references_cleanup_policy: PomRepoRefCleanupPolicy = (
        PomRepoRefCleanupPolicy.discard_active_reference
    )
    default_deployment_repo: Optional[str] = None
    force_maven_authentication: bool = False
    external_dependencies_enabled: bool = False
    external_dependencies_patterns: Optional[List[str]] = None
    external_dependencies_remote_repo: Optional[str] = None
    primary_key_pair_ref: Optional[str] = None
    secondary_key_pair_ref: Optional[str] = None


class VirtualRepositoryResponse(VirtualRepository):
    """Models a virtual repository response."""

    docker_api_version: str = "V2"
    enable_composer_support: bool = False
    enable_nu_get_support: bool = False
    enable_gems_support: bool = False
    enable_npm_support: bool = False
    enable_bower_support: bool = False
    enable_cocoa_pods_support: bool = False
    enable_conan_support: bool = False
    enable_debian_support: bool = False
    enable_pypi_support: bool = False
    enable_puppet_support: bool = False
    enable_docker_support: bool = False
    force_nuget_authentication: bool = False
    enable_vagrant_support: bool = False
    enable_git_lfs_support: bool = False
    enable_dist_repo_support: bool = False


class RemoteRepository(BaseRepositoryModel):
    """Models a remote Repository."""

    rclass: Literal[RClassEnum.remote] = RClassEnum.remote
    url: str
    username: Optional[str] = None
    password: Optional[SecretStr] = None
    proxy: Optional[str] = None
    remote_repo_checksum_policy_type: str = "generate-if-absent"
    handle_releases: bool = True
    handle_snapshots: bool = True
    max_unique_snapshots: int = 0
    suppress_pom_consistency_checks: bool = False
    hard_fail: bool = False
    offline: bool = False
    blacked_out: bool = False
    store_artifacts_locally: bool = True
    socket_timeout_millis: int = 15000
    local_address: Optional[str] = None
    retrieval_cache_period_secs: int = 43200
    failed_retrieval_cache_period_secs: int = 30
    missed_retrieval_cache_period_secs: int = 7200
    metadata_retrieval_timeout_secs: int = 60
    unused_artifacts_cleanup_enabled: bool = False
    unused_artifacts_cleanup_period_hours: int = 0
    assumed_offline_period_secs: int = 300
    fetch_jars_eagerly: int = False
    fetch_sources_eagerly: int = False
    share_configuration: bool = False
    synchronize_properties: bool = False
    block_mismatching_mime_types: bool = True
    property_sets: Optional[List[str]] = None
    allow_any_host_auth: bool = False
    enable_cookie_management: bool = False
    enable_token_authentication: bool = False
    bower_registry_url: str = "https://registry.bower.io"
    git_registry_url: str = "https://github.com/rust-lang/crates.io-index"
    composer_registry_url: str = "https://packagist.org"
    pypi_registry_url: str = Field(default="https://pypi.org", alias="pyPIRegistryUrl")
    vcs_type: str = "GIT"
    vcs_git_provider: VcsGitProviderEnum = VcsGitProviderEnum.github
    vcs_git_download_url: str = ""
    bypass_head_requests: bool = False
    client_tls_certificate: str = ""
    external_dependencies_enabled: bool = False
    external_dependencies_patterns: List[str] = ["**/*microsoft*/**", "**/*github*/**"]
    download_redirect: bool = False
    cdn_redirect: bool = False
    content_synchronisation: ContentSynchronisation = ContentSynchronisation()
    feed_context_path: str = "api/v2"
    download_context_path: str = "api/v2/package"
    v3_feed_url: str = "https://api.nuget.org/v3/index.json"
    block_pushing_schema1: bool = False
    priority_resolution: bool = False
    disable_url_normalization: bool = False
    xray_index: bool = False
    cargo_internal_index: bool = False


class RemoteRepositoryResponse(RemoteRepository):
    """Models a RemoteRepositoryResponse."""

    docker_api_version: str = "V2"
    debian_trivial_layout: bool = False
    enable_composer_support: bool = False
    enable_nu_get_support: bool = False
    enable_gems_support: bool = False
    enable_npm_support: bool = False
    enable_bower_support: bool = False
    enable_cocoa_pods_support: bool = False
    enable_conan_support: bool = False
    enable_debian_support: bool = False
    enable_pypi_support: bool = False
    enable_puppet_support: bool = False
    enable_docker_support: bool = False
    force_nuget_authentication: bool = False
    enable_vagrant_support: bool = False
    enable_git_lfs_support: bool = False
    enable_dist_repo_support: bool = False


class FederatedBaseRepostoryModel(BaseRepositoryModel):
    """
    Models a basic federated repo without members as they can't be overwritten
    and differ in response and request
    """

    rclass: Literal[RClassEnum.federated] = RClassEnum.federated
    checksum_policy_type: ChecksumPolicyType = ChecksumPolicyType.client_checksums
    handle_releases: bool = True
    handle_snapshots: bool = True
    max_unique_snapshots: int = 0
    max_unique_tags: int = 0
    debian_trivial_layout: bool = False
    snapshot_version_behavior: SnapshotVersionBehavior = (
        SnapshotVersionBehavior.non_unique
    )
    suppress_pom_consistency_checks: bool = False
    blacked_out: bool = False
    xray_index: bool = False
    property_sets: Optional[List[str]] = None
    docker_api_version: str = "V2"
    archive_browsing_enabled: bool = False
    calculate_yum_metadata: bool = False
    yum_root_depth: int = 0
    enable_file_lists_indexing: bool = False
    optional_index_compression_formats: Optional[List[str]] = None
    download_redirect: bool = False
    cdn_redirect: bool = False
    block_pushing_schema1: bool = False
    primary_key_pair_ref: Optional[str] = None
    secondary_key_pair_ref: Optional[str] = None
    priority_resolution: bool = False
    cargo_internal_index: bool = False
    terraform_type: Literal["MODULE", "PROVIDER"] = "MODULE"


class FederatedRepository(FederatedBaseRepostoryModel):
    """Models a federated Repository (member model differs from reponse)."""

    members: List[FederatedMembers] = []


class FederatedRepositoryResponse(FederatedBaseRepostoryModel):
    """Models a federated repository response (member model differs from request)."""

    members: List[FederatedMembersResponse] = []
    enable_composer_support: bool = False
    enable_nu_get_support: bool = False
    enable_gems_support: bool = False
    enable_npm_support: bool = False
    enable_bower_support: bool = False
    enable_cocoa_pods_support: bool = False
    enable_conan_support: bool = False
    enable_debian_support: bool = False
    enable_pypi_support: bool = False
    enable_puppet_support: bool = False
    enable_docker_support: bool = False
    force_nuget_authentication: bool = False
    enable_vagrant_support: bool = False
    enable_git_lfs_support: bool = False
    enable_dist_repo_support: bool = False
