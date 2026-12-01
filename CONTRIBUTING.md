# Development and contributing

## Requirements

- [uv](https://docs.astral.sh/uv/) for Python installation, dependency management, and packaging
- Git for source control

The project supports Python 3.14 and 3.15. uv installs a compatible interpreter automatically when needed.

## Set up the project

```bash
git clone https://github.com/anancarv/python-artifactory.git
cd python-artifactory
uv sync --all-groups
uv run prek install
```

The package uses a `src/` layout, so run development commands through uv to ensure tests exercise the installed project.

## Validate changes

```bash
uv lock --check
uv run ruff format --check .
uv run ruff check .
uv run ty check
uv run pytest
uv build
```

To apply the formatter and safe lint fixes:

```bash
uv run ruff format .
uv run ruff check --fix .
```

Ruff is the project's only formatter and linter. Add or update tests for every behavioral change.
