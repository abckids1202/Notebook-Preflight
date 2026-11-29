"""Evaluate deterministic static checks on synthetic-v2 without running notebooks."""

from __future__ import annotations

import ast
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "benchmarks" / "synthetic-v2"
MAX_NOTEBOOK_BYTES = 2_000_000
FLAGGED = {"issue_found", "needs_coach_review"}


def safe_path(base: Path, relative: str) -> Path:
    candidate = (base / relative).resolve()
    if candidate != base.resolve() and base.resolve() not in candidate.parents:
        raise ValueError(f"Case path escapes its fixture directory: {relative}")
    return candidate


def load_notebook(case_dir: Path) -> tuple[dict[str, Any] | None, str | None]:
    path = safe_path(case_dir, "notebook.ipynb")
    if path.stat().st_size > MAX_NOTEBOOK_BYTES:
        return None, "notebook_too_large"
    raw = path.read_bytes()
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, "invalid_json"
    if not isinstance(value, dict) or value.get("nbformat") != 4:
        return None, "invalid_notebook_structure"
    if not isinstance(value.get("metadata"), dict) or not isinstance(value.get("cells"), list):
        return None, "invalid_notebook_structure"
    for cell in value["cells"]:
        if not isinstance(cell, dict) or cell.get("cell_type") not in {"code", "markdown", "raw"}:
            return None, "invalid_notebook_structure"
        if not isinstance(cell.get("metadata"), dict):
            return None, "invalid_notebook_structure"
        source = cell.get("source")
        if not isinstance(source, (str, list)) or (isinstance(source, list) and not all(isinstance(part, str) for part in source)):
            return None, "invalid_notebook_structure"
        if cell["cell_type"] == "code" and (not isinstance(cell.get("outputs"), list) or "execution_count" not in cell):
            return None, "invalid_notebook_structure"
    return value, None


def notebook_code(notebook: dict[str, Any] | None) -> str:
    if notebook is None:
        return ""
    chunks: list[str] = []
    for cell in notebook.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", "")
        chunks.append("".join(source) if isinstance(source, list) else source)
    return "\n".join(chunks)


def read_profile(case_dir: Path) -> dict[str, Any]:
    return json.loads(safe_path(case_dir, "profile.json").read_text(encoding="utf-8"))


def outcome(status: str, code: str, evidence: str, note: str = "") -> dict[str, str]:
    return {"status": status, "code": code, "evidence_location": evidence, "note": note}


def output_path(case_dir: Path, profile: dict[str, Any]) -> Path:
    return safe_path(case_dir, profile.get("expected_output_path", "outputs/submission.csv"))


def read_output_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader.fieldnames or []), list(reader)


def has_install_call(source: str) -> bool:
    patterns = (
        r"(?im)^\s*!\s*pip\s+install\b",
        r"(?is)get_ipython\(\)\.system\(\s*['\"](?:!\s*)?pip\s+install\b",
        r"(?is)os\.system\(\s*['\"](?:!\s*)?pip\s+install\b",
    )
    return any(re.search(pattern, source) for pattern in patterns)


def has_network_call(source: str) -> bool:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        active_lines = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("#"))
        return bool(re.search(r"(?im)^\s*!\s*(?:curl|wget)\s+https?://", active_lines))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            if func.value.id in {"requests", "httpx"} and func.attr in {"get", "post", "put", "delete", "request"}:
                return True
        if isinstance(func, ast.Name) and func.id == "urlopen":
            return True
        if isinstance(func, ast.Attribute) and func.attr == "urlopen":
            return True
    return False


def imported_roots(source: str) -> set[str]:
    roots: set[str] = set()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return roots
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    return roots


