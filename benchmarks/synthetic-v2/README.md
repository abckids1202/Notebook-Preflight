# Synthetic Benchmark v2

All fixtures, rules, identifiers, CSV values, and notebook source are fabricated. The corpus is not customer evidence and is not representative of real competition notebooks. Canonical IDs are SYN-001 through SYN-028. The earlier synthetic-v1 corpus remains unchanged.

## Use and safety

Inspect notebooks as JSON/text only. **Never execute them.** This corpus contains no real student data, credentials, active competition code, competition datasets, or copied notebook content. PROFILE-SYN-001 is fictional and cannot support an event-compliance claim.

## Outcomes

Expected results are written before evaluation in each case's expected.json and indexed in manifest.json. Statuses are issue_found, no_issue_found, not_checked, and needs_coach_review. Exact schema/ID/file checks are deterministic. Install, network, package, and train/test patterns are cautious review signals.

## Split

Development: 20 cases. Reserved holdout: 8 cases. Each case has a distinct fixture template group. This split is not blind because case definitions and the evaluator were authored in the same work session. Treat it as a conformance smoke set, not an independent accuracy estimate. Per-check rates may be not estimable.

An independent reviewer has not been selected or contacted. [`INDEPENDENT_REVIEW_BRIEF.md`](INDEPENDENT_REVIEW_BRIEF.md) documents a future sealed-set procedure. Until that review is completed, do not describe this corpus as an independent benchmark.

## Run the offline baseline

From the project root: `python tools/validation/evaluate_synthetic_v2.py`. This reads files as data and never executes notebook code. The tool writes summary reports under results/.

## Limits

Results measure only these synthetic fixtures. They do not establish customer demand, workflow fit, rule compliance, execution success, safety, score impact, or absence of leakage. Public competition requirements remain unknown unless explicitly linked in the evidence register.
