from __future__ import annotations

from backend.ai_provider import AIConfig, eligible_findings, validate_explanations
from backend.checks import PROFILE, run_checks


def test_provider_configuration_requires_complete_secure_settings(monkeypatch) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)
    assert AIConfig.from_environment() is None

    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", "http://example.test/v1/chat/completions")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_MODEL", "synthetic-model")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", "synthetic-key")
    assert AIConfig.from_environment() is None

    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", "https://example.test/v1/chat/completions")
    assert AIConfig.from_environment().api_key == "synthetic-key"


def test_ai_context_contains_only_redacted_eligible_findings() -> None:
    secret = "synthetic-secret-987654"
    result = run_checks(
        notebook_text='{"cells":[{"cell_type":"code","execution_count":null,"metadata":{},"outputs":[],"source":["api_key = \'synthetic-secret-987654\'\\n","requests.get(\'https://example.test\')"]}],"metadata":{},"nbformat":4,"nbformat_minor":5}',
        notebook_name="synthetic.ipynb", submission_text=None, submission_name=None,
        profile=PROFILE,
    )
    context = eligible_findings(result["findings"])
    assert context
    assert all(secret not in item["redacted_excerpt"] for item in context)
    assert all("allowed_citations" in item for item in context)
    assert not any("submission" in item["check_name"].lower() for item in context)


def test_structured_results_require_existing_citations_and_safe_claims() -> None:
    context = [{
        "finding_id": "network-cell-0", "allowed_citations": ["cell-0", "PROFILE-SYN-001.network_allowed"],
    }]
    valid = {"explanations": [{
        "finding_id": "network-cell-0", "explanation": "Review the request against the supplied rule.",
        "priority": "medium", "citations": ["cell-0"],
    }]}
    assert len(validate_explanations(context, valid)) == 1

    forged = {"explanations": [{
        **valid["explanations"][0], "citations": ["cell-999"],
    }]}
    assert validate_explanations(context, forged) == []

    prohibited = {"explanations": [{
        **valid["explanations"][0], "explanation": "This notebook is compliant and safe.",
    }]}
    assert validate_explanations(context, prohibited) == []

    safety = {"explanations": [{
        **valid["explanations"][0], "explanation": "This is a safety issue.",
    }]}
    assert validate_explanations(context, safety) == []
