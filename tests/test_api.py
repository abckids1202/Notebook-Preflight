from __future__ import annotations

import json
import urllib.request

from fastapi.testclient import TestClient

from backend.app import CORPUS_DIR, create_app
from backend.ai_provider import eligible_findings
from backend.checks import MAX_CSV_RECORDS


def local_client(app=None, client_ip="127.0.0.1"):
    wrapped = app or create_app()

    class ClientAddressOverride:
        def __init__(self, inner):
            self.inner = inner

        async def __call__(self, scope, receive, send):
            scope = dict(scope)
            scope["client"] = (client_ip, 4444)
            await self.inner(scope, receive, send)

    return TestClient(ClientAddressOverride(wrapped), base_url="http://127.0.0.1")


def test_health_profile_fixture_routes_are_synthetic_and_hide_answer_keys(monkeypatch) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)
    with local_client() as client:
        assert client.get("/api/health").json() == {"ok": True, "ai_configured": False}
        profile = client.get("/api/profile").json()
        assert profile["source_type"] == "synthetic"
        assert "reference_ids" not in profile

        sample = client.get("/api/fixtures/SYN-001")
        assert sample.status_code == 200
        payload = sample.json()
        assert payload["case_id"] == "SYN-001"
        assert "expected" not in payload
        assert "expected.json" not in payload
        assert "notebook_text" in payload

        assert client.get("/api/fixtures/../../README.md").status_code == 404

        assets_dir = CORPUS_DIR.parents[1] / "frontend" / "dist" / "assets"
        if assets_dir.is_dir():
            asset_name = next(path.name for path in assets_dir.iterdir() if path.is_file())
            asset_response = client.get(f"/assets/{asset_name}", headers={"Origin": "http://127.0.0.1:8000"})
            assert asset_response.status_code == 200


def test_review_returns_a_complete_synthetic_result_and_never_executes(monkeypatch) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)
    monkeypatch.setattr(urllib.request, "urlopen", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("unexpected external request")))
    with local_client() as client:
        fixture = client.get("/api/fixtures/SYN-001").json()
        response = client.post("/api/review", json={
            "profile_id": "PROFILE-SYN-001",
            "fixture_case_id": "SYN-001",
            "notebook_name": fixture["notebook_name"],
            "notebook_text": fixture["notebook_text"],
            "submission_name": fixture["submission_name"],
            "submission_text": fixture["submission_text"],
            "available_files": fixture["available_files"],
        })
        assert response.status_code == 200
        result = response.json()
        assert result["notebook_executed"] is False
        assert result["customer_validation_evidence"] is False
        assert result["profile_version"]
        assert {item["status"] for item in result["findings"]} <= {
            "issue_found", "no_issue_found", "not_checked", "needs_coach_review",
        }


def test_all_28_fixture_expectations_match_the_live_check_status() -> None:
    manifest = json.loads((CORPUS_DIR / "manifest.json").read_text(encoding="utf-8"))
    case_to_finding = {
        "clean_control": "notebook-structure",
        "notebook_structure": "notebook-structure",
        "required_file": "required-input-files",
        "path_resolution": "profile-working-directory",
        "output_filename": "submission-filename",
        "output_missing": "expected-output-file",
        "output_columns": "submission-columns",
        "output_row_count": "submission-row-count",
        "prediction_ids": "submission-ids",
        "missing_schema": "submission-columns",
        "ambiguous_rules": "profile-conflicts",
        "execution_record": "execution-record",
        "unspecified_runtime_rule": "network-rule",
    }
    with local_client() as client:
        for record in manifest["cases"]:
            fixture_response = client.get(f"/api/fixtures/{record['case_id']}")
            assert fixture_response.status_code == 200, record["case_id"]
            fixture = fixture_response.json()
            posted = client.post("/api/review", json={
                "profile_id": fixture["profile_id"],
                "fixture_case_id": record["case_id"],
                "notebook_name": fixture["notebook_name"],
                "notebook_text": fixture["notebook_text"],
                "submission_name": fixture["submission_name"],
                "submission_text": fixture["submission_text"],
                "available_files": fixture["available_files"],
            })
            assert posted.status_code == 200, (record["case_id"], posted.text)
            findings = posted.json()["findings"]
            actual_status = None
            if record["check_id"] in {"install_rule", "disallowed_package", "network_rule", "prediction_alignment"}:
                tokens = {
                    "install_rule": "install-",
                    "disallowed_package": "disallowed-import-",
                    "network_rule": "network-",
                    "prediction_alignment": "possible-alignment-",
                }[record["check_id"]]
                if record["check_id"] == "network_rule" and fixture["case_id"] == "SYN-028":
                    target = "network-rule"
                    actual_status = next(item["status"] for item in findings if item["id"] == target)
                else:
                    matching = [item for item in findings if item["id"].startswith(tokens)]
                    actual_status = matching[0]["status"] if matching else "no_issue_found"
            elif record["check_id"] in {"train_test_pattern", "test_label_pattern"}:
                matching = [item for item in findings if item["id"].startswith("possible-leakage-")]
                actual_status = matching[0]["status"] if matching else "no_issue_found"
            elif record["check_id"] == "command_decoy":
                actual_status = "needs_coach_review" if any(item["category"] == "heuristic" and item["status"] == "needs_coach_review" for item in findings) else "no_issue_found"
            else:
                target = case_to_finding[record["check_id"]]
                matches = [item for item in findings if item["id"] == target]
                assert matches, (record["case_id"], record["check_id"], [item["id"] for item in findings])
                actual_status = matches[0]["status"]
            assert actual_status == record["expected"]["status"], (
                record["case_id"], record["check_id"], record["expected"]["status"], actual_status,
            )
            if record["check_id"] == "clean_control":
                exact_ids = {
                    "notebook-structure", "required-input-files", "submission-filename", "submission-csv",
                    "submission-columns", "submission-row-count", "submission-ids", "static-signals",
                }
                clean_results = [item for item in findings if item["id"] in exact_ids]
                assert len(clean_results) == len(exact_ids), record["case_id"]
                assert all(item["status"] == "no_issue_found" for item in clean_results), (
                    record["case_id"], [(item["id"], item["status"]) for item in clean_results],
                )


