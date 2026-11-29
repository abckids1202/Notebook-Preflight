from tools.validation.check_ai_integration import main


def test_provider_smoke_check_requires_explicit_synthetic_send_opt_in(monkeypatch, capsys) -> None:
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", "https://provider.example/v1/chat/completions")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_MODEL", "synthetic-test-model")
    monkeypatch.setenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", "synthetic-test-key")

    assert main([]) == 2
    assert "No provider request sent" in capsys.readouterr().out


def test_provider_smoke_check_skips_without_server_side_configuration(monkeypatch, capsys) -> None:
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_ENDPOINT", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_MODEL", raising=False)
    monkeypatch.delenv("NOTEBOOK_PREFLIGHT_AI_API_KEY", raising=False)

    assert main(["--send-synthetic-fixture"]) == 2
    output = capsys.readouterr().out
    assert "SKIP" in output
    assert "provider configuration" in output