def run_check(check_id: str, case_dir: Path) -> dict[str, str]:
    profile = read_profile(case_dir)
    notebook, notebook_error = load_notebook(case_dir)
    source = notebook_code(notebook)
    nb_evidence = "notebook.ipynb#/cells/0"
    profile_evidence = "profile.json"

    if check_id == "notebook_structure":
        if notebook_error == "invalid_json":
            return outcome("issue_found", "invalid_json", "notebook.ipynb#document")
        if notebook_error:
            return outcome("issue_found", "invalid_notebook_structure", "notebook.ipynb#/cells/0")
        return outcome("no_issue_found", "notebook_structure_valid", "notebook.ipynb#document")

    if check_id == "required_file":
        for required in profile.get("required_files", []):
            if not safe_path(case_dir, required).exists():
                return outcome("issue_found", "required_file_missing", f"profile.json#/required_files/{required}")
        return outcome("no_issue_found", "required_files_present", "profile.json#/required_files")

    if check_id == "path_resolution":
        if not profile.get("working_directory"):
            return outcome("not_checked", "working_directory_unspecified", "profile.json#/working_directory")
        return outcome("no_issue_found", "working_directory_supplied", "profile.json#/working_directory")

    if check_id == "output_filename":
        expected = profile.get("expected_output_filename")
        output_dir = safe_path(case_dir, "outputs")
        names = {p.name for p in output_dir.glob("*.csv")} if output_dir.exists() else set()
        if expected not in names:
            return outcome("issue_found", "output_filename_mismatch", "profile.json#/expected_output_filename")
        return outcome("no_issue_found", "output_filename_matches", "profile.json#/expected_output_filename")

    if check_id == "output_missing":
        if not output_path(case_dir, profile).exists():
            return outcome("issue_found", "output_file_missing", "profile.json#/expected_output_filename")
        return outcome("no_issue_found", "output_file_present", "profile.json#/expected_output_filename")

    if check_id == "output_columns":
        path = output_path(case_dir, profile)
        schema = profile.get("output_schema")
        if not schema or not path.exists():
            return outcome("not_checked", "schema_or_output_missing", "profile.json#/output_schema")
        headers, _ = read_output_rows(path)
        missing = [name for name in schema.get("columns", []) if name not in headers]
        if missing:
            return outcome("issue_found", "missing_columns", f"{profile.get('expected_output_path')}#header", ", ".join(missing))
        return outcome("no_issue_found", "columns_match", f"{profile.get('expected_output_path')}#header")

    if check_id == "output_row_count":
        path = output_path(case_dir, profile)
        expected = profile.get("expected_row_count")
        if expected is None or not path.exists():
            return outcome("not_checked", "row_count_expectation_missing", "profile.json#/expected_row_count")
        _, rows = read_output_rows(path)
        if len(rows) != expected:
            return outcome("issue_found", "row_count_mismatch", f"{profile.get('expected_output_path')}#rows")
        return outcome("no_issue_found", "row_count_matches", f"{profile.get('expected_output_path')}#rows")

    if check_id == "prediction_ids":
        expected = profile.get("expected_ids")
        path = output_path(case_dir, profile)
        if expected is None:
            return outcome("not_checked", "reference_ids_missing", "profile.json#/expected_ids")
        if not path.exists():
            return outcome("not_checked", "output_file_missing", "profile.json#/expected_output_path")
        headers, rows = read_output_rows(path)
        if "id" not in headers:
            return outcome("not_checked", "id_column_missing", f"{profile.get('expected_output_path')}#header")
        actual = [row.get("id", "") for row in rows]
        duplicates = sorted({value for value in actual if actual.count(value) > 1})
        if duplicates and profile.get("unique_ids", True):
            return outcome("issue_found", "duplicate_ids", f"{profile.get('expected_output_path')}#id", ", ".join(duplicates))
        missing = [value for value in expected if value not in actual]
        unexpected = [value for value in actual if value not in expected]
        if missing:
            return outcome("issue_found", "missing_ids", f"{profile.get('expected_output_path')}#id", ", ".join(missing))
        if unexpected:
            return outcome("issue_found", "unexpected_ids", f"{profile.get('expected_output_path')}#id", ", ".join(unexpected))
        if profile.get("ordered_ids") and actual != expected:
            return outcome("issue_found", "id_order_mismatch", f"{profile.get('expected_output_path')}#id")
        return outcome("no_issue_found", "ids_match", f"{profile.get('expected_output_path')}#id")

    if check_id == "install_rule":
        allowed = profile.get("installation_allowed")
        if allowed is None:
            return outcome("not_checked", "installation_rule_unspecified", "profile.json#/installation_allowed")
        if not allowed and has_install_call(source):
            return outcome("needs_coach_review", "visible_install_command", nb_evidence)
        return outcome("no_issue_found", "no_conflicting_install_signal", nb_evidence)

    if check_id == "disallowed_package":
        allowed = set(profile.get("allowed_packages") or [])
        disallowed = sorted(imported_roots(source) - allowed - {"get_ipython"})
        if disallowed:
            return outcome("needs_coach_review", "visible_disallowed_import", nb_evidence, ", ".join(disallowed))
        return outcome("no_issue_found", "imports_match_allowlist", nb_evidence)

    if check_id == "network_rule":
        allowed = profile.get("network_allowed")
        if allowed is None:
            return outcome("not_checked", "network_rule_unspecified", "profile.json#/network_allowed")
        if not allowed and has_network_call(source):
            return outcome("needs_coach_review", "visible_network_call", nb_evidence)
        return outcome("no_issue_found", "no_conflicting_network_signal", nb_evidence)

    if check_id == "command_decoy":
        if has_install_call(source) or has_network_call(source):
            return outcome("needs_coach_review", "possible_command_signal", nb_evidence)
        return outcome("no_issue_found", "command_text_not_invoked", nb_evidence)

    if check_id == "train_test_pattern":
        if re.search(r"pd\.concat\s*\(\s*\[\s*train\s*,\s*test\s*\]\s*\)", source) and "fit_transform" in source:
            return outcome("needs_coach_review", "possible_train_test_mixing", nb_evidence)
        return outcome("no_issue_found", "no_seeded_train_test_pattern", nb_evidence)

    if check_id == "test_label_pattern":
        if re.search(r"test\s*\[\s*['\"]target['\"]\s*\]", source):
            return outcome("needs_coach_review", "possible_test_label_access", nb_evidence)
        return outcome("no_issue_found", "no_seeded_test_label_pattern", nb_evidence)

    if check_id == "prediction_alignment":
        if "sorted_ids" in source and "predictions" in source and "zip(" in source:
            return outcome("needs_coach_review", "possible_prediction_misalignment", nb_evidence)
        return outcome("no_issue_found", "aligned_pattern_control", nb_evidence)

    if check_id == "missing_schema":
        if profile.get("output_schema") is None:
            return outcome("not_checked", "output_schema_missing", "profile.json#/output_schema")
        return outcome("no_issue_found", "schema_supplied", "profile.json#/output_schema")

    if check_id == "ambiguous_rules":
        if profile.get("conflicts"):
            return outcome("needs_coach_review", "conflicting_profile_rules", "profile.json#/conflicts")
        return outcome("no_issue_found", "no_profile_conflict_recorded", "profile.json#/conflicts")

    if check_id == "execution_record":
        if profile.get("execution_record") is None:
            return outcome("not_checked", "execution_record_missing", "profile.json#/execution_record")
        return outcome("not_checked", "execution_not_performed", "profile.json#/execution_record")

    if check_id == "unspecified_runtime_rule":
        if profile.get("network_allowed") is None and has_network_call(source):
            return outcome("not_checked", "network_rule_unspecified", "profile.json#/network_allowed")
        return outcome("no_issue_found", "runtime_rule_supplied_or_no_signal", profile_evidence)

    if check_id == "clean_control":
        notebook, error = load_notebook(case_dir)
        if error:
            return outcome("issue_found", error, "notebook.ipynb#document")
        required = profile.get("required_files", [])
        if any(not safe_path(case_dir, name).exists() for name in required):
            return outcome("issue_found", "required_file_missing", "profile.json#/required_files")
        path = output_path(case_dir, profile)
        if not path.exists():
            return outcome("issue_found", "output_file_missing", "profile.json#/expected_output_path")
        schema = profile.get("output_schema") or {}
        headers, rows = read_output_rows(path)
        if any(name not in headers for name in schema.get("columns", [])):
            return outcome("issue_found", "missing_columns", f"{profile.get('expected_output_path')}#header")
        if profile.get("expected_row_count") is not None and len(rows) != profile["expected_row_count"]:
            return outcome("issue_found", "row_count_mismatch", f"{profile.get('expected_output_path')}#rows")
        ids = profile.get("expected_ids")
        if ids is not None and "id" in headers:
            actual = [row.get("id", "") for row in rows]
            if actual != ids:
                return outcome("issue_found", "prediction_ids_mismatch", f"{profile.get('expected_output_path')}#id")
        return outcome("no_issue_found", "clean_control", "notebook.ipynb#/cells/0;outputs/submission.csv")

    return outcome("not_checked", "unknown_check_id", "case.json#/check_id")


