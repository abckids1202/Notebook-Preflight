from __future__ import annotations

import ast
import json
from dataclasses import replace
from pathlib import Path

from backend.checks import MAX_CSV_RECORDS, PROFILE, SyntheticProfile, parse_notebook, run_checks


def notebook(source: str = "print('synthetic')") -> str:
    return json.dumps({
        "cells": [{
            "cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": source.splitlines(keepends=True),
        }],
        "metadata": {}, "nbformat": 4, "nbformat_minor": 5,
    })


def review(
    *, text: str | None = "id,prediction\nrow-001,0\nrow-002,1\nrow-003,0\n",
    name: str | None = "submission.csv",
    notebook_text: str | None = None,
    available_files: list[str] | None = None,
    profile: SyntheticProfile = PROFILE,
) -> dict:
    return run_checks(
        notebook_text=notebook_text or notebook(),
        notebook_name="practice.ipynb",
        submission_text=text,
        submission_name=name,
        available_files=available_files,
        profile=profile,
    )


def finding(result: dict, check_id: str) -> dict:
    return next(item for item in result["findings"] if item["id"] == check_id)


def test_notebook_structure_and_malformed_documents() -> None:
    parsed, error = parse_notebook(notebook())
    assert error is None
    assert parsed["nbformat"] == 4

    malformed = review(notebook_text="{not json")
    assert finding(malformed, "notebook-structure")["status"] == "issue_found"
    assert malformed["notebook_executed"] is False

    bad_cell = json.dumps({"cells": [None], "metadata": {}, "nbformat": 4})
    parsed, error = parse_notebook(bad_cell)
    assert parsed is None
    assert "Cell 0" in error


def test_submission_columns_filename_rows_and_alignment_are_exact() -> None:
    mismatched = review(text="prediction,id\n0,row-001\n1,row-002\n0,row-003\n")
    assert finding(mismatched, "submission-columns")["status"] == "issue_found"
    assert finding(mismatched, "submission-ids")["status"] == "no_issue_found"

    wrong_rows = review(text="id,prediction\nrow-001,0\n")
    assert finding(wrong_rows, "submission-row-count")["status"] == "issue_found"

    wrong_name = review(name="predictions.csv")
    assert finding(wrong_name, "submission-filename")["status"] == "issue_found"
    wrong_case = review(name="Submission.csv")
    assert finding(wrong_case, "submission-filename")["status"] == "issue_found"

    wrong_ids = review(text="id,prediction\nrow-001,0\nrow-001,1\nrow-x,0\n")
    ids = finding(wrong_ids, "submission-ids")
    assert ids["status"] == "issue_found"
    assert "duplicate IDs" in ids["evidence"]
    assert "missing IDs" in ids["evidence"]
    assert "unexpected IDs" in ids["evidence"]

    bom_csv = review(text="\ufeffid,prediction\nrow-001,0\nrow-002,1\nrow-003,0\n")
    assert finding(bom_csv, "submission-columns")["status"] == "no_issue_found"


def test_csv_record_limit_accepts_exact_boundary_and_counts_blank_records() -> None:
    exact_limit = review(text="id,prediction\n" + "\n" * MAX_CSV_RECORDS)
    assert exact_limit["error"] is None
    assert finding(exact_limit, "submission-row-count")["evidence"] == (
        f"Found {MAX_CSV_RECORDS} data rows; expected 3."
    )

    over_limit = review(text="id,prediction\n" + "\n" * (MAX_CSV_RECORDS + 1))
    assert over_limit["error"] == (
        f"The submission CSV exceeds the {MAX_CSV_RECORDS:,}-data-record limit."
    )
    assert over_limit["error_status_code"] == 413
    assert over_limit["findings"] == []


def test_csv_record_limit_rejects_first_record_over_limit_without_partial_findings() -> None:
    csv_text = "id,prediction\n" + "synthetic-row,0\n" * (MAX_CSV_RECORDS + 1)
    result = review(text=csv_text)
    assert result["error_status_code"] == 413
    assert result["findings"] == []


