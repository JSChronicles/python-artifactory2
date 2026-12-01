from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactorySearch
from pyartifactory.models import AuthModel

URL = "http://localhost:8080/artifactory"
SHA1 = "451a3c5f8cfa44c5d805379e760b5c512c7d250b"


@responses.activate
def test_aql_search_success() -> None:
    responses.add(
        responses.POST,
        f"{URL}/api/search/aql",
        json={
            "results": [
                {"repo": "libs-release", "path": "org/example", "name": "app.jar"}
            ]
        },
        status=200,
    )
    client = ArtifactorySearch(AuthModel(url=URL))

    result = client.aql('items.find({"repo":"libs-release"}).limit(10)')

    assert result.results[0]["name"] == "app.jar"
    assert responses.calls[0].request.headers["Content-Type"] == "text/plain"


def test_aql_search_rejects_empty_query() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        ArtifactorySearch(AuthModel(url=URL)).aql("  ")


@responses.activate
def test_dependency_build_search_success() -> None:
    responses.add(
        responses.GET,
        f"{URL}/api/search/dependency?sha1={SHA1}",
        json={"results": [{"uri": f"{URL}/api/build/example/1"}]},
        status=200,
    )

    result = ArtifactorySearch(AuthModel(url=URL)).dependency_builds(SHA1.upper())

    assert result.results[0].uri.endswith("/api/build/example/1")


@pytest.mark.parametrize("sha1", ["", "abc", "g" * 40])
def test_dependency_build_search_validates_sha1(sha1: str) -> None:
    with pytest.raises(ValueError, match="40-character hexadecimal"):
        ArtifactorySearch(AuthModel(url=URL)).dependency_builds(sha1)
