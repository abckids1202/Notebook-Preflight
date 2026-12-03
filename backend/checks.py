"""Deterministic checks and cautious static signals for the synthetic MVP."""

from __future__ import annotations

import csv
import io
import json
import re
import ast
from collections import Counter
from dataclasses import dataclass
from typing import Any


MAX_NOTEBOOK_BYTES = 2 * 1024 * 1024
MAX_CSV_BYTES = 2 * 1024 * 1024
MAX_CSV_RECORDS = 10_000
MAX_CELLS = 500
MAX_CELL_CHARS = 100_000
MAX_EVIDENCE_CHARS = 240


class CSVInputError(ValueError):
    """A rejected CSV input with an HTTP status suitable for the local API."""

    status_code = 400


class CSVRecordLimitError(CSVInputError):
    status_code = 413


def _csv_error_result(profile: SyntheticProfile, error: CSVInputError) -> dict[str, Any]:
    return {
        "error": str(error),
        "error_status_code": error.status_code,
        "profile_id": profile.profile_id,
        "profile_version": profile.version,
        "findings": [],
        "notebook_executed": False,
    }


def _parse_csv_summary(submission_text: str) -> tuple[list[str] | None, int, list[str] | None]:
    """Parse at most MAX_CSV_RECORDS records and retain only the header and IDs."""
    reader = csv.reader(io.StringIO(submission_text, newline=""))
    try:
        header = next(reader, None)
        if header and header[0]:
            header[0] = header[0].removeprefix("\ufeff")
        id_index = header.index("id") if header and "id" in header else None
        actual_ids: list[str] | None = [] if id_index is not None else None
        record_count = 0
        for row in reader:
            record_count += 1
            if record_count > MAX_CSV_RECORDS:
                raise CSVRecordLimitError(
                    f"The submission CSV exceeds the {MAX_CSV_RECORDS:,}-data-record limit."
                )
            if actual_ids is not None and id_index is not None:
                actual_ids.append(row[id_index] if id_index < len(row) else "")
        return header, record_count, actual_ids
    except csv.Error as error:
        raise CSVInputError("The submission CSV could not be parsed.") from error


@dataclass(frozen=True)
class SyntheticProfile:
    profile_id: str = "PROFILE-SYN-001"
    version: str = "1.0.0"
    last_reviewed: str = "2026-11-29"
    name: str = "Synthetic Practice Profile"
    source_type: str = "synthetic"
    source_note: str = "Fictional requirements for local technical testing; not an official competition profile."
    expected_output_filename: str = "submission.csv"
    expected_output_path: str = "outputs/submission.csv"
    required_columns: tuple[str, ...] = ("id", "prediction")
    schema_defined: bool = True
    expected_row_count: int | None = 3
    reference_ids: tuple[str, ...] | None = ("row-001", "row-002", "row-003")
    unique_ids: bool = True
    ordered_ids: bool = True
    required_files: tuple[str, ...] = ("data/required.csv",)
    internet_allowed: bool | None = False
    installation_allowed: bool | None = False
    working_directory: str | None = "."
    allowed_packages: tuple[str, ...] = ("csv", "json", "math", "numpy", "pandas")
    profile_conflicts: tuple[str, ...] = ()
    execution_record: str | None = "not supplied; execution prohibited in this phase"


PROFILE = SyntheticProfile()

