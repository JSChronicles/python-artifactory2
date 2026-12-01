from __future__ import annotations

import pytest
import responses

from pyartifactory import ArtifactoryBuild
from pyartifactory.exception import ArtifactoryError, BuildNotFoundError
from pyartifactory.models import (
    AuthModel,
    BuildCreateRequest,
    BuildDeleteRequest,
    BuildDiffResponse,
    BuildError,
    BuildInfo,
    BuildListResponse,
    BuildPromotionRequest,
    BuildPromotionResult,
    BuildProperties,
    BuildRuns,
    Run,
)

URL = "http://localhost:8080/artifactory"
AUTH = ("user", "password_or_apiKey")

BUILD_RUNS = BuildRuns(
    uri=f"{URL}/api/build/build_name",
    builds_numbers=[
        Run(uri="/number", started="2025-09-05T19:55:09.593+0000"),
        Run(uri="/other", started="2025-09-05T19:55:28.040+0000"),
    ],
)
BUILD_INFO = BuildInfo(uri=f"{URL}/api/build/build_name/number")
BUILD_LIST_RESPONSE = BuildListResponse(uri=f"{URL}/api/build")
BUILD_NOT_FOUND_ERROR = BuildError(errors=[{"status": 404, "message": "Not found"}])
BUILD_GENERIC_ERROR = BuildError(errors=[{"status": 500, "message": "Generic error"}])
BUILD_DIFF = BuildDiffResponse()
BUILD_PROMOTION_REQUEST = BuildPromotionRequest(
    source_repo="repo-abc", target_repo="repo-def"
)
BUILD_PROMOTION_RESPONSE = BuildPromotionResult()
BUILD_DELETE_BUILDNUMBERS_REQUEST = BuildDeleteRequest(
    build_name="build", build_numbers=["abc", "123"]
)
BUILD_DELETE_ERROR = BuildError(errors=[{"status": 404, "message": "Not found"}])
BUILD_CREATE_REQUEST = BuildCreateRequest(
    name="a-build", number="build-xx", started="2014-09-30T12:00:19.893+0300"
)


def test_build_model_translates_snake_case_attributes_to_jfrog_keys() -> None:
    wire_data = BUILD_PROMOTION_REQUEST.model_dump(by_alias=True)

    assert BUILD_PROMOTION_REQUEST.source_repo == "repo-abc"
    assert wire_data["sourceRepo"] == "repo-abc"
    assert wire_data["targetRepo"] == "repo-def"
    assert "source_repo" not in wire_data
    assert not hasattr(BUILD_PROMOTION_REQUEST, "sourceRepo")


@responses.activate
def test_get_build_numbers_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name",
        json=BUILD_RUNS.model_dump(by_alias=True),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    get_build_runs = artifactory_build.get_runs("build_name")

    assert isinstance(get_build_runs, BuildRuns)
    assert get_build_runs == BUILD_RUNS


@responses.activate
def test_get_build_numbers_error():
    responses.add(
        responses.GET,
        f"{URL}/api/build/non_build",
        json=BUILD_NOT_FOUND_ERROR.model_dump(),
        status=404,
    )
    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(BuildNotFoundError):
        artifactory_build.get_runs("non_build")


@responses.activate
def test_get_build_info_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/abc",
        json=BUILD_INFO.model_dump(by_alias=True),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    get_build = artifactory_build.get("build_name", "abc")

    assert isinstance(get_build, BuildInfo)
    assert get_build == BUILD_INFO


@responses.activate
@pytest.mark.parametrize(
    "build_num,properties_input,expected_query,error_response,status_code,raised_exc",
    [
        ("11", BuildProperties(), "", BUILD_NOT_FOUND_ERROR, 404, BuildNotFoundError),
        (
            "11",
            BuildProperties(diff="43"),
            "?diff=43",
            BUILD_NOT_FOUND_ERROR,
            404,
            BuildNotFoundError,
        ),
        (
            "11",
            BuildProperties(diff="43", started="2024-08"),
            "?diff=43&started=2024-08",
            BUILD_NOT_FOUND_ERROR,
            404,
            BuildNotFoundError,
        ),
        (
            "11",
            BuildProperties(diff="abc"),
            "?diff=abc",
            BUILD_GENERIC_ERROR,
            500,
            ArtifactoryError,
        ),
        (
            "def",
            BuildProperties(diff="22"),
            "?diff=22",
            BUILD_GENERIC_ERROR,
            500,
            ArtifactoryError,
        ),
    ],
)
def test_get_build_info_errors(
    build_num, properties_input, expected_query, error_response, status_code, raised_exc
):
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/{build_num}{expected_query}",
        json=error_response.model_dump(),
        status=status_code,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(raised_exc):
        artifactory_build.get("build_name", build_num, properties=properties_input)


@responses.activate
@pytest.mark.parametrize(
    "error_response,status_code,raised_exc",
    [
        (BUILD_NOT_FOUND_ERROR, 404, BuildNotFoundError),
        (BUILD_GENERIC_ERROR, 500, ArtifactoryError),
    ],
)
def test_get_build_info_response_error(error_response, status_code, raised_exc):
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/123",
        json=error_response.model_dump(),
        status=status_code,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(raised_exc):
        artifactory_build.get("build_name", "123")


@responses.activate
def test_get_build_info_preserves_unstructured_error() -> None:
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/123",
        body="upstream gateway unavailable",
        status=502,
    )

    with pytest.raises(
        ArtifactoryError, match="HTTP 502.*upstream gateway unavailable"
    ):
        ArtifactoryBuild(AuthModel(url=URL, auth=AUTH)).get("build_name", "123")


