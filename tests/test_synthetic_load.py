from __future__ import annotations

import pytest

from tools.validation.run_synthetic_load import _load_local_fixture, validate_target


def test_load_fixture_is_the_bundled_synthetic_case() -> None:
    fixture = _load_local_fixture()

    assert fixture["case_id"] == "SYN-001"
    assert fixture["profile_id"] == "PROFILE-SYN-001"
    assert fixture["notebook_text"]
    assert fixture["submission_text"].startswith("id,prediction\n")
    assert fixture["available_files"] == ["data/required.csv", "outputs/submission.csv"]


def test_loopback_target_is_allowed_without_remote_flags() -> None:
    assert validate_target(
        "http://127.0.0.1:8000/", allow_hosted=False, confirm_synthetic_only=False, invite=""
    ) == "http://127.0.0.1:8000"


@pytest.mark.parametrize("target", ["https://example.test", "http://192.0.2.20:8000"])
def test_remote_target_requires_explicit_synthetic_opt_in(target: str) -> None:
    with pytest.raises(ValueError, match="--allow-hosted and --confirm-synthetic-only"):
        validate_target(target, allow_hosted=False, confirm_synthetic_only=False, invite="")


def test_remote_target_requires_https_and_test_invite() -> None:
    with pytest.raises(ValueError, match="HTTPS"):
        validate_target(
            "http://example.test:8000", allow_hosted=True, confirm_synthetic_only=True, invite="short-test-invite"
        )
    with pytest.raises(ValueError, match="NOTEBOOK_PREFLIGHT_TEST_INVITE"):
        validate_target("https://example.test", allow_hosted=True, confirm_synthetic_only=True, invite="")


def test_hosted_loopback_target_still_requires_explicit_confirmation() -> None:
    with pytest.raises(ValueError, match="--confirm-synthetic-only"):
        validate_target("https://127.0.0.1:8443", allow_hosted=True, confirm_synthetic_only=False, invite="test-token")


def test_origin_rejects_credentials_paths_queries_and_fragments() -> None:
    for target in (
        "http://user:pass@127.0.0.1:8000",
        "http://127.0.0.1:8000/api",
        "http://127.0.0.1:8000/?token=secret",
        "http://127.0.0.1:8000/#secret",
    ):
        with pytest.raises(ValueError, match="origin"):
            validate_target(target, allow_hosted=False, confirm_synthetic_only=False, invite="")
