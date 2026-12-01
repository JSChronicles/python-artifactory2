# Changelog

All notable changes to this project will be documented in this file.

<!-- version list -->

## Unreleased

### Breaking changes

- Established the new `PyArtifactory2` distribution at version `0.2.0` while retaining the `pyartifactory` import namespace.
- Renamed public user, group, and build model attributes to snake_case; JFrog field names now exist only at the validation and serialization boundary.
- Removed the unused `api_version` client argument; user, group, and permission operations now have one Access API v2 contract.
- Standardized repository operations as `get`, `create`, and `update`, replacing `get_repo`, `create_repo`, and `update_repo`.
- Standardized build operations as `get_runs`, `get`, `create`, `promote`, `rename`, and `diff`, replacing the redundant `*_build*` method names.
- Removed `BuildProperties.to_query_string()`; build filters are now passed internally as structured request parameters, and `to_query_params()` is the model's public conversion method.

### Changes

- Migrated user, group, permission, and unlock operations to JFrog Access API v2.
- Added cursor pagination for Access collections and platform-root URL support.
- Added AQL and dependency-build search clients.
- Added repository environment serialization.
- Added real copy and move dry-run results without destination lookups.
- Preserved HTTP response context in client exceptions and protected bearer tokens from ambient netrc credentials.
- Documented the model/client separation and supported updating a fetched user response directly.
- Prevented artifact downloads from escaping their selected destination through server-provided paths.
- Encoded resource identifiers and build query parameters consistently across API clients.
- Preserved plain-text and malformed server failures for build and token requests.
- Raised the coverage gate to 90% and added source-distribution smoke testing to the publish workflow.