def test_unknown_profile_non_loopback_and_external_origin_are_rejected() -> None:
    with local_client() as client:
        assert client.get("/api/fixtures/SYN-999").status_code == 404
        response = client.post("/api/review", json={
            "profile_id": "real-competition", "notebook_name": "notebook.ipynb", "notebook_text": "{}",
        })
        assert response.status_code == 400

    with local_client(client_ip="192.0.2.10") as client:
        assert client.get("/api/health").status_code == 403

    with local_client() as client:
        response = client.get("/api/health", headers={"Origin": "https://untrusted.example"})
        assert response.status_code == 403


def test_ai_is_off_by_default_and_only_runs_after_opt_in(monkeypatch) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)

    class Provider:
        calls = 0

        def explain(self, findings):
            self.calls += 1
            return [{
                "finding_id": item["finding_id"], "explanation": "Review this signal against the supplied fictional rule.",
                "priority": "medium", "citations": item["allowed_citations"][:1],
            } for item in eligible_findings(findings)]

    provider = Provider()
    with local_client(create_app(ai_provider=provider)) as client:
        fixture = client.get("/api/fixtures/SYN-019").json()
        payload = {
            "profile_id": fixture["profile_id"], "fixture_case_id": "SYN-019",
            "notebook_name": fixture["notebook_name"], "notebook_text": fixture["notebook_text"],
            "submission_name": fixture["submission_name"], "submission_text": fixture["submission_text"],
            "available_files": fixture["available_files"],
        }
        without_opt_in = client.post("/api/review", json=payload).json()
        assert provider.calls == 0
        assert without_opt_in["ai_status"] == "not_requested"

        opted_in = client.post("/api/review", json={**payload, "ai_opt_in": True}).json()
        assert provider.calls == 1
        assert opted_in["ai_status"] == "added"
        assert any(item["ai_explanation"] for item in opted_in["findings"])

        no_signal_notebook = json.dumps({
            "cells": [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["x = 1"]}],
            "metadata": {}, "nbformat": 4, "nbformat_minor": 5,
        })
        no_signal = client.post("/api/review", json={**payload, "notebook_text": no_signal_notebook, "ai_opt_in": True}).json()
        assert provider.calls == 1
        assert no_signal["ai_status"] == "no_eligible_findings"


def test_request_size_limit() -> None:
    with local_client() as client:
        response = client.post("/api/review", content=b"x" * (8 * 1024 * 1024 + 1), headers={"Content-Type": "application/json"})
        assert response.status_code == 413


def test_review_rejects_over_limit_csv_with_413_and_no_partial_findings() -> None:
    with local_client() as client:
        fixture = client.get("/api/fixtures/SYN-001").json()
        response = client.post("/api/review", json={
            "profile_id": fixture["profile_id"],
            "fixture_case_id": fixture["case_id"],
            "notebook_name": fixture["notebook_name"],
            "notebook_text": fixture["notebook_text"],
            "submission_name": "submission.csv",
            "submission_text": "id,prediction\n" + "synthetic-row,0\n" * (MAX_CSV_RECORDS + 1),
            "available_files": fixture["available_files"],
        })

    assert response.status_code == 413
    assert response.json() == {
        "detail": f"The submission CSV exceeds the {MAX_CSV_RECORDS:,}-data-record limit."
    }


def test_review_reports_csv_parse_failure_without_partial_findings() -> None:
    with local_client() as client:
        fixture = client.get("/api/fixtures/SYN-001").json()
        response = client.post("/api/review", json={
            "profile_id": fixture["profile_id"],
            "fixture_case_id": fixture["case_id"],
            "notebook_name": fixture["notebook_name"],
            "notebook_text": fixture["notebook_text"],
            "submission_name": "submission.csv",
            "submission_text": f"id,prediction\n{'x' * 131_073},0\n",
            "available_files": fixture["available_files"],
        })

    assert response.status_code == 400
    assert response.json() == {"detail": "The submission CSV could not be parsed."}
