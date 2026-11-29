# Notebook Preflight Synthetic Benchmark — synthetic-v1

## Purpose

This corpus is a small labelled evaluation and development benchmark for future Notebook Preflight checks. Every notebook, rule, identifier, and data value in it is fabricated. It contains no real student work, personal information, real competition material, or real competition rules. It is not intended to represent all competition notebooks.

Do not treat the corpus as training data: the project has no defined training pipeline. Do not claim customer validation or real-world reliability from results on these fixtures.

## Case groups

| Group | Cases |
|---|---:|
| Clean notebooks | 5 |
| Input-file or notebook-structure cases | 5 |
| Required-column or input-schema cases | 5 |
| Submission-output cases | 5 |
| Package or runtime-rule cases | 5 |
| Prediction-alignment or train/test-pattern cases | 5 |
| **Total** | **30** |

The complete case index, expected-result count, and paths are in [`manifest.json`](manifest.json).

## Inspect a case

Open a case folder under `cases/NPF-SYN-###/`. The notebook is valid nbformat v4 JSON and is provided for inspection only; **do not execute it**. Read `competition_rules.md`, any schema or tiny CSV fixtures, and `expected_findings.json` together. Files appear only when relevant; there are no intentionally empty fixture directories.

## Expected-result labels

- **clean**: no finding is expected for the checks represented by the case. `expected_findings` is empty and `should_flag` is false.
- **definite**: the visible fixture contradicts an explicit fictional requirement. This is a case-level expected result, not proof about real notebooks.
- **heuristic**: a visible pattern merits human review but does not establish a violation, execution, or leakage. Prediction and train/test patterns must not be described as proven leakage when evidence is incomplete.

Each expected result includes a rule ID, summary, evidence pointer, and reason when a finding is expected. A clean case explicitly says no finding is expected.

## Limits

Scores on this corpus measure only behavior on these 30 synthetic fixtures. Passing it does not establish performance on real competition notebooks, safety, rule compliance, execution success, improved scores, or absence of data leakage. The corpus has no measured accuracy, precision, or recall claims. Cases are deliberately tiny and easy to inspect; they omit many formats and real-world ambiguities.

## Add a case

1. Allocate the next unique ID (`NPF-SYN-031`, then increment) and create its case directory.
2. Write a small, valid nbformat v4 notebook and fictional, case-specific rules. Never copy real student work or competition content.
3. Add only relevant schema and tiny synthetic input/output files. Do not add an empty `input_files/` directory.
4. Write `expected_findings.json` using the existing fields and labels. Cite visible notebook/file evidence and a rule ID; use `heuristic` for uncertain patterns and never assert proven leakage from a static hint.
5. Add the case to `manifest.json` with its category, description, finding count, result label, and every existing case-relative file path.
6. Check unique IDs, JSON and notebook structure, manifest path existence, evidence excerpts, and agreement among notebook, rules, schema, and expected result. Do not execute notebooks.
