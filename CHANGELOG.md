# Changelog

All notable changes to this project will be documented in this file.

<!-- version list -->

## v0.2.2 (2026-12-01)

### Bug Fixes

- **ci**: Make release imports runtime-only
  ([`87873fa`](https://github.com/JSChronicles/python-artifactory2/commit/87873fa83a17159fb2b67fed4b17f49a83c46ab7c6567e2b937adf988d35459d))


## v0.2.1 (2026-12-01)

### Bug Fixes

- **ci**: Repair Python test workflow
  ([`3c3b155`](https://github.com/JSChronicles/python-artifactory2/commit/3c3b155ccb72b045e32072e3a88bfa0719199c99516c13418cdb95453586011d))


## v0.2.0 (2026-12-01)

### Bug Fixes

- Preserve HTTP error context
  ([`5e03920`](https://github.com/JSChronicles/python-artifactory2/commit/5e0392045b18b6fb618da89a13df8ee7e7c1cd1e45cba8b037d1efb9db683fee))

- **ci**: Accept SHA-256 release outputs
  ([`f90b539`](https://github.com/JSChronicles/python-artifactory2/commit/f90b539e1d7a2e6b3a796fbe9a80bdd1b5de335393d9f12bd896301431158842))

- **ci**: Support SHA-256 releases
  ([`d654e82`](https://github.com/JSChronicles/python-artifactory2/commit/d654e827692a8cb76e36873353310bd383a7fa8d886d77e3f9cbb6378df5ee78))

### Build System

- Migrate packaging to uv and src layout
  ([`cd2240a`](https://github.com/JSChronicles/python-artifactory2/commit/cd2240a07fc239be39cfc4ce6635a5424ba8a7625879a5d75676e4a682040231))

### Chores

- Add GitHub repository automation
  ([`3cdec4f`](https://github.com/JSChronicles/python-artifactory2/commit/3cdec4f577a2b59f15f5e6418ec04fea64769ea3f5cb362b302128b72c168ed9))

- Add repository agent guidance
  ([`b6d47cf`](https://github.com/JSChronicles/python-artifactory2/commit/b6d47cf64815a86a3fd1822bb7feb5bef95ad30274f1b4ffc3fd1e65be9adc8f))

- Align project tooling with Anvil
  ([`7af1bec`](https://github.com/JSChronicles/python-artifactory2/commit/7af1bec2ab8a4360475443c142784186d679d6a90163866920482ac87adabdd8))

- **github-actions**: Bump the github-actions group across 1 directory with 3 updates
  ([#5](https://github.com/JSChronicles/python-artifactory2/pull/5),
  [`036367d`](https://github.com/JSChronicles/python-artifactory2/commit/036367de191d26920d657a36d997d1399d46405f558ed4b1cf0e0379a2a6bf9d))

- **pre-commit**: Bump the pre-commit group with 2 updates
  ([#3](https://github.com/JSChronicles/python-artifactory2/pull/3),
  [`0088cfa`](https://github.com/JSChronicles/python-artifactory2/commit/0088cfa6ac329d1b52fd707008b9680807fb3f3816c37a38f33b1779e752cc82))

### Code Style

- Adopt 88-character line length
  ([`d0d1ccb`](https://github.com/JSChronicles/python-artifactory2/commit/d0d1ccb270eea4aadc1e03648fc6bf5c0d74cf97a0b4db47428e77bdebc7fe4f))

### Continuous Integration

- Add GitHub Actions lockfile
  ([`3b5a7e0`](https://github.com/JSChronicles/python-artifactory2/commit/3b5a7e0c19289c3194c05c77186ffd8bd298f6a4eef7d32c7caac3978072db81))

- Adopt anvil release pipeline
  ([`6fbd570`](https://github.com/JSChronicles/python-artifactory2/commit/6fbd570d62522400bad41bc3a9d2bc8716a4d8939e7b917b6d23934b4a6234f8))

- Modernize checks and package publishing
  ([`cec57f4`](https://github.com/JSChronicles/python-artifactory2/commit/cec57f470257971a9f153a3fb9e1a2335d7ee657cfe1f3d7f51e060825c26b0e))

### Documentation

- Add community project guidance
  ([`78966d8`](https://github.com/JSChronicles/python-artifactory2/commit/78966d8cce67234b5920e20768fecb91ecae61d56064c6a0b849f322fd7a400f))

- Add PyArtifactory2 branding
  ([`386fd08`](https://github.com/JSChronicles/python-artifactory2/commit/386fd08e12918935366de2f0d61cdcd18562027d847959d0235548129dfdfc76))

- Explain models and API objects
  ([`f0f9001`](https://github.com/JSChronicles/python-artifactory2/commit/f0f9001c734b4a76748f34ff2dd698c0e9d3ec8c193657daa58a5341c08669dd))

- Update development workflow for uv
  ([`d321f50`](https://github.com/JSChronicles/python-artifactory2/commit/d321f5047f457cd9eabf6ea79faa247e75202048b939a4c14197235385c839f3))

- Use f-string logging in examples
  ([`8861c88`](https://github.com/JSChronicles/python-artifactory2/commit/8861c88c7a23ff95ded41b03a1ed856de73f322dc752fa0925bff0c9a32af8d7))

### Features

- Establish PyArtifactory2 0.2 API
  ([`d13012d`](https://github.com/JSChronicles/python-artifactory2/commit/d13012d22917b052c5ca41d3eb2f6319d010aa13e5b498f7c553afdbeaadc2aa))

- Expose snake_case JFrog model attributes
  ([`e978905`](https://github.com/JSChronicles/python-artifactory2/commit/e978905cc1e7c0db780080c1b459f4c981bfcbc0fa0bfc41a83aa2cc942adaf0))

- Migrate management APIs to Access v2
  ([`1831a03`](https://github.com/JSChronicles/python-artifactory2/commit/1831a039b28b561de1bac6e8a19c3ed61010f8bd2b2ebba18dab0a1f667ac558))

- Modernize public API and harden client
  ([`0e4074f`](https://github.com/JSChronicles/python-artifactory2/commit/0e4074faaaf3958376a77988a08d51efa3958b5aae77e73a9d1ad9f0cf8d73eb))

### Refactoring

- Share HTTP session across API clients
  ([`14c41d4`](https://github.com/JSChronicles/python-artifactory2/commit/14c41d4eee77b7778258430580c870e3178c9443d4ea3369329ca9545bb9e025))

### Testing

- Standardize suite for modern pytest tooling
  ([`444526d`](https://github.com/JSChronicles/python-artifactory2/commit/444526dd56695a6ee0dac615cca49f67dc03752f87e498efcd087f1a4c963c41))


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
