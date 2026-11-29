# Synthetic-v2 Deterministic Baseline

Cases: 28 (20 development, 8 held out).
All results are synthetic technical evidence. No notebook code was executed. No customer validation evidence was collected.
The reserved holdout is not blind because case definitions and evaluator logic were authored in the same work session; interpret it as a conformance smoke set, not an independent accuracy estimate.

| Check | Type | Cases | Holdout | Binary n | Status matches | Code matches | Evidence matches | TP | FP | FN | TN | Correct abstentions | Failed abstentions | False pass on abstention | Unexpected abstentions |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ambiguous_rules | deterministic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| clean_control | deterministic | 2 | 1 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| command_decoy | heuristic | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| disallowed_package | heuristic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| execution_record | deterministic | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| install_rule | heuristic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing_schema | deterministic | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| network_rule | heuristic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| notebook_structure | deterministic | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| output_columns | deterministic | 2 | 0 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| output_filename | deterministic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| output_missing | deterministic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| output_row_count | deterministic | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| path_resolution | deterministic | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| prediction_alignment | heuristic | 2 | 1 | 2 | 2 | 2 | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| prediction_ids | deterministic | 5 | 1 | 4 | 5 | 5 | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| required_file | deterministic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| test_label_pattern | heuristic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| train_test_pattern | heuristic | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unspecified_runtime_rule | deterministic | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

## Case results

All expected statuses, finding codes, and evidence pointers matched for the cases evaluated.

## Limits

- Counts describe only these synthetic fixtures.
- Per-check precision/recall claims are not made when holdout denominators are too small or a class is absent.
- Notebook code was parsed as text and never executed.
- No customer demand, coach usage, or willingness-to-pay evidence was collected.
