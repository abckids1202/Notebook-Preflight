from __future__ import annotations

import json
import time

import pytest
from fastapi.testclient import TestClient

import backend.app as app_module
from backend.app import create_app
from backend.invites import InvalidInvite, create_invite, verify_invite
from backend.runtime import RuntimeConfigurationError, RuntimeSettings
from backend.serve import listen_port


def hosted_settings(**overrides) -> RuntimeSettings:
    values = {
        "mode": "hosted",
        "allowed_hosts": ("demo.example.test",),
        "public_origin": "https://demo.example.test",
        "invite_signing_key": b"k" * 32,
        "max_concurrent_reviews": 2,
    }
    values.update(overrides)
    return RuntimeSettings(**values)


def hosted_client(settings: RuntimeSettings | None = None) -> TestClient:
    return TestClient(create_app(settings=settings or hosted_settings()), base_url="https://demo.example.test")


def test_invites_are_signed_scoped_and_expire_within_one_day() -> None:
    key = b"s" * 32
    token = create_invite(key, "https://demo.example.test", now=1000, ttl_seconds=60)
    assert verify_invite(token, key, now=1059)
    with pytest.raises(InvalidInvite):
        verify_invite(token, key, now=1060)
    with pytest.raises(InvalidInvite):
        verify_invite(token, b"x" * 32, now=1010)
    with pytest.raises(ValueError):
        create_invite(key, "http://demo.example.test")
    with pytest.raises(ValueError):
        create_invite(key, "https://demo.example.test", ttl_seconds=24 * 60 * 60 + 1)


def test_hosted_environment_fails_closed_without_required_values(monkeypatch) -> None:
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_MODE", "hosted")
    for name in (
        "NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS",
        "NOTEBOOK_PREFLIGHT_PUBLIC_ORIGIN",
        "NOTEBOOK_PREFLIGHT_INVITE_SIGNING_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(RuntimeConfigurationError):
        RuntimeSettings.from_environment()


def test_hosted_review_requires_invite_and_accepts_only_exact_fixture(monkeypatch) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)
    with hosted_client() as client:
        assert client.get("/api/health").json() == {
            "ok": True, "ai_configured": False, "hosted_demo": True, "official_profile_ready": False,
        }
        assert client.get("/api/profile").status_code == 401
        assert client.get("/api/fixtures").status_code == 401
        assert client.get("/api/fixtures/SYN-001").status_code == 401

        token = create_invite(b"k" * 32, "https://demo.example.test")
        headers = {"Authorization": f"Bearer {token}"}
        profile_response = client.get("/api/profile", headers=headers)
        assert profile_response.status_code == 200
        profile = profile_response.json()
        assert profile["deployment_mode"] == "hosted"
        assert profile["local_file_review_enabled"] is False
        assert client.get("/api/fixtures", headers=headers).status_code == 200

        fixture = client.get("/api/fixtures/SYN-001", headers=headers).json()
        response = client.post("/api/review", json=fixture)
        assert response.status_code == 401

        response = client.post("/api/review", json={
            "profile_id": fixture["profile_id"],
            "fixture_case_id": fixture["case_id"],
            "notebook_name": fixture["notebook_name"],
            "notebook_text": fixture["notebook_text"],
            "submission_name": fixture["submission_name"],
            "submission_text": fixture["submission_text"],
            "available_files": fixture["available_files"],
        }, headers=headers)
        assert response.status_code == 200
        assert response.json()["notebook_executed"] is False

        changed = json.loads(json.dumps(fixture))
        changed.update({"profile_id": fixture["profile_id"], "fixture_case_id": fixture["case_id"]})
        changed["notebook_text"] += "\n# not part of bundled fixture"
        rejected = client.post("/api/review", json=changed, headers=headers)
        assert rejected.status_code == 403

        arbitrary = {
            "profile_id": fixture["profile_id"], "notebook_name": "student.ipynb",
            "notebook_text": fixture["notebook_text"], "submission_text": None,
        }
        assert client.post("/api/review", json=arbitrary, headers=headers).status_code == 403


def test_hosted_mode_rejects_wrong_host_and_origin() -> None:
    with hosted_client() as client:
        wrong_host = client.get("/api/health", headers={"Host": "evil.example.test"})
        assert wrong_host.status_code == 403
        wrong_origin = client.get("/api/health", headers={"Origin": "https://evil.example.test"})
        assert wrong_origin.status_code == 403


def test_hosted_mode_ignores_ai_configuration_and_injected_provider(monkeypatch) -> None:
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", "https://provider.example.test/v1")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_MODEL", "synthetic-test")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", "synthetic-test-key")
    app = create_app(ai_provider=object(), settings=hosted_settings())
    assert app.state.ai_provider is None
    with TestClient(app, base_url="https://demo.example.test") as client:
        assert client.get("/api/health").json()["ai_configured"] is False


def test_hosted_responses_add_security_and_no_store_headers() -> None:
    with hosted_client() as client:
        response = client.get("/api/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["strict-transport-security"].startswith("max-age=")


def test_readiness_requires_a_readable_fixture_corpus(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(app_module, "CORPUS_DIR", tmp_path)
    with hosted_client() as client:
        response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json() == {"ready": False}


def test_readiness_succeeds_when_the_fixture_corpus_is_complete() -> None:
    with hosted_client() as client:
        response = client.get("/api/ready")
    assert response.status_code == 200
    assert response.json() == {"ready": True}


@pytest.mark.parametrize(
    ("environment", "expected"),
    [({}, 10000), ({"PORT": "8000"}, 8000), ({"PORT": "65535"}, 65535)],
)
def test_container_port_uses_platform_value_or_render_default(environment, expected) -> None:
    assert listen_port(environment) == expected


@pytest.mark.parametrize("value", ["", "abc", "0", "65536", "-1"])
def test_container_port_rejects_invalid_values(value) -> None:
    with pytest.raises(ValueError, match="PORT must be an integer"):
        listen_port({"PORT": value})