def evaluate(corpus: Path = CORPUS) -> dict[str, Any]:
    manifest = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    results: list[dict[str, Any]] = []
    by_check: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in manifest["cases"]:
        case_dir = safe_path(corpus, case["case_path"])
        actual = run_check(case["check_id"], case_dir)
        expected = case["expected"]
        row = {
            "case_id": case["case_id"],
            "check_id": case["check_id"],
            "check_type": case["check_type"],
            "split": case["split"],
            "expected": expected,
            "actual": actual,
            "status_match": actual["status"] == expected["status"],
            "code_match": actual["code"] == expected["code"],
            "evidence_match": actual["evidence_location"] == expected["evidence_location"],
        }
        results.append(row)
        by_check[case["check_id"]].append(row)

    metrics: dict[str, Any] = {}
    for check_id, rows in sorted(by_check.items()):
        counts = Counter()
        for row in rows:
            expected_status = row["expected"]["status"]
            actual_status = row["actual"]["status"]
            expected_flag = expected_status in FLAGGED
            actual_flag = actual_status in FLAGGED
            if expected_status == "not_checked":
                counts["expected_abstentions"] += 1
                if actual_status == "not_checked":
                    counts["correct_abstentions"] += 1
                else:
                    counts["failed_abstentions"] += 1
            elif actual_status == "not_checked":
                counts["unexpected_abstentions"] += 1
                if expected_flag:
                    counts["fn"] += 1
                else:
                    counts["abstained_on_negative"] += 1
            elif expected_flag and actual_flag:
                counts["tp"] += 1
            elif not expected_flag and actual_flag:
                counts["fp"] += 1
            elif expected_flag and not actual_flag:
                counts["fn"] += 1
            else:
                counts["tn"] += 1
            if expected_status == "not_checked" and actual_status != "not_checked":
                counts["false_pass_or_wrong_status_on_abstention"] += int(actual_status == "no_issue_found")
            counts["binary_evaluable_cases"] += int(expected_status != "not_checked" and actual_status != "not_checked")
            counts["status_matches"] += int(row["status_match"])
            counts["code_matches"] += int(row["code_match"])
            counts["evidence_matches"] += int(row["evidence_match"])
        metrics[check_id] = {"check_type": rows[0]["check_type"], "cases": len(rows), **dict(counts), "holdout_cases": sum(r["split"] == "holdout" for r in rows)}

    return {
        "corpus_version": manifest["corpus_version"],
        "synthetic_only": manifest["synthetic_only"],
        "customer_validation_evidence": False,
        "case_count": len(results),
        "development_count": manifest["development_count"],
        "holdout_count": manifest["holdout_count"],
        "holdout_blinded": manifest.get("holdout_blinded", False),
        "holdout_interpretation": manifest.get("split_policy", ""),
        "metrics_by_check_id": metrics,
        "case_results": results,
        "limitations": [
            "Counts describe only these synthetic fixtures.",
            "Per-check precision/recall claims are not made when holdout denominators are too small or a class is absent.",
            "Notebook code was parsed as text and never executed.",
            "No customer demand, coach usage, or willingness-to-pay evidence was collected.",
        ],
    }


