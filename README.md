# PyArtifactory2

<a name="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![pytest][pytest-badge]][pytest-url]
[![ruff][ruff-badge]][ruff-url]
[![prek][prek-badge]][prek-url]

<!-- PROJECT LOGO -->
<br />
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/python-artifactory2-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="images/python-artifactory2-logo-light.png">
    <img src="images/python-artifactory2-logo-light.png" alt="python-artifactory2 logo" width="236">
  </picture>

  <h3 align="center">README</h3>

  <p align="center">
    <a href="https://github.com/JSChronicles/python-artifactory2"><strong>Explore the docs</strong></a>
    <br />
    <a href="https://github.com/JSChronicles/python-artifactory2/issues/new?labels=Bug%2CNeeds+Triage&projects=&template=bug.yaml&title=%5BBUG%5D+%3Ctitle%3E">Report Bug</a>
    |
    <a href="https://github.com/JSChronicles/python-artifactory2/issues/new?labels=enhancement%2Cfeature+request&projects=&template=feature.yaml&title=%5BFEATURE%5D%3A+">Request Feature</a>
  </p>
</div>


`PyArtifactory2` is a Python library to access the [Artifactory REST API](https://www.jfrog.com/confluence/display/RTF/Artifactory+REST+API). The distribution is installed as `PyArtifactory2` and imported as `pyartifactory`.

This library enables you to manage Artifactory resources such as users, groups, permissions, repositories, artifacts and access tokens in your applications. It uses modern Python 3.14+ type hints.

> [!NOTE]
> PyArtifactory2 continues the work started by
> [`python-artifactory`](https://github.com/anancarv/python-artifactory). I am
> grateful to its maintainers and contributors for the foundation they built.
> This independently maintained successor uses a new package and repository name
> so it can provide a modern, typed API and make deliberate breaking improvements.

<!-- toc -->

- [Requirements](#requirements)
- [Install](#install)
- [Versioning](#versioning)
- [Usage](#usage)
  * [Authentication](#authentication)
    + [Basic authentication](#basic-authentication)
    + [Authentication with access token](#authentication-with-access-token)
  * [Models and API objects](#models-and-api-objects)
    + [Models hold local data](#models-hold-local-data)
    + [API objects perform actions](#api-objects-perform-actions)
    + [Fetch, change, and update](#fetch-change-and-update)
    + [Choose the destination](#choose-the-destination)
  * [SSL Cert Verification Options](#ssl-cert-verification-options)
  * [Timeout option](#timeout-option)
  * [Admin objects](#admin-objects)
    + [User](#user)
    + [Group](#group)
    + [Security](#security)
    + [Repository](#repository)
    + [Permission](#permission)
  * [Artifacts](#artifacts)
    + [Get the information about a file or folder](#get-the-information-about-a-file-or-folder)
    + [Deploy an artifact](#deploy-an-artifact)
    + [Deploy an artifact with properties](#deploy-an-artifact-with-properties)
    + [Deploy an artifact by checksums](#deploy-an-artifact-by-checksums)
    + [Download an artifact](#download-an-artifact)
    + [Retrieve artifact list](#retrieve-artifact-list)
    + [Retrieve artifact properties](#retrieve-artifact-properties)
    + [Set artifact properties](#set-artifact-properties)
    + [Update artifact properties](#update-artifact-properties)
    + [Retrieve artifact stats](#retrieve-artifact-stats)
    + [Copy artifact to a new location](#copy-artifact-to-a-new-location)
    + [Move artifact to a new location](#move-artifact-to-a-new-location)
    + [Delete an artifact](#delete-an-artifact)
  * [Search](#search)
    + [Artifactory Query Language](#artifactory-query-language)
    + [Find dependency builds](#find-dependency-builds)
  * [Builds](#builds)
    + [Get a list of all builds](#get-a-list-of-all-builds)
    + [Get a list of build runs](#get-a-list-of-build-runs)
    + [Get the information about a build](#get-the-information-about-a-build)
    + [Create build](#create-build)
    + [Promote a build](#promote-a-build)
    + [Delete one or more builds](#delete-one-or-more-builds)
    + [Delete all build numbers of a build](#delete-all-build-numbers-of-a-build)
    + [Rename a build](#rename-a-build)
    + [Get differences between two builds](#get-differences-between-two-builds)
  * [Contributing](#contributing)

<!-- tocstop -->

## Requirements

- Python 3.14 or 3.15

## Install

```python
pip install PyArtifactory2
```

## Versioning

PyArtifactory2 begins at version `0.2.0`. During `0.x` development, conventional `feat:` commits and breaking changes (`feat!:` or a `BREAKING CHANGE:` footer) advance the minor version. For example, either type advances `0.2.0` to `0.3.0`. Fixes advance the patch version.

## Usage

### Authentication

User, group, and permission management uses the JFrog Access API v2. The `url` argument normally points to the Artifactory service URL, while Access endpoints are resolved from the JFrog platform root automatically. Set `platform_url` explicitly when that root cannot be inferred from an Artifactory URL ending in `/artifactory`.

Access-token creation and revocation continue to use `/access/api/v1/tokens` because JFrog does not provide an Access v2 replacement for those operations.

#### Basic authentication
```python
from pyartifactory import Artifactory

art = Artifactory(
    url="https://example.jfrog.io/artifactory",
    platform_url="https://example.jfrog.io",
    auth=("USERNAME", "PASSWORD_OR_API_KEY"),
)
```

#### Authentication with access token
```python
from pyartifactory import Artifactory

art = Artifactory(url="ARTIFACTORY_URL", access_token="your-access-token")
```

Note:
* If you set both `access_token` and `auth`, the access_token authentication will be chosen
* If you do not set any authentication method, API calls will be done without authentication (anonymous)

### Models and API objects

PyArtifactory deliberately separates data from network actions:

| Part | Example | What it does |
| --- | --- | --- |
| Model | `User(...)`, `Group(...)` | Holds and validates local Python data |
| API object | `art.users`, `art.groups` | Talks to JFrog using the configured URL and credentials |

A model does not know which server or credentials to use. Changing a model only changes local memory. An API object performs the request when you call a method such as `create`, `update`, or `delete`.

#### Models hold local data

You can construct, inspect, and change a model without contacting Artifactory:

```python
import logging

from pyartifactory.models import User

__LOGGER__ = logging.getLogger(__name__)

user = User(name="sam", email="sam@example.com")
user.email = "sam.new@example.com"

# Convert the local model to ordinary Python data.
__LOGGER__.info(f"Local user data: {user.model_dump()}")
```

No API request has happened in this example.

#### API objects perform actions

The `Artifactory` client creates API objects for each resource type:

```python
art.users.create(new_user)
art.users.update(user)
art.users.delete("sam")

art.groups.create(group)
art.groups.update(group)
```

Here, `user` and `group` are models. `art.users` and `art.groups` are the objects that perform the network requests.

#### Fetch, change, and update

Fetching returns a model. You can edit it locally and explicitly decide when to send the change:

```python
user = art.users.get("sam")  # GET request; returns a UserResponse model
user.email = "new@example.com"  # Local change only; Artifactory is unchanged

updated_user = art.users.update(user)  # PATCH request; Artifactory is updated
```

The returned `updated_user` contains the server's current representation after the update.

#### Choose the destination

Because models do not contain a connection, you can explicitly choose which client receives the data:

```python
from pyartifactory import Artifactory
from pyartifactory.models import NewUser

production = Artifactory(
    url="https://company.jfrog.io/artifactory", access_token="production-token"
)
testing = Artifactory(
    url="https://company-test.jfrog.io/artifactory", access_token="testing-token"
)

new_user = NewUser(name="sam", email="sam@example.com", password="initial-password")
testing.users.create(new_user)  # Clearly targets testing
# production.users.create(new_user)  # The same data could target production instead
```

This is why updates use `art.users.update(user)` instead of `user.save()`: the code clearly shows both the data being sent and its destination.

### SSL Cert Verification Options

Specify a local cert to use as client side certificate

```python
from pyartifactory import Artifactory

art = Artifactory(
    url="ARTIFACTORY_URL",
    auth=("USERNAME", "PASSWORD_OR_API_KEY"),
    cert="/path_to_file/server.pem",
)
```

Specify a local cert to use as custom CA certificate

```python
from pyartifactory import Artifactory

art = Artifactory(
    url="ARTIFACTORY_URL",
    auth=("USERNAME", "PASSWORD_OR_API_KEY"),
    verify="/path_to_file/ca.pem",
    cert="/path_to_file/server.pem",
)
```

> `verify` and `cert` configure certificates for distinct purposes. `verify` determines SSL/TLS certificate validation for the server, while `cert` supplies a client certificate for mutual authentication, as required by the server. You can use either one or both parameters as needed.

Disable host cert verification

```python
from pyartifactory import Artifactory

art = Artifactory(
    url="ARTIFACTORY_URL", auth=("USERNAME", "PASSWORD_OR_API_KEY"), verify=False
)
```

> `verify` can be also set as a boolean to enable/disable SSL host verification.

### Timeout option

Use timeout option to limit connect and read timeout in case the artifactory server is not responding in a timely manner.

```python
from pyartifactory import Artifactory

art = Artifactory(
    url="ARTIFACTORY_URL", auth=("USERNAME", "PASSWORD_OR_API_KEY"), timeout=60
)
```

> `timeout` is None by default.

### Admin objects

#### User

First, you need to create a new Artifactory object.
```python
from pyartifactory import Artifactory

art = Artifactory(url="ARTIFACTORY_URL", auth=("USERNAME", "PASSWORD_OR_API_KEY"))
```

Get the list of users:
```python
users = art.users.list()
```

Get a single user:
```python
user = art.users.get("test_user")
```

Create a user:
```python
from pyartifactory.models import NewUser

new_user = NewUser(name="test_user", password="test_password", email="user@user.com")
created_user = art.users.create(new_user)
```

Update a user:
```python
user = art.users.get("test_user")
user.email = "test@test.com"
updated_user = art.users.update(user)
```

Delete a user:
```python
art.users.delete("test_user")
```

Unlock a user:
```python
art.users.unlock("test_user")
```

#### Group

Get the list of groups:
```python
groups = art.groups.list()
```

Get a single group:
```python
group = art.groups.get("group_name")
```

Create/Update a group:
```python
from pyartifactory.models import Group

# Create a Group
group = Group(name="test_group", description="test_group")
new_group = art.groups.create(group)

# Update a Group
group.description = "test_group_2"
updated_group = art.groups.update(group)
```

Delete a group:
```python
art.groups.delete("test_group")
```

#### Security

A set of methods for performing operations on apiKeys, passwords ...
```python
>>> art.security.
art.security.create_api_key(          art.security.get_encrypted_password(  art.security.revoke_api_key(
art.security.get_api_key(             art.security.regenerate_api_key(      art.security.revoke_user_api_key(
```

Create an access token:
```python
token = art.security.create_access_token(
    user_name="artifactory_user", refreshable=True, scope="applied-permissions/user"
)
```

Revoke an existing revocable token:
```python
art.security.revoke_access_token(token.access_token)
```

#### Repository

Get the list of repositories:

```python
repositories = art.repositories.list()
```

Get a single repository
```python
repo = art.repositories.get("repo_name")
# According to the repo type, you'll have either a local, virtual or remote repository returned
```

Create/Update a repository:
```python
from pyartifactory.models import (
    LocalRepository,
    VirtualRepository,
    RemoteRepository,
    FederatedRepository,
)

# Create local repo
local_repo = LocalRepository(key="test_local_repo", environments=["DEV"])
new_local_repo = art.repositories.create(local_repo)

# Create virtual repo
virtual_repo = VirtualRepository(key="test_virtual_repo")
new_virtual_repo = art.repositories.create(virtual_repo)

# Create remote repo
remote_repo = RemoteRepository(key="test_remote_repo", url="http://test-url.com")
new_remote_repo = art.repositories.create(remote_repo)

# Create federated repo
remote_repo = FederatedRepository(key="test_remote_repo")
new_federated_repo = art.repositories.create(remote_repo)

# Update a repository
local_repo = art.repositories.get("test_local_repo")
local_repo.description = "test_local_repo"
updated_local_repo = art.repositories.update(local_repo)
```

Delete a repository:
```python
art.repositories.delete("test_local_repo")
```

#### Permission
Get the list of permissions:

```python
permissions = art.permissions.list()
```

Get a single permission:
```python
permission = art.permissions.get("test_permission")
```

Create/Update a permission:

```python
from pyartifactory.models import (
    Permission,
    PermissionAction,
    PermissionActions,
    PermissionResource,
    PermissionResources,
    PermissionTarget,
)

# Create a permission
permission = Permission(
    name="test_permission",
    resources=PermissionResources(
        artifact=PermissionResource(
            actions=PermissionActions(
                users={"test_user": [PermissionAction.read, PermissionAction.write]},
                groups={"developers": [PermissionAction.read]},
            ),
            targets={
                "test_repository": PermissionTarget(
                    include_patterns=["**"], exclude_patterns=[]
                )
            },
        )
    ),
)
perm = art.permissions.create(permission)

# Update permission
permission.description = "Updated permission"
updated_permission = art.permissions.update(permission)
```

Delete a permission:
```python
art.permissions.delete("test_permission")
```

### Artifacts

#### Get the information about a file or folder
```python
artifact_info = art.artifacts.info("<ARTIFACT_PATH_IN_ARTIFACTORY>")
# file_info = art.artifacts.info("my-repository/my/artifact/directory/file.txt")
# folder_info = art.artifacts.info("my-repository/my/artifact/directory")
```

#### Deploy an artifact

```python
artifact = art.artifacts.deploy(
    "<LOCAL_FILE_LOCATION>", "<ARTIFACT_PATH_IN_ARTIFACTORY>"
)
# artifact = art.artifacts.deploy("Desktop/myNewFile.txt", "my-repository/my/new/artifact/directory/file.txt")
```

#### Deploy an artifact with properties

```python
artifact = art.artifacts.deploy(
    "<LOCAL_FILE_LOCATION>", "<ARTIFACT_PATH_IN_ARTIFACTORY>", "<PROPERTIES>"
)
# artifact = art.artifacts.deploy("Desktop/myNewFile.txt", "my-repository/my/new/artifact/directory/file.txt", {"retention": ["30"]})
```

#### Deploy an artifact by checksums

```python
artifact = art.artifacts.deploy(
    "<LOCAL_FILE_LOCATION>", "<ARTIFACT_PATH_IN_ARTIFACTORY>", checksum_enabled=True
)
# artifact = art.artifacts.deploy("Desktop/myNewFile.txt", "my-repository/my/new/artifact/directory/file.txt", checksums=True)
```
Deploy an artifact to the specified destination by checking if the artifact content already exists in Artifactory.

If Artifactory already contains a user-readable artifact with the same checksum the artifact content is copied over
to the new location and returns a response without requiring content transfer.

Otherwise, a 404 error is returned to indicate that content upload is expected in order to deploy the artifact.

**Note**: The performance might suffer when deploying artifacts with checksums enabled.

#### Download an artifact
```python
artifact = art.artifacts.download(
    "<ARTIFACT_PATH_IN_ARTIFACTORY>", "<LOCAL_DIRECTORY_PATH>"
)
# artifact = art.artifacts.download("my-artifactory-repository/my/new/artifact/file.txt", "Desktop/my/local/directory")
# The artifact location is returned by the download method
# If you have not set a <LOCAL_DIRECTORY_PATH>, the artifact will be downloaded in the current directory
```

#### Retrieve artifact list
```python
artifacts = art.artifacts.list("<ARTIFACT_PATH_IN_ARTIFACTORY>")
# files_only = art.artifacts.list("<ARTIFACT_PATH_IN_ARTIFACTORY>", list_folders=False)
# non_recursive = art.artifacts.list("<ARTIFACT_PATH_IN_ARTIFACTORY>", recursive=False)
# max_depth = art.artifacts.list("<ARTIFACT_PATH_IN_ARTIFACTORY>", depth=3)
```

#### Retrieve artifact properties
```python
artifact_properties = art.artifacts.properties(
    "<ARTIFACT_PATH_IN_ARTIFACTORY>"
)  # returns all properties
# artifact_properties = art.artifacts.properties("my-repository/my/new/artifact/directory/file.txt")
artifact_properties = art.artifacts.properties(
    "<ARTIFACT_PATH_IN_ARTIFACTORY>", ["prop1", "prop2"]
)  # returns specific properties
artifact_properties.properties["prop1"]  # ["value1", "value1-bis"]
```

#### Set artifact properties
```python
artifact_properties = art.artifacts.set_properties("<ARTIFACT_PATH_IN_ARTIFACTORY>", {"prop1": ["value"], "prop2": ["value1", "value2", "etc"})  # recursive mode is enabled by default
artifact_properties = art.artifacts.set_properties("<ARTIFACT_PATH_IN_ARTIFACTORY>", {"prop1": ["value"], "prop2": ["value1", "value2", "etc"]}, False) # disable recursive mode
```

#### Update artifact properties
```python
artifact_properties = art.artifacts.update_properties("<ARTIFACT_PATH_IN_ARTIFACTORY>", {"prop1": ["value"], "prop2": ["value1", "value2", "etc"})  # recursive mode is enabled by default
artifact_properties = art.artifacts.update_properties("<ARTIFACT_PATH_IN_ARTIFACTORY>", {"prop1": ["value"], "prop2": ["value1", "value2", "etc"}, False) # disable recursive mode
```

#### Retrieve artifact stats
```python
artifact_stats = art.artifacts.stats("<ARTIFACT_PATH_IN_ARTIFACTORY>")
# artifact_stats = art.artifacts.stats("my-repository/my/new/artifact/directory/file.txt")
```

#### Copy artifact to a new location
```python
artifact = art.artifacts.copy(
    "<CURRENT_ARTIFACT_PATH_IN_ARTIFACTORY>", "<NEW_ARTIFACT_PATH_IN_ARTIFACTORY>"
)

# Preview the operation without changing Artifactory.
preview = art.artifacts.copy(
    "my-repository/current/artifact/path/file.txt",
    "my-repository/new/artifact/path/file.txt",
    dryrun=True,
)
# preview is a CopyMoveResult containing the messages returned by Artifactory.
```

#### Move artifact to a new location
```python
artifact = art.artifacts.move(
    "<CURRENT_ARTIFACT_PATH_IN_ARTIFACTORY>", "<NEW_ARTIFACT_PATH_IN_ARTIFACTORY>"
)

# Dry runs return CopyMoveResult and do not read a nonexistent destination.
preview = art.artifacts.move(
    "my-repository/current/artifact/path/file.txt",
    "my-repository/new/artifact/path/file.txt",
    dryrun=True,
)
```

#### Delete an artifact
```python
art.artifacts.delete("<ARTIFACT_PATH_IN_ARTIFACTORY>")
```

### Search

#### Artifactory Query Language

Run a raw AQL query. The result includes the returned rows and pagination range:

```python
import logging

__LOGGER__ = logging.getLogger(__name__)

result = art.search.aql('items.find({"repo": "libs-release-local"}).limit(100)')
for item in result.results:
    __LOGGER__.info(f"AQL result: {item}")
```

#### Find dependency builds

Find builds that use an artifact identified by its complete SHA-1 checksum:

```python
import logging

__LOGGER__ = logging.getLogger(__name__)

builds = art.search.dependency_builds("0123456789abcdef0123456789abcdef01234567")
for build in builds.results:
    __LOGGER__.info(f"Dependency build: {build.uri}")
```



### Builds

#### Get a list of all builds
```python
build_list: BuildListResponse = art.builds.list()
```

#### Get a list of build runs

```python
build_runs: BuildRuns = art.builds.get_runs("<build_name>")
```

#### Get the information about a build

```python
build_info: BuildInfo = art.builds.get("<build_name>", "<build_number>")
```

Note: optional BuildProperties can be used to query the correct build info of interest.

```python
build_properties = BuildProperties(diff="<older_build>")
build_info: BuildInfo = art.builds.get(
    "<build_name>", "<build_number>", properties=build_properties
)
# build_info contains diff between <build_number> and <older_build>
```


```python
# started is the earliest build time to return
build_properties = BuildProperties(started="<yyyy-MM-dd'T'HH:mm:ss.SSSZ>")
build_info: BuildInfo = art.builds.get(
    "<build_name>", "<build_number>", properties=build_properties
)
```

#### Create build

```python
build_create_request = BuildCreateRequest(
    name="<build_name>",
    number="<build_number>",
    started="<Build start time in the format of yyyy-MM-dd'T'HH:mm:ss.SSSZ>",
)
art.builds.create(build_create_request)
```


#### Promote a build
```python
build_promote_request = BuildPromotionRequest(
    source_repo="<source-jfrog-repo>", target_repo="<target-jfrog-repo>"
)
promote_build: BuildPromotionResult = art.builds.promote(
    "<build_name>", "<build_number>", build_promote_request
)
```

#### Delete one or more builds
```python
build_delete_request = BuildDeleteRequest(
    build_name="<build_name>",
    build_numbers=["<build_number>", "<another_build_number>", ...],
)
art.builds.delete(build_delete_request)
```

#### Delete all build numbers of a build
```python
build_delete_request = BuildDeleteRequest(build_name="<build_name>", delete_all=True)
art.builds.delete(build_delete_request)
```

#### Rename a build
```python
art.builds.rename("<build_name>", "<new_build_name>")
```

#### Get differences between two builds
```python
build_diffs: BuildDiffResponse = art.builds.diff(
    "<build_name>", "<build_number>", "<older_build_number>"
)
```


### Contributing
Please read the [Development - Contributing](./CONTRIBUTING.md) guidelines.


<!-- MARKDOWN LINKS & IMAGES -->
[pytest-badge]:https://github.com/JSChronicles/python-artifactory2/actions/workflows/pytest.yaml/badge.svg?branch=main
[pytest-url]:https://github.com/JSChronicles/python-artifactory2/actions/workflows/pytest.yaml
[ruff-badge]:https://github.com/JSChronicles/python-artifactory2/actions/workflows/ruff.yaml/badge.svg?branch=main
[ruff-url]:https://github.com/JSChronicles/python-artifactory2/actions/workflows/ruff.yaml

[prek-badge]:https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/j178/prek/master/docs/assets/badge-v0.json
[prek-url]:https://github.com/j178/prek
