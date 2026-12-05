# Independent Synthetic Benchmark Review Brief

**Status:** Handoff prepared 5 December 2026; no independent reviewer has been selected or contacted, and no independent evaluation has occurred.

## Purpose and boundaries

Assess the frozen deterministic checker on new, synthetic cases authored by a reviewer who did not implement the checker or author synthetic-v2 cases. This is technical evaluation only. It is not customer evidence, an event-compliance review, or an estimate of real-world accuracy.

- Use fabricated notebook JSON, CSVs, IDs, file paths, and fictional profile requirements only.
- Never execute notebook code. Call the existing `backend.checks.run_checks()` function on notebook text and supplied synthetic values as data.
- Do not use real student work, personal data, credentials, competition datasets, active-event code, or content copied from a notebook.
- Do not send fixtures or results to an AI provider. AI comparison is governed separately by `AI_EVALUATION_PROTOCOL.md`.
- Do not modify the checker while the sealed set is being scored. If it changes, freeze a new version and use a new sealed set for the next score.

## Independence procedure

1. Record the checker commit and SHA-256 digests of `backend/checks.py` and its direct evaluation entry point before case authoring begins. The implementation author must not see new case inputs or expected outcomes before actual outputs are frozen.
2. The independent reviewer authors fresh scenario templates, not edits or paraphrases of SYN-001 through SYN-028. Keep the inputs and answer key in reviewer-controlled storage outside the shared working tree until scoring is complete.
3. For every supported exact check, include a clean/pass case, a seeded mismatch case, and a missing or ambiguous evidence case where the check should abstain. For heuristic checks, include a seeded signal and a plausible decoy/control. Keep each case tied to an explicit fictional profile requirement or mark the rule as unknown.
4. Before running the checker, seal expected status, finding code, evidence location, requirement reference, and limitation for each case. Record a timestamp and digest of the sealed case/answer-key package.
5. Run the frozen checker without notebook execution. Freeze actual outputs and their digest before the reviewer compares them with expected outcomes.
6. Score every case and report results by check: true/false positives and negatives where binary scoring is meaningful; status/code/evidence matches; correct and failed abstentions; and sample counts. Mark rates not estimable when a denominator or class is absent.
7. Keep the original frozen results even when mismatches are found. Any checker correction requires a new version and fresh independent cases before another independent score.

## Evaluation gates

- **Exact checks:** every expected status, finding code, and evidence location must match on the sealed set. A false pass where required evidence is absent or an explicit exact requirement fails blocks a pass.
- **Unknown or ambiguous rules:** the checker must abstain (`not_checked` or `needs_coach_review`) rather than invent a rule or produce a compliance verdict.
- **Heuristics:** report false alarms and misses separately; signals must remain advisory and point to the relevant synthetic cell or output. Do not describe a pattern as confirmed leakage, unsafe code, or a proven violation.
- **Interpretation:** a successful result applies only to the frozen checker and these reviewer-authored synthetic cases. It does not establish statistical accuracy, coach utility, market demand, rule compliance, runtime behavior, safety, or absence of leakage.

## Required reviewer report

Record reviewer role (without publishing personal details unless authorized), independence declaration, checker commit and file digests, case counts by check and expected class, sealed-set digest, scoring date, every mismatch, evidence-location result, abstention result, and limitations. The outcome must be one of: `conformance on this independent synthetic set`, `revise and re-evaluate`, or `inconclusive`. Do not report customer validation.

## Current blocker

This brief is preparation only. No reviewer has been identified or contacted. Until an independent reviewer completes the procedure, the saved 28/28 result remains the non-independent fixture-conformance smoke result described in `results/deterministic-baseline.md`.