@responses.activate
def test_get_build_info_encodes_query_parameters() -> None:
    responses.add(
        responses.GET,
        f"{URL}/api/build/build%2Fname/123?project=team+A%26B",
        json=BUILD_INFO.model_dump(by_alias=True),
        status=200,
    )

    result = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH)).get(
        "build/name", "123", BuildProperties(project="team A&B")
    )

    assert result == BUILD_INFO


@responses.activate
def test_promote_build_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_proj/build_number",
        json=BUILD_INFO.model_dump(by_alias=True),
        status=200,
    )
    promotion_response = BUILD_PROMOTION_REQUEST.model_dump(by_alias=True)
    responses.add(
        responses.POST,
        f"{URL}/api/build/promote/build_proj/build_number",
        json=promotion_response,
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    build_promotion = artifactory_build.promote(
        "build_proj", "build_number", BUILD_PROMOTION_REQUEST
    )

    assert isinstance(build_promotion, BuildPromotionResult)
    assert build_promotion == BUILD_PROMOTION_RESPONSE


@responses.activate
def test_promote_build_errors():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/build_123",
        json=BUILD_NOT_FOUND_ERROR.model_dump(),
        status=404,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(BuildNotFoundError):
        artifactory_build.promote("build_name", "build_123", BUILD_PROMOTION_REQUEST)


@responses.activate
def test_promote_build_error_not_exist():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/123",
        json=BUILD_GENERIC_ERROR.model_dump(),
        status=500,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(ArtifactoryError):
        artifactory_build.promote("build_name", "123", BUILD_PROMOTION_REQUEST)


@responses.activate
def test_list_build():
    responses.add(
        responses.GET,
        f"{URL}/api/build",
        json=BUILD_LIST_RESPONSE.model_dump(by_alias=True),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    build_list = artifactory_build.list()

    assert isinstance(build_list, BuildListResponse)
    assert build_list == BUILD_LIST_RESPONSE


@responses.activate
def test_delete_buildnumbers_success():
    for build_number in BUILD_DELETE_BUILDNUMBERS_REQUEST.build_numbers:
        responses.add(
            responses.GET,
            f"{URL}/api/build/{BUILD_DELETE_BUILDNUMBERS_REQUEST.build_name}/{build_number}",
            json=BUILD_INFO.model_dump(),
            status=200,
        )

    responses.add(
        responses.POST,
        f"{URL}/api/build/delete",
        json=BUILD_DELETE_BUILDNUMBERS_REQUEST.model_dump(by_alias=True),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    artifactory_build.delete(BUILD_DELETE_BUILDNUMBERS_REQUEST)


@responses.activate
def test_delete_all_success():
    delete_all_request = BuildDeleteRequest(build_name="build", delete_all=True)
    delete_payload = delete_all_request.model_dump(
        by_alias=True, exclude={"build_numbers"}
    )
    assert "buildNumbers" not in delete_payload

    responses.add(
        responses.POST, f"{URL}/api/build/delete", json=delete_payload, status=200
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    artifactory_build.delete(delete_all_request)


@responses.activate
def test_delete_build_error_not_exist():
    responses.add(
        responses.GET,
        f"{URL}/api/build/{BUILD_DELETE_BUILDNUMBERS_REQUEST.build_name}/"
        f"{BUILD_DELETE_BUILDNUMBERS_REQUEST.build_numbers[0]}",
        json=BUILD_INFO.model_dump(),
        status=200,
    )
    responses.add(
        responses.GET,
        f"{URL}/api/build/{BUILD_DELETE_BUILDNUMBERS_REQUEST.build_name}/"
        f"{BUILD_DELETE_BUILDNUMBERS_REQUEST.build_numbers[-1]}",
        json=BUILD_GENERIC_ERROR.model_dump(),
        status=500,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(ArtifactoryError):
        artifactory_build.delete(BUILD_DELETE_BUILDNUMBERS_REQUEST)


@responses.activate
def test_rename_build_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name",
        json=BUILD_INFO.model_dump(),
        status=200,
    )
    responses.add(
        responses.POST, f"{URL}/api/build/rename/build_name?to=new_name", status=200
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    artifactory_build.rename("build_name", "new_name")


@responses.activate
def test_rename_build_error_not_exist():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name",
        json=BUILD_NOT_FOUND_ERROR.model_dump(),
        status=404,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(BuildNotFoundError):
        artifactory_build.rename("build_name", "new_name")


@responses.activate
def test_build_diff_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/build_name/123?diff=456",
        json=BUILD_DIFF.model_dump(),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    build_diff = artifactory_build.diff("build_name", "123", "456")

    assert build_diff == BUILD_DIFF


@responses.activate
def test_create_build_success():
    responses.add(
        responses.GET,
        f"{URL}/api/build/{BUILD_CREATE_REQUEST.name}/{BUILD_CREATE_REQUEST.number}",
        json=BUILD_NOT_FOUND_ERROR.model_dump(),
        status=404,
    )
    responses.add(responses.PUT, f"{URL}/api/build", status=204)

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    artifactory_build.create(BUILD_CREATE_REQUEST)


@responses.activate
def test_create_build_error_already_exist():
    responses.add(
        responses.GET,
        f"{URL}/api/build/{BUILD_CREATE_REQUEST.name}/{BUILD_CREATE_REQUEST.number}",
        json=BUILD_INFO.model_dump(),
        status=200,
    )

    artifactory_build = ArtifactoryBuild(AuthModel(url=URL, auth=AUTH))
    with pytest.raises(ArtifactoryError):
        artifactory_build.create(BUILD_CREATE_REQUEST)
