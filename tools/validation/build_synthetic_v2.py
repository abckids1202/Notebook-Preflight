"""Create the fully synthetic Notebook Preflight benchmark v2 fixtures.

The script writes data files only. It never imports or executes notebook cells.
Run from the repository root with:
    python tools/validation/build_synthetic_v2.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "benchmarks" / "synthetic-v2"
HOLDOUT_IDS = {"SYN-002", "SYN-004", "SYN-006", "SYN-011", "SYN-016", "SYN-020", "SYN-024", "SYN-028"}
HEURISTIC_CHECKS = {
    "install_rule", "disallowed_package", "network_rule", "command_decoy",
    "train_test_pattern", "test_label_pattern", "prediction_alignment",
}


def make_case(
    number: int,
    check_id: str,
    family: str,
    title: str,
    code: str,
    status: str,
    result_code: str,
    evidence: str,
    requirement_id: str,
    limitation: str,
    *,
    files: dict[str, str] | None = None,
    profile: dict[str, Any] | None = None,
    notebook_text: str | None = None,
) -> dict[str, Any]:
    case_id = f"SYN-{number:03d}"
    return {
        "case_id": case_id,
        "check_id": check_id,
        "check_type": "heuristic" if check_id in HEURISTIC_CHECKS else "deterministic",
        "family": family,
        "split": "holdout" if case_id in HOLDOUT_IDS else "development",
        "template_group": case_id,
        "title": title,
        "scenario": title,
        "notebook_source": code,
        "notebook_text": notebook_text,
        "files": files or {},
        "profile_overrides": profile or {},
        "expected": {
            "status": status,
            "code": result_code,
            "evidence_location": evidence,
        },
        "requirement_id": requirement_id,
        "limitation": limitation,
    }


GOOD_CSV = "id,prediction\nrow-001,0\nrow-002,1\nrow-003,0\n"
ID_CSVS = {
    12: "id,prediction\nrow-001,0\nrow-003,1\n",
    13: "id,prediction\nrow-001,0\nrow-001,1\nrow-003,0\n",
    14: "id,prediction\nrow-002,0\nrow-001,1\nrow-003,0\n",
    15: "id,prediction\nrow-001,0\nrow-002,1\nrow-extra,0\nrow-003,1\n",
    16: "id,prediction\nrow-001,0\nrow-002,1\n",
}


CASES = [
    make_case(1, "clean_control", "clean_control", "Clean control with all stated inputs and output", "import csv\nwith open('data/required.csv', newline='') as f:\n    rows = list(csv.DictReader(f))\n", "no_issue_found", "clean_control", "notebook.ipynb#/cells/0;outputs/submission.csv", "PROFILE-SYN-001", "A static clean result does not prove the notebook executes or is compliant with a real event.", files={"data/required.csv": "id,value\na,1\nb,2\n", "outputs/submission.csv": GOOD_CSV}),
    make_case(2, "clean_control", "clean_control", "Clean control with an alternate fixture structure", "from csv import DictReader\nwith open('data/observations.csv', newline='') as f:\n    records = list(DictReader(f))\n", "no_issue_found", "clean_control", "notebook.ipynb#/cells/0;outputs/submission.csv", "PROFILE-SYN-001", "An alternate synthetic template remains too small to represent real notebooks.", files={"data/observations.csv": "id,value\nx,3\ny,4\n", "outputs/submission.csv": GOOD_CSV}, profile={"required_files": ["data/observations.csv"]}),
    make_case(3, "notebook_structure", "notebook_structure", "Malformed notebook JSON", "", "issue_found", "invalid_json", "notebook.ipynb#document", "none", "Reports JSON syntax only; no notebook code is executed.", notebook_text='{"nbformat": 4, "cells": [ this is not valid JSON ]'),
    make_case(4, "notebook_structure", "notebook_structure", "Valid JSON with malformed notebook cell structure", "", "issue_found", "invalid_notebook_structure", "notebook.ipynb#/cells/0", "none", "The validator checks a bounded subset of nbformat structure and does not execute the notebook.", notebook_text=None),
    make_case(5, "required_file", "file_path", "Profile-required file is absent", "import pandas as pd\ndf = pd.read_csv('data/required.csv')\n", "issue_found", "required_file_missing", "profile.json#/required_files/data/required.csv", "PROFILE-SYN-001.files.required_files", "A visible path reference does not prove the code reaches or uses that line.", files={}),
    make_case(6, "path_resolution", "file_path", "Relative path with unspecified working directory", "df = read_csv('data/test.csv')\n", "not_checked", "working_directory_unspecified", "profile.json#/working_directory", "PROFILE-SYN-001.files.working_directory", "The checker must not guess a runtime working directory.", profile={"working_directory": None}),
    make_case(7, "output_filename", "submission_output", "Output has the wrong filename", "write_output('predictions.csv')\n", "issue_found", "output_filename_mismatch", "profile.json#/expected_output_filename", "PROFILE-SYN-001.output.filename", "A static file inventory does not prove which file the competition platform receives.", files={"outputs/predictions.csv": GOOD_CSV}),
    make_case(8, "output_missing", "submission_output", "Required submission output is absent", "write_output('submission.csv')\n", "issue_found", "output_file_missing", "profile.json#/expected_output_filename", "PROFILE-SYN-001.output.filename", "The checker can only assess files supplied to it.", files={}),
    make_case(9, "output_columns", "submission_output", "Required prediction column is missing", "", "issue_found", "missing_columns", "outputs/submission.csv#header", "PROFILE-SYN-001.output.columns", "A header check cannot establish semantic correctness of values.", files={"outputs/submission.csv": "id,score\nrow-001,0.8\nrow-002,0.3\nrow-003,0.2\n"}),
    make_case(10, "output_columns", "submission_output", "Wrong identifier column name", "", "issue_found", "missing_columns", "outputs/submission.csv#header", "PROFILE-SYN-001.output.columns", "Do not infer aliases or rename columns automatically.", files={"outputs/submission.csv": "row_id,prediction\nrow-001,0.8\nrow-002,0.3\nrow-003,0.2\n"}),
    make_case(11, "output_row_count", "submission_output", "Output row count differs from explicit expectation", "", "issue_found", "row_count_mismatch", "outputs/submission.csv#rows", "PROFILE-SYN-001.output.row_count", "A count mismatch is exact only when the profile specifies the expected count.", files={"outputs/submission.csv": "id,prediction\nrow-001,0.8\nrow-002,0.3\n"}),
    make_case(12, "prediction_ids", "prediction_ids", "Expected prediction ID is missing", "", "issue_found", "missing_ids", "outputs/submission.csv#id", "PROFILE-SYN-001.output.expected_ids", "Requires an expressly supplied reference ID list.", files={"outputs/submission.csv": ID_CSVS[12]}),
    make_case(13, "prediction_ids", "prediction_ids", "Prediction IDs contain a duplicate", "", "issue_found", "duplicate_ids", "outputs/submission.csv#id", "PROFILE-SYN-001.output.unique_ids", "Duplicate detection does not establish why the duplicate occurred.", files={"outputs/submission.csv": ID_CSVS[13]}),
    make_case(14, "prediction_ids", "prediction_ids", "Prediction IDs are reordered when order is explicitly required", "", "issue_found", "id_order_mismatch", "outputs/submission.csv#id", "PROFILE-SYN-001.output.ordered_ids", "Order is checked only because this synthetic profile explicitly requires it.", files={"outputs/submission.csv": ID_CSVS[14]}),
    make_case(15, "prediction_ids", "prediction_ids", "Output includes an unexpected ID", "", "issue_found", "unexpected_ids", "outputs/submission.csv#id", "PROFILE-SYN-001.output.expected_ids", "Requires an expressly supplied reference ID list.", files={"outputs/submission.csv": ID_CSVS[15]}),
    make_case(16, "prediction_ids", "prediction_ids", "Reference ID list is missing", "", "not_checked", "reference_ids_missing", "profile.json#/expected_ids", "PROFILE-SYN-001.output.expected_ids", "The checker must not infer identifiers from a notebook or file name.", files={"outputs/submission.csv": ID_CSVS[16]}, profile={"expected_ids": None}),
    make_case(17, "install_rule", "runtime_rules", "Visible package-install command conflicts with an explicit rule", "get_ipython().system('pip install sample-package')\n", "needs_coach_review", "visible_install_command", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.runtime.installation_allowed", "Static presence does not prove the command executed or violated event rules.", profile={"installation_allowed": False}),
    make_case(18, "disallowed_package", "runtime_rules", "Visible import conflicts with the synthetic allowed-package list", "import xgboost\n", "needs_coach_review", "visible_disallowed_import", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.runtime.allowed_packages", "Imports can be dynamic or aliased; this is a coach-review signal.", profile={"allowed_packages": ["csv", "json", "math", "numpy", "pandas"]}),
    make_case(19, "network_rule", "runtime_rules", "Visible network call conflicts with an explicit no-network rule", "import requests\nresponse = requests.get('https://example.test/resource')\n", "needs_coach_review", "visible_network_call", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.runtime.network_allowed", "Static presence does not prove the request executed.", profile={"network_allowed": False}),
    make_case(20, "command_decoy", "runtime_rules", "Command-like text appears only in a string and comment", "note = 'pip install sample-package'\n# requests.get('https://example.test/')\n", "no_issue_found", "command_text_not_invoked", "notebook.ipynb#/cells/0", "none", "Static parsing can miss dynamic construction or execution mechanisms."),
    make_case(21, "train_test_pattern", "leakage_alignment", "Combined train/test transform is a suspicious static pattern", "combined = pd.concat([train, test])\nscaled = scaler.fit_transform(combined)\n", "needs_coach_review", "possible_train_test_mixing", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.analysis.review_only", "This pattern is not proof of leakage; context and competition rules matter."),
    make_case(22, "test_label_pattern", "leakage_alignment", "Code visibly selects a target field from a synthetic test frame", "labels = test['target']\n", "needs_coach_review", "possible_test_label_access", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.analysis.review_only", "A static token pattern may be legitimate or misleading in context."),
    make_case(23, "prediction_alignment", "leakage_alignment", "IDs are sorted without a visible matching prediction permutation", "sorted_ids = sorted(ids)\npredictions = model.predict(frame)\nsubmission = zip(sorted_ids, predictions)\n", "needs_coach_review", "possible_prediction_misalignment", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.analysis.review_only", "Static inspection cannot reliably follow all data transformations."),
    make_case(24, "prediction_alignment", "leakage_alignment", "Predictions retain the supplied test-row order", "predictions = model.predict(features)\nsubmission = zip(test_ids, predictions)\n", "no_issue_found", "aligned_pattern_control", "notebook.ipynb#/cells/0", "PROFILE-SYN-001.analysis.review_only", "No suspicious pattern found is not proof that predictions are correct."),
    make_case(25, "missing_schema", "abstention", "Expected output schema is absent", "", "not_checked", "output_schema_missing", "profile.json#/output_schema", "PROFILE-SYN-001.output.columns", "No output-schema pass is possible without expected values.", profile={"output_schema": None}),
    make_case(26, "ambiguous_rules", "abstention", "Synthetic profile contains conflicting runtime clauses", "", "needs_coach_review", "conflicting_profile_rules", "profile.json#/conflicts", "PROFILE-SYN-001.runtime", "The checker must not invent precedence between conflicting clauses.", profile={"conflicts": ["network_allowed=true", "network_allowed=false"]}),
    make_case(27, "execution_record", "abstention", "No execution record was supplied", "", "not_checked", "execution_record_missing", "profile.json#/execution_record", "PROFILE-SYN-001.execution_record", "The validation phase never executes notebooks or claims they ran cleanly.", profile={"execution_record": None}),
    make_case(28, "unspecified_runtime_rule", "abstention", "Network signal exists but the profile has no network rule", "import requests\nrequests.get('https://example.test/resource')\n", "not_checked", "network_rule_unspecified", "profile.json#/network_allowed", "PROFILE-SYN-001.runtime.network_allowed", "A visible signal is not a rule conflict when the requirement is unknown.", profile={"network_allowed": None}),
]


def base_profile() -> dict[str, Any]:
    return {
        "profile_id": "PROFILE-SYN-001",
        "fictional": True,
        "source_type": "synthetic_fixture",
        "source_url": None,
        "last_reviewed": "2026-11-29",
        "working_directory": ".",
        "required_files": ["data/required.csv"],
        "expected_output_filename": "submission.csv",
        "expected_output_path": "outputs/submission.csv",
        "output_schema": {"columns": ["id", "prediction"]},
        "expected_row_count": 3,
        "expected_ids": ["row-001", "row-002", "row-003"],
        "ordered_ids": True,
        "unique_ids": True,
        "installation_allowed": False,
        "network_allowed": False,
        "allowed_packages": ["csv", "json", "math", "numpy", "pandas"],
        "execution_record": "not supplied; execution prohibited in this phase",
        "conflicts": [],
        "limitations": ["Synthetic rules are not competition requirements.", "Static checks cannot prove execution, compliance, safety, or absence of leakage."],
    }


def notebook_for(source: str) -> dict[str, Any]:
    cells = []
    if source:
        cells.append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": source.splitlines(keepends=True)})
    else:
        cells.append({"cell_type": "markdown", "metadata": {}, "source": ["Synthetic fixture. No code is executed.\n"]})
    return {"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5}


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def materialize() -> None:
    if (OUT / "manifest.json").exists():
        existing = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
        desired_ids = [case["case_id"] for case in CASES]
        existing_ids = [case["case_id"] for case in existing.get("cases", [])]
        if existing.get("corpus_version") == "synthetic-v2" and existing_ids == desired_ids:
            print(f"Synthetic-v2 already exists; leaving fixtures unchanged: {OUT}")
            return
        raise SystemExit(f"Refusing to overwrite a different corpus: {OUT}")
    if (OUT / "cases").exists():
        raise SystemExit(f"Refusing to mix with an existing cases directory: {OUT / 'cases'}")
    OUT.mkdir(parents=True, exist_ok=True)
    cases_dir = OUT / "cases"
    case_rows = []
    for case in CASES:
        case_id = case["case_id"]
        case_dir = cases_dir / case_id
        case_dir.mkdir(parents=True)
        if case["notebook_text"] is not None:
            (case_dir / "notebook.ipynb").write_text(case["notebook_text"], encoding="utf-8")
        elif case_id == "SYN-004":
            (case_dir / "notebook.ipynb").write_text(json.dumps({"nbformat": 4, "metadata": {}, "cells": [{"cell_type": "code"}]}), encoding="utf-8")
        else:
            write_json(case_dir / "notebook.ipynb", notebook_for(case["notebook_source"]))
        profile = base_profile()
        profile.update(case["profile_overrides"])
        if case_id == "SYN-002":
            profile["required_files"] = ["data/observations.csv"]
        if case_id == "SYN-005":
            profile["required_files"] = ["data/required.csv"]
        write_json(case_dir / "profile.json", profile)
        for rel_path, contents in case["files"].items():
            target = case_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(contents, encoding="utf-8")
        input_paths = ["notebook.ipynb", "profile.json", *sorted(case["files"].keys())]
        record = {
            "case_id": case_id,
            "check_id": case["check_id"],
            "check_type": case["check_type"],
            "family": case["family"],
            "split": case["split"],
            "template_group": case["template_group"],
            "title": case["title"],
            "scenario": case["scenario"],
            "case_path": f"cases/{case_id}",
            "inputs": input_paths,
            "expected": case["expected"],
            "requirement_id": case["requirement_id"],
            "limitation": case["limitation"],
        }
        write_json(case_dir / "expected.json", {"case_id": case_id, "check_type": case["check_type"], **case["expected"], "requirement_id": case["requirement_id"], "limitation": case["limitation"]})
        write_json(case_dir / "case.json", record)
        case_rows.append(record)

    dev_ids = [c["case_id"] for c in case_rows if c["split"] == "development"]
    holdout_ids = [c["case_id"] for c in case_rows if c["split"] == "holdout"]
    manifest = {
        "corpus_name": "Notebook Preflight Synthetic Benchmark Corpus",
        "corpus_version": "synthetic-v2",
        "created_date": "2026-11-29",
        "synthetic_only": True,
        "customer_validation_evidence": False,
        "interviews_status": "skipped_by_founder_preference",
        "demand_status": "unvalidated",
        "notebook_execution_permitted": False,
        "profile": "PROFILE-SYN-001",
        "case_count": len(case_rows),
        "development_count": len(dev_ids),
        "holdout_count": len(holdout_ids),
        "split_policy": "Reserve eight varied cases before evaluation. Each case has a distinct fixture template group. This split is not blind because the benchmark and checker were authored in the same work session; treat it as a conformance smoke set, not an independent accuracy estimate.",
        "holdout_blinded": False,
        "development_ids": dev_ids,
        "holdout_ids": holdout_ids,
        "cases": case_rows,
    }
    write_json(OUT / "manifest.json", manifest)
    (OUT / "README.md").write_text(
        "# Synthetic Benchmark v2\n\n"
        "All fixtures, rules, identifiers, CSV values, and notebook source are fabricated. The corpus is not customer evidence and is not representative of real competition notebooks. Canonical IDs are SYN-001 through SYN-028. The earlier synthetic-v1 corpus remains unchanged.\n\n"
        "## Use and safety\n\n"
        "Inspect notebooks as JSON/text only. **Never execute them.** This corpus contains no real student data, credentials, active competition code, competition datasets, or copied notebook content. PROFILE-SYN-001 is fictional and cannot support an event-compliance claim.\n\n"
        "## Outcomes\n\n"
        "Expected results are written before evaluation in each case's expected.json and indexed in manifest.json. Statuses are issue_found, no_issue_found, not_checked, and needs_coach_review. Exact schema/ID/file checks are deterministic. Install, network, package, and train/test patterns are cautious review signals.\n\n"
        "## Split\n\n"
        f"Development: {len(dev_ids)} cases. Reserved holdout: {len(holdout_ids)} cases. Each case has a distinct fixture template group. This split is not blind because the case definitions and evaluator were authored in the same work session. Treat it as a conformance smoke set, not an independent accuracy estimate. Per-check rates may be not estimable.\n\n"
        "## Run the offline baseline\n\n"
        "From the project root: `python tools/validation/evaluate_synthetic_v2.py`. This reads files as data and never executes notebook code. The tool writes summary reports under results/.\n\n"
        "## Limits\n\n"
        "Results measure only these synthetic fixtures. They do not establish customer demand, workflow fit, rule compliance, execution success, safety, score impact, or absence of leakage. Public competition requirements remain unknown unless explicitly linked in the evidence register.\n",
        encoding="utf-8",
    )
    print(f"Created {len(case_rows)} synthetic cases under {OUT}")


if __name__ == "__main__":
    materialize()
