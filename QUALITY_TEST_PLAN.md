# Quality and Test Plan

**Purpose:** Make supported checks repeatable, useful, and honest. Do not use tests to imply a notebook is safe, compliant, leak-free, or guaranteed to run. The current evaluation is synthetic-only; customer demand is unvalidated.

## 1. Quality principles

- Exact checks must be deterministic for the same files and profile.
- Heuristic findings must be visibly labeled as suggestions to review.
- Missing evidence means “not checked,” not “pass.”
- Findings remain reviewable and challengeable by a human; this phase has no coach participants.
- Keep a known-limits list and distinguish technical evidence from user evidence.

## 2. Test layers

### Unit checks

For each check, test positive, negative, missing-input, malformed-input, and edge cases. Examples: wrong/missing/extra CSV columns; duplicate, missing, reordered, or extra IDs; malformed notebook JSON; unusual cell metadata; empty notebook; very large text/output; secret-like strings that must be redacted.

### Integration checks

- Run the synthetic cases through the FastAPI route and compare the corresponding check status with the authored expectation.
- Complete the browser flow: load a fixture, run checks, change a disposition and note, and export HTML and JSON.
- Confirm each report includes evidence, synthetic profile/version, decisions, a no-execution statement, and limitations.

### Security checks

- Confirm deterministic mode makes no external content request; separately verify the explicit AI opt-in sends only eligible redacted excerpts.
- Confirm source and outputs are not recorded in application logs.
- Confirm embedded HTML/JavaScript is displayed as inert text.
- Confirm unsupported files and oversized inputs are rejected safely.
- Confirm local API rejects arbitrary origins and non-loopback clients and rejects oversized requests.
- Confirm suspected secret values are not copied into the report.

### Usability checks

Coach usability is not established by automated UI tests. Interviews and outreach remain skipped by founder preference; do not treat synthetic flow completion as evidence of user demand. Any future real-user study requires separate authorization and applicable privacy/competition review.

## 3. Synthetic gold set

Use the synthetic-v2 corpus. Its cases are fabricated and expected outcomes are authored before evaluation. Keep the frozen holdout separate from rule design and do not use this benchmark as customer evidence. No notebook is executed. Public competition text and synthetic rules remain distinct.

Track per check:

- true positives and false positives
- true negatives and false negatives
- not-checked and human-review outcomes
- correctly reported “not checked” and “needs coach review” outcomes
- examples not covered by the check

Do not collapse all checks into one accuracy number. Exact schema checks and heuristic source scans have different expectations.

## 4. Proposed release gates

These are suggested operational rules, not established market facts:

- No critical parser or export failure on the supported synthetic set.
- Exact-format checks must match expected results on represented held-out fixtures before they are considered technically feasible for those cases.
- Heuristic warnings must show the triggering evidence and state that they need review.
- No false “clean execution,” “compliant,” or “no leakage” result is permitted.
- Coach usability and repeat use cannot be assessed in the current no-contact phase.
- Security review confirms local-only processing and no execution path before real user files are accepted.

## 5. Defect severity

- **Critical:** data exposure, code execution, false all-clear for a required exact check, or report reveals a full secret.
- **High:** wrong exact schema/ID result or report attributes a requirement to the wrong source.
- **Medium:** confusing or unsupported finding that wastes coach time.
- **Low:** presentation issue with no change to check results.

Critical and high defects block a release to real pilot users.

## 6. What not to test as a promise

- Competition score improvement.
- Guaranteed compliance with all competition rules.
- Proof of no leakage.
- Reliable runtime estimate for arbitrary hardware.
- Safe execution of arbitrary student code.