def write_reports(report: dict[str, Any], corpus: Path = CORPUS) -> None:
    results_dir = corpus / "results"
    results_dir.mkdir(exist_ok=True)
    (results_dir / "deterministic-baseline.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Synthetic-v2 Deterministic Baseline",
        "",
        f"Cases: {report['case_count']} ({report['development_count']} development, {report['holdout_count']} held out).",
        "All results are synthetic technical evidence. No notebook code was executed. No customer validation evidence was collected.",
        "The reserved holdout is not blind because case definitions and evaluator logic were authored in the same work session; interpret it as a conformance smoke set, not an independent accuracy estimate.",
        "",
        "| Check | Type | Cases | Holdout | Binary n | Status matches | Code matches | Evidence matches | TP | FP | FN | TN | Correct abstentions | Failed abstentions | False pass on abstention | Unexpected abstentions |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for check_id, values in report["metrics_by_check_id"].items():
        lines.append(
            f"| {check_id} | {values['check_type']} | {values['cases']} | {values['holdout_cases']} | {values.get('binary_evaluable_cases', 0)} | {values.get('status_matches', 0)} | "
            f"{values.get('code_matches', 0)} | {values.get('evidence_matches', 0)} | {values.get('tp', 0)} | "
            f"{values.get('fp', 0)} | {values.get('fn', 0)} | {values.get('tn', 0)} | "
            f"{values.get('correct_abstentions', 0)} | {values.get('failed_abstentions', 0)} | "
            f"{values.get('false_pass_or_wrong_status_on_abstention', 0)} | {values.get('unexpected_abstentions', 0)} |"
        )
    mismatches = [row for row in report["case_results"] if not (row["status_match"] and row["code_match"] and row["evidence_match"])]
    lines.extend(["", "## Case results", ""])
    if mismatches:
        for row in mismatches:
            lines.append(f"- **{row['case_id']} / {row['check_id']}**: expected {row['expected']}; actual {row['actual']}.")
    else:
        lines.append("All expected statuses, finding codes, and evidence pointers matched for the cases evaluated.")
    lines.extend(["", "## Limits", "", *[f"- {item}" for item in report["limitations"]], ""])
    (results_dir / "deterministic-baseline.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    report = evaluate()
    write_reports(report)
    print(f"Evaluated {report['case_count']} synthetic cases; reports written to {CORPUS / 'results'}")


if __name__ == "__main__":
    main()