SECRET_PATTERNS = (
    re.compile(r"(?i)(\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"])([^'\"\r\n]{4,})(['\"]?)"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
)

LOCAL_PATH_PATTERNS = (
    re.compile(r"(?i)(?:/kaggle/input/|/content/|/home/[^\s'\"]+|~/[^\s'\"]+)"),
    re.compile(r"(?i)\b[A-Z]:\\Users\\[^\s'\"]+"),
)

FORBIDDEN_AI_CLAIMS = re.compile(r"(?i)\b(?:safe|safety|compliant|compliance|leak[- ]free|no leakage|guaranteed to run|execution succeeded|successfully executed)\b")


def redact_secrets(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        if pattern.groups == 3:
            redacted = pattern.sub(lambda match: f"{match.group(1)}[REDACTED]{match.group(3)}", redacted)
        else:
            redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def _excerpt(text: str, start: int = 0, end: int | None = None) -> str:
    cleaned = text[start:end]
    cleaned = "".join(char for char in cleaned if char in "\n\t" or ord(char) >= 32)
    cleaned = redact_secrets(cleaned).strip()
    if len(cleaned) > MAX_EVIDENCE_CHARS:
        cleaned = cleaned[: MAX_EVIDENCE_CHARS - 1] + "…"
    return cleaned


def _finding(
    *,
    check_id: str,
    name: str,
    status: str,
    severity: str,
    location: str,
    evidence: str,
    requirement_id: str | None,
    next_step: str,
    limitation: str,
    category: str = "deterministic",
) -> dict[str, Any]:
    return {
        "id": check_id,
        "check_name": name,
        "category": category,
        "severity": severity,
        "status": status,
        "evidence_location": location,
        "evidence": redact_secrets(evidence)[:MAX_EVIDENCE_CHARS],
        "requirement_id": requirement_id,
        "suggested_next_step": next_step,
        "coach_decision": "unresolved",
        "coach_note": "",
        "limitation": limitation,
        "ai_explanation": None,
        "ai_priority": None,
    }


def _cell_sources(notebook: dict[str, Any]) -> list[tuple[int, str, str]]:
    result: list[tuple[int, str, str]] = []
    used_ids: set[str] = set()
    for index, cell in enumerate(notebook["cells"]):
        source = cell.get("source", "")
        if isinstance(source, list):
            source = "".join(source)
        proposed_id = cell.get("id")
        cell_id = proposed_id if isinstance(proposed_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", proposed_id) else f"cell-{index}"
        if cell_id in used_ids:
            cell_id = f"cell-{index}"
        while cell_id in used_ids:
            cell_id += "_"
        used_ids.add(cell_id)
        result.append((index, str(cell_id), source))
    return result


def parse_notebook(notebook_text: str) -> tuple[dict[str, Any] | None, str | None]:
    if len(notebook_text.encode("utf-8", errors="replace")) > MAX_NOTEBOOK_BYTES:
        return None, "The notebook exceeds the 2 MB limit."
    try:
        value = json.loads(notebook_text)
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
        return None, "The file is not valid notebook JSON."
    if not isinstance(value, dict) or value.get("nbformat") != 4:
        return None, "The notebook must be a notebook-format version 4 document."
    if not isinstance(value.get("metadata"), dict) or not isinstance(value.get("cells"), list):
        return None, "The notebook is missing required document structure."
    if len(value["cells"]) > MAX_CELLS:
        return None, f"The notebook exceeds the {MAX_CELLS}-cell processing limit."
    total_chars = 0
    for index, cell in enumerate(value["cells"]):
        if not isinstance(cell, dict) or cell.get("cell_type") not in {"code", "markdown", "raw"}:
            return None, f"Cell {index} has an unsupported or missing cell type."
        if not isinstance(cell.get("metadata"), dict):
            return None, f"Cell {index} is missing metadata."
        source = cell.get("source")
        if isinstance(source, list) and all(isinstance(part, str) for part in source):
            source = "".join(source)
        if not isinstance(source, str):
            return None, f"Cell {index} has an invalid source field."
        if len(source) > MAX_CELL_CHARS:
            return None, f"Cell {index} exceeds the {MAX_CELL_CHARS:,}-character processing limit."
        total_chars += len(source)
        if total_chars > MAX_NOTEBOOK_BYTES:
            return None, "Notebook cell text exceeds the processing limit."
        if cell["cell_type"] == "code" and (not isinstance(cell.get("outputs"), list) or "execution_count" not in cell):
            return None, f"Code cell {index} is missing basic notebook fields."
    return value, None


def _check_status(
    *, check_id: str, name: str, status: str, location: str, evidence: str,
    requirement_id: str | None, severity: str = "info", next_step: str,
    limitation: str, category: str = "deterministic",
) -> dict[str, Any]:
    return _finding(
        check_id=check_id, name=name, status=status, severity=severity,
        location=location, evidence=evidence, requirement_id=requirement_id,
        next_step=next_step, limitation=limitation, category=category,
    )


def _scan_cells(cells: list[tuple[int, str, str]], profile: SyntheticProfile) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for index, cell_id, source in cells:
        location = f"notebook.ipynb#cell:{cell_id}"

        install_evidence = _active_install_evidence(source)
        if install_evidence and profile.installation_allowed is False:
            findings.append(_check_status(
                check_id=f"install-{cell_id}", name="Visible package-install command",
                status="needs_coach_review", severity="medium", location=location,
                evidence=_excerpt(install_evidence),
                requirement_id="PROFILE-SYN-001.installation_allowed", next_step="Compare this visible command with the event's current runtime rules.",
                limitation="Static text cannot prove that this command ran or violated an event rule.", category="heuristic",
            ))

        if profile.allowed_packages:
            imports = _imported_roots(source)
            disallowed = sorted(imports - set(profile.allowed_packages) - {"get_ipython"})
            if disallowed:
                findings.append(_check_status(
                    check_id=f"disallowed-import-{cell_id}", name="Visible import outside the synthetic package list",
                    status="needs_coach_review", severity="medium", location=location,
                    evidence=", ".join(disallowed), requirement_id="PROFILE-SYN-001.allowed_packages",
                    next_step="Check the event's package rules and confirm the environment provides this import.",
                    limitation="An import pattern does not establish whether a package is installed, used, or disallowed by a real event.", category="heuristic",
                ))

        network_evidence = _active_network_evidence(source)
        if network_evidence and profile.internet_allowed is False:
            findings.append(_check_status(
                check_id=f"network-{cell_id}", name="Visible network request",
                status="needs_coach_review", severity="medium", location=location,
                evidence=_excerpt(network_evidence),
                requirement_id="PROFILE-SYN-001.network_allowed", next_step="Check the event's internet rule and inspect this code path.",
                limitation="A visible request does not prove network activity occurred.", category="heuristic",
            ))

        for pattern in LOCAL_PATH_PATTERNS:
            match = pattern.search(source)
            if match:
                findings.append(_check_status(
                    check_id=f"local-path-{cell_id}", name="Hard-coded local path",
                    status="needs_coach_review", severity="low", location=location,
                    evidence=_excerpt(source, match.start(), match.end()),
                requirement_id="PROFILE-SYN-001.working_directory", next_step="Confirm the path exists in the intended environment or replace it with a portable relative path.",
                    limitation="Static path matching cannot determine the runtime working directory or available files.", category="heuristic",
                ))
                break

        for pattern in SECRET_PATTERNS:
            match = pattern.search(source)
            if match:
                findings.append(_check_status(
                    check_id=f"secret-{cell_id}", name="Possible exposed credential",
                    status="needs_coach_review", severity="high", location=location,
                    evidence=_excerpt(source, max(0, match.start() - 28), min(len(source), match.end() + 8)),
                    requirement_id=None, next_step="Inspect the source locally. If this is a real credential, remove it and rotate it.",
                    limitation="This is a pattern match and may be a placeholder; the matched value is redacted.", category="heuristic",
                ))
                break

        lowered = source.lower()
        suspicious = (
            ("pd.concat" in lowered and "train" in lowered and "test" in lowered and "fit_transform" in lowered)
            or re.search(r"test\s*\[\s*['\"](?:target|label)['\"]\s*\]", source, re.I)
        )
        if suspicious:
            findings.append(_check_status(
                check_id=f"possible-leakage-{cell_id}", name="Possible train/test or label concern",
                status="needs_coach_review", severity="medium", location=location,
                evidence=_excerpt(source), requirement_id="R-SYN-REVIEW",
                next_step="Review the data flow and competition instructions manually.",
                limitation="A static code pattern cannot establish data leakage or a rule violation.", category="heuristic",
            ))

        if "sorted_ids" in lowered and "predictions" in lowered and "zip(" in lowered:
            findings.append(_check_status(
                check_id=f"possible-alignment-{cell_id}", name="Possible prediction/ID alignment concern",
                status="needs_coach_review", severity="medium", location=location,
                evidence=_excerpt(source), requirement_id="R-SYN-REVIEW",
                next_step="Trace the same row permutation through IDs and predictions.",
                limitation="Static inspection cannot follow all data transformations or prove a mismatch.", category="heuristic",
            ))
    return findings


def _active_install_evidence(source: str) -> str | None:
    """Find visible IPython shell installs or parsed Python system calls, not comments/strings."""
    for line in source.splitlines():
        if re.match(r"^\s*(?:!|%)(?:pip|conda)\s+install\b", line):
            return line
    try:
        tree = ast.parse(source)
    except (SyntaxError, RecursionError):
        return None
    lines = source.splitlines()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        is_system = (
            isinstance(func, ast.Attribute)
            and func.attr == "system"
            and isinstance(func.value, ast.Call)
            and isinstance(func.value.func, ast.Name)
            and func.value.func.id == "get_ipython"
        ) or (
            isinstance(func, ast.Attribute)
            and func.attr == "system"
            and isinstance(func.value, ast.Name)
            and func.value.id == "os"
        )
        if is_system and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            command = node.args[0].value
            if re.match(r"^\s*(?:!|%?)(?:pip|conda)\s+install\b", command):
                line_number = getattr(node, "lineno", 1)
                return lines[line_number - 1] if 0 < line_number <= len(lines) else command
    return None


def _active_network_evidence(source: str) -> str | None:
    """Find actual parsed request calls, or explicit shell download commands."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, RecursionError):
        tree = None
    if tree is not None:
        lines = source.splitlines()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            matched = (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id in {"requests", "httpx"}
                and func.attr in {"get", "post", "put", "delete", "request"}
            ) or (isinstance(func, ast.Name) and func.id == "urlopen") or (
                isinstance(func, ast.Attribute) and func.attr == "urlopen"
            )
            if matched:
                line_number = getattr(node, "lineno", 1)
                return lines[line_number - 1] if 0 < line_number <= len(lines) else source
    for line in source.splitlines():
        if re.match(r"^\s*!\s*(?:curl|wget)\s+https?://", line):
            return line
    return None


def _imported_roots(source: str) -> set[str]:
    try:
        tree = ast.parse(source)
    except (SyntaxError, RecursionError):
        return set()
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    return roots


def run_checks(
    *,
    notebook_text: str,
    notebook_name: str,
    submission_text: str | None,
    submission_name: str | None,
    available_files: list[str] | None = None,
    profile: SyntheticProfile = PROFILE,
) -> dict[str, Any]:
    if not notebook_name.lower().endswith(".ipynb"):
        return {"error": "Choose a .ipynb notebook file.", "profile_id": profile.profile_id, "profile_version": profile.version, "findings": []}
    notebook, error = parse_notebook(notebook_text)
    if error:
        finding = _check_status(
            check_id="notebook-structure", name="Notebook structure", status="issue_found",
            severity="high", location="notebook.ipynb#document", evidence=error,
            requirement_id="R-NBFORMAT-4", next_step="Choose a valid notebook-format v4 file.",
            limitation="The app parses notebook JSON as data and never executes cells.",
        )
        return {"error": None, "profile_id": profile.profile_id, "profile_version": profile.version, "findings": [finding], "notebook_executed": False}

    findings: list[dict[str, Any]] = [_check_status(
        check_id="notebook-structure", name="Notebook structure", status="no_issue_found",
        location="notebook.ipynb#document", evidence=f"Notebook-format v{notebook['nbformat']} document with {len(notebook['cells'])} cells.",
        requirement_id="R-NBFORMAT-4", next_step="Review other findings; this check covered basic document structure only.",
        limitation="A structurally valid notebook is not evidence that it runs or follows competition rules.",
    )]
    cells = _cell_sources(notebook)

    if profile.working_directory is None:
        findings.append(_check_status(
            check_id="profile-working-directory", name="Working directory requirement", status="not_checked",
            location=f"{profile.profile_id}#working_directory", evidence="The profile does not specify a working directory.",
            requirement_id=f"{profile.profile_id}.working_directory", next_step="Confirm the event's working-directory rule before interpreting relative paths.",
            limitation="A notebook parse cannot determine the platform's working directory.",
        ))
    if profile.internet_allowed is None:
        network_present = any(_active_network_evidence(source) for _, _, source in cells)
        findings.append(_check_status(
            check_id="network-rule", name="Internet rule", status="not_checked",
            location=f"{profile.profile_id}#network_allowed", evidence="The profile does not state whether internet access is allowed." + (" A visible request pattern is present." if network_present else ""),
            requirement_id=f"{profile.profile_id}.network_allowed", next_step="Confirm the event's internet rule before treating network code as a conflict.",
            limitation="Missing rule information cannot produce a pass or a rule-conflict finding.",
        ))
    if profile.installation_allowed is None:
        findings.append(_check_status(
            check_id="installation-rule", name="Package-installation rule", status="not_checked",
            location=f"{profile.profile_id}#installation_allowed", evidence="The profile does not state whether package installation is allowed.",
            requirement_id=f"{profile.profile_id}.installation_allowed", next_step="Confirm the event's installation rule before judging visible install commands.",
            limitation="Missing rule information cannot produce a pass or a rule-conflict finding.",
        ))
    if profile.profile_conflicts:
        findings.append(_check_status(
            check_id="profile-conflicts", name="Conflicting profile requirements", status="needs_coach_review",
            severity="medium", location=f"{profile.profile_id}#conflicts", evidence="; ".join(profile.profile_conflicts),
            requirement_id=f"{profile.profile_id}.conflicts", next_step="Resolve the conflicting profile statements before applying them.",
            limitation="A synthetic conflict signal does not interpret the underlying real event rules.", category="heuristic",
        ))
    if profile.execution_record is None:
        execution_evidence = "No execution record was supplied. Notebook execution was not performed."
    else:
        execution_evidence = "Notebook execution was not performed by this app. " + profile.execution_record
    findings.append(_check_status(
        check_id="execution-record", name="Execution evidence", status="not_checked",
        location=f"{profile.profile_id}#execution_record", evidence=execution_evidence,
        requirement_id=f"{profile.profile_id}.execution_record", next_step="Run a clean-start check only in the event-approved environment and record it separately.",
        limitation="This app never executes notebook cells and cannot validate runtime behavior.",
    ))

    if available_files is None:
        findings.append(_check_status(
            check_id="required-input-files", name="Required input files", status="not_checked",
            location=f"{profile.profile_id}#required_files", evidence="No companion-file inventory was supplied.",
            requirement_id="R-SYN-FILES", next_step="Supply an eligible file inventory before checking referenced input paths.",
            limitation="The app cannot determine whether referenced files exist from notebook text alone.",
        ))
    else:
        safe_names = {name.replace("\\", "/").lstrip("./") for name in available_files}
        missing = [name for name in profile.required_files if name not in safe_names]
        findings.append(_check_status(
            check_id="required-input-files", name="Required input files",
            status="issue_found" if missing else "no_issue_found",
            severity="high" if missing else "info", location=f"{profile.profile_id}#required_files",
            evidence=("Missing from supplied synthetic file inventory: " + ", ".join(missing)) if missing else "All profile-required paths are listed in the supplied inventory.",
            requirement_id="R-SYN-FILES", next_step="Add the required file or confirm the profile requirement before sign-off." if missing else "Continue reviewing the remaining checks.",
            limitation="File inventory matching does not prove a notebook reads the file successfully.",
        ))

    if available_files is not None and not profile.working_directory and any(name.startswith(("./", "../")) for name in profile.required_files):
        findings.append(_check_status(
            check_id="relative-path-resolution", name="Relative path resolution", status="not_checked",
            location=f"{profile.profile_id}#working_directory", evidence="Relative file requirements exist but the working directory is unspecified.",
            requirement_id=f"{profile.profile_id}.working_directory", next_step="Supply the approved working directory before judging relative paths.",
            limitation="File inventory matching does not establish the runtime path base.",
        ))

    if submission_text is None or not submission_text.strip():
        missing_status = "not_checked"
        message = "No submission CSV was selected."
        findings.append(_check_status(
            check_id="submission-csv", name="Submission file", status=missing_status,
            location="submission.csv", evidence=message, requirement_id="R-SYN-SUBMISSION",
            next_step="Select the generated CSV if you want submission checks.",
            limitation="CSV schema, row count, and ID checks were not run.",
        ))
        for check_id, name, rule_id in (
            ("submission-columns", "Submission columns", "R-SYN-COLUMNS"),
            ("submission-row-count", "Submission row count", "R-SYN-ROW-COUNT"),
            ("submission-ids", "Prediction ID alignment", "R-SYN-IDS"),
        ):
            findings.append(_check_status(
                check_id=check_id, name=name, status="not_checked", location=f"{profile.profile_id}#{check_id}",
                evidence="Submission file is missing.", requirement_id=rule_id,
                next_step="Select the generated CSV to run this check.", limitation="Missing input never counts as a pass.",
            ))
        listed_paths = {name.replace("\\", "/").removeprefix("./") for name in (available_files or [])}
        if available_files is not None and profile.expected_output_path not in listed_paths:
            findings.append(_check_status(
                check_id="expected-output-file", name="Expected output file", status="issue_found",
                severity="high", location=f"{profile.profile_id}#expected_output_filename",
                evidence=f"Required output '{profile.expected_output_filename}' was not listed in the supplied synthetic file inventory.",
                requirement_id=f"{profile.profile_id}.output.filename", next_step="Add the required output file or confirm the profile requirement.",
                limitation="An empty selection is normally not checked; this fixture-specific issue is based on the explicit supplied file inventory.",
            ))
    elif len(submission_text.encode("utf-8")) > MAX_CSV_BYTES:
        return {"error": "The submission CSV exceeds the 2 MB limit.", "profile_id": profile.profile_id, "profile_version": profile.version, "findings": [], "notebook_executed": False}
    elif not (submission_name or "").lower().endswith(".csv"):
        return {"error": "The selected submission must be a .csv file.", "profile_id": profile.profile_id, "profile_version": profile.version, "findings": [], "notebook_executed": False}
    else:
        try:
            headers, data_row_count, actual_ids = _parse_csv_summary(submission_text)
        except CSVInputError as error:
            return _csv_error_result(profile, error)

        filename_matches = (submission_name or "") == profile.expected_output_filename
        findings.append(_check_status(
            check_id="submission-filename", name="Submission filename",
            status="no_issue_found" if filename_matches else "issue_found",
            severity="info" if filename_matches else "high",
            location="submission.csv#filename",
            evidence=f"Selected: {submission_name or 'unknown'}; expected: {profile.expected_output_filename}.",
            requirement_id="R-SYN-SUBMISSION-NAME",
            next_step="No action for this filename check." if filename_matches else "Rename or regenerate the output using the profile filename.",
            limitation="Filename matching does not prove the event platform received this file.",
        ))
        findings.append(_check_status(
            check_id="submission-csv", name="Submission file", status="no_issue_found",
            location=(submission_name or "submission.csv"), evidence="CSV file selected and within the processing limit.",
            requirement_id="R-SYN-SUBMISSION", next_step="Review the schema and ID checks below.",
            limitation="File selection does not prove the platform will accept the submission.",
        ))
        if not profile.schema_defined:
            findings.append(_check_status(
                check_id="submission-columns", name="Submission columns", status="not_checked",
                location=f"{submission_name or 'submission.csv'}#header", evidence="The profile does not supply an expected schema.",
                requirement_id="R-SYN-COLUMNS", next_step="Add a reviewed schema before checking columns.",
                limitation="Missing expected values cannot produce a pass.",
            ))
        elif not headers:
            findings.append(_check_status(
                check_id="submission-columns", name="Submission columns", status="issue_found",
                severity="high", location=f"{submission_name or 'submission.csv'}#header", evidence="CSV header is missing or empty.",
                requirement_id="R-SYN-COLUMNS", next_step="Add the exact columns required by the synthetic profile.",
                limitation="This checks the header only; it does not validate prediction meaning.",
            ))
        else:
            columns_match = headers == list(profile.required_columns)
            findings.append(_check_status(
                check_id="submission-columns", name="Submission columns",
                status="no_issue_found" if columns_match else "issue_found",
                severity="info" if columns_match else "high", location=f"{submission_name or 'submission.csv'}#header",
                evidence=f"Found: {', '.join(headers)}; expected: {', '.join(profile.required_columns)}.",
                requirement_id="R-SYN-COLUMNS", next_step="No action for this exact header check." if columns_match else "Use the exact synthetic profile header names and order.",
                limitation="Exact header matching does not establish valid prediction values.",
            ))

        if profile.expected_row_count is None:
            row_status = "not_checked"
            row_evidence = "The profile does not specify an expected row count."
        else:
            row_status = "no_issue_found" if data_row_count == profile.expected_row_count else "issue_found"
            row_evidence = f"Found {data_row_count} data rows; expected {profile.expected_row_count}."
        findings.append(_check_status(
            check_id="submission-row-count", name="Submission row count", status=row_status,
            severity="info" if row_status != "issue_found" else "high", location=f"{submission_name or 'submission.csv'}#rows",
            evidence=row_evidence, requirement_id="R-SYN-ROW-COUNT",
            next_step="No action for this exact row-count check." if row_status == "no_issue_found" else "Check the expected row count and regenerate the output.",
            limitation="The row-count rule is synthetic and applies only when specified in the selected profile.",
        ))

        if profile.reference_ids is None:
            id_status = "not_checked"
            id_evidence = "The profile does not include a reference ID list."
            id_next = "Supply an eligible reference list to check prediction alignment."
        elif not headers or "id" not in headers or actual_ids is None:
            id_status = "not_checked"
            id_evidence = "The CSV does not provide the required id column."
            id_next = "Resolve the column mismatch before ID alignment can be checked."
        else:
            duplicates = sorted(item for item, count in Counter(actual_ids).items() if count > 1)
            missing = [item for item in profile.reference_ids if item not in actual_ids]
            unexpected = [item for item in actual_ids if item not in profile.reference_ids]
            issues = []
            if duplicates and profile.unique_ids:
                issues.append("duplicate IDs: " + ", ".join(duplicates))
            if missing:
                issues.append("missing IDs: " + ", ".join(missing))
            if unexpected:
                issues.append("unexpected IDs: " + ", ".join(unexpected))
            if not issues and profile.ordered_ids and actual_ids != list(profile.reference_ids):
                issues.append("ID order differs from the supplied reference sequence")
            id_status = "issue_found" if issues else "no_issue_found"
            id_evidence = "; ".join(issues) if issues else f"All {len(actual_ids)} IDs match the supplied reference sequence."
            id_next = "Review the IDs and regenerate the output." if issues else "No action for this exact ID check."
        findings.append(_check_status(
            check_id="submission-ids", name="Prediction ID alignment", status=id_status,
            severity="high" if id_status == "issue_found" else "info", location=f"{submission_name or 'submission.csv'}#id",
            evidence=id_evidence, requirement_id="R-SYN-IDS", next_step=id_next,
            limitation="ID checks are exact only against the supplied synthetic reference list and order rule.",
        ))

    findings.extend(_scan_cells(cells, profile))
    if not any(f["category"] == "heuristic" for f in findings):
        findings.append(_check_status(
            check_id="static-signals", name="Static warning scan", status="no_issue_found",
            location="notebook.ipynb#cells", evidence="No configured static warning pattern was found.",
            requirement_id=None, next_step="Continue with manual review.",
            limitation="Static scans cannot identify every issue or prove absence of leakage/safety concerns.", category="heuristic",
        ))
    return {
        "error": None,
        "profile_id": profile.profile_id,
        "profile_version": profile.version,
        "profile_name": profile.name,
        "profile_source_note": profile.source_note,
        "notebook_executed": False,
        "findings": findings,
    }
