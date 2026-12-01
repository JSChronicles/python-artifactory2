# Changelog

All notable changes to this project will be documented in this file.

<!-- version list -->

## Unreleased

- Migrated user, group, permission, and unlock operations to JFrog Access API v2.
- Added cursor pagination for Access collections and platform-root URL support.
- Added AQL and dependency-build search clients.
- Added repository environment serialization.
- Added real copy and move dry-run results without destination lookups.
- Preserved HTTP response context in client exceptions and protected bearer tokens from ambient netrc credentials.
- Documented the model/client separation and supported updating a fetched user response directly.