def test_csv_parser_error_is_explicit_and_has_no_partial_findings() -> None:
    too_wide_field = "x" * 131_073
    result = review(text=f"id,prediction\n{too_wide_field},0\n")
    assert result["error"] == "The submission CSV could not be parsed."
    assert result["error_status_code"] == 400
    assert result["findings"] == []


def test_reordered_ids_and_missing_reference_data() -> None:
    reordered = review(text="id,prediction\nrow-002,0\nrow-001,1\nrow-003,0\n")
    assert "order differs" in finding(reordered, "submission-ids")["evidence"]

    no_reference = review(profile=replace(PROFILE, reference_ids=None))
    assert finding(no_reference, "submission-ids")["status"] == "not_checked"

    no_schema = review(profile=replace(PROFILE, schema_defined=False, required_columns=()))
    assert finding(no_schema, "submission-columns")["status"] == "not_checked"


def test_missing_evidence_never_becomes_a_pass() -> None:
    result = review(text=None)
    assert finding(result, "submission-csv")["status"] == "not_checked"
    assert finding(result, "submission-columns")["status"] == "not_checked"
    assert finding(result, "submission-row-count")["status"] == "not_checked"
    assert finding(result, "submission-ids")["status"] == "not_checked"
    assert finding(result, "required-input-files")["status"] == "not_checked"

    profile_missing = replace(PROFILE, expected_row_count=None)
    row_count = finding(review(profile=profile_missing), "submission-row-count")
    assert row_count["status"] == "not_checked"


def test_file_inventory_and_static_warnings_include_evidence() -> None:
    absent = review(available_files=["outputs/submission.csv"])
    assert finding(absent, "required-input-files")["status"] == "issue_found"
    supplied = review(available_files=["data/required.csv", "outputs/submission.csv"])
    assert finding(supplied, "required-input-files")["status"] == "no_issue_found"

    source = "get_ipython().system('pip install sample-package')\nrequests.get('https://example.test')"
    result = review(notebook_text=notebook(source))
    flagged = [item for item in result["findings"] if item["status"] == "needs_coach_review"]
    assert {item["check_name"] for item in flagged} >= {"Visible package-install command", "Visible network request"}
    assert all("#cell:" in item["evidence_location"] and item["evidence"] for item in flagged)
    assert all("prove" in item["limitation"] for item in flagged)


def test_secret_like_text_is_redacted_in_findings() -> None:
    secret = "synthetic-secret-987654"
    result = review(notebook_text=notebook(f"api_key = '{secret}'"))
    issue = next(item for item in result["findings"] if item["check_name"] == "Possible exposed credential")
    assert secret not in issue["evidence"]
    assert "[REDACTED]" in issue["evidence"]


def test_comments_and_ordinary_strings_do_not_trigger_command_findings() -> None:
    source = "note = 'pip install sample-package'\n# requests.get('https://example.test')\n"
    result = review(notebook_text=notebook(source))
    assert not any(item["check_name"] in {"Visible package-install command", "Visible network request"} for item in result["findings"])


def test_size_and_file_type_bounds_return_clear_errors() -> None:
    wrong_notebook = run_checks(
        notebook_text=notebook(), notebook_name="notebook.txt", submission_text=None,
        submission_name=None,
    )
    assert wrong_notebook["error"] == "Choose a .ipynb notebook file."

    too_large = run_checks(
        notebook_text=" " * (2 * 1024 * 1024 + 1), notebook_name="notebook.ipynb",
        submission_text=None, submission_name=None,
    )
    assert "2 MB" in too_large["findings"][0]["evidence"]

    wrong_csv = review(name="submission.json")
    assert wrong_csv["error"] == "The selected submission must be a .csv file."


def test_production_source_has_no_notebook_execution_import_or_call() -> None:
    for source_path in (Path("backend/checks.py"), Path("backend/app.py"), Path("backend/ai_provider.py")):
        source = source_path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported = set()
        calls = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.add(node.func.id)
                elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    if node.func.value.id in {"os", "subprocess"} and node.func.attr in {"system", "Popen", "run", "call"}:
                        calls.add(node.func.attr)
        assert not imported.intersection({"nbclient", "papermill", "subprocess", "shell"})
        assert not calls.intersection({"exec", "eval", "system"})
