# Quality and Test Plan

**Purpose:** Make supported checks repeatable, useful, and honest. Do not use tests to imply a notebook is safe, compliant, leak-free, or guaranteed to run. The current evaluation is synthetic-only; customer demand is unvalidated.

## 1. Quality principles

- Exact checks must be deterministic for the same files and profile.
- Heuristic findings must be visibly labeled as suggestions to review.
- Missing evidence means “not checked,” not “pass.”
- Findings remain reviewable and challengeable by a human; this phase has no coach participants.
- Keep a known-limits list and distinguish technical evidence from user evidence.

## 2. Current check catalog

This catalog describes the implemented synthetic-MVP checks, not official competition rules. Severity is a coarse display label; confidence is not calibrated. The fixture IDs below are synthetic examples, not representative accuracy samples.

| Check family | Inputs and behavior | Evidence and status | Known limits / fixture coverage |
|---|---|---|---|
| Notebook filename and structure | Checks the `.ipynb` extension, JSON document shape, notebook format version, cell fields, cell count, and text-size bounds. | Reports the filename error or a structural `issue_found`; otherwise `no_issue_found` for basic structure only. | Not a full Jupyter schema or runtime validator; deeper metadata/output issues may remain. `SYN-001`–`SYN-004`. |
| Profile context and file inventory | Compares a supplied inventory with the selected synthetic profile; missing or unknown working-directory, network, and installation rules abstain. | Evidence names the missing or listed paths and profile requirement. Unknown rules are `not_checked`; conflicts are `needs_coach_review`. | A listed path does not prove the file exists or can be read at runtime. Profiles are fictional. `SYN-005`, `SYN-006`, `SYN-008`, `SYN-025`, `SYN-026`, `SYN-028`. |
| Submission filename and columns | Compares the selected output filename and CSV header with exact profile values. | Shows the selected/expected filename and found/expected header; exact mismatches are `issue_found`. | Case and order are exact. A matching header says nothing about prediction meaning or platform acceptance. `SYN-007`–`SYN-010`. |
| CSV record count and prediction IDs | Counts CSV data records after the header, including blank records; compares row count and supplied ID values, uniqueness, unexpected/missing values, and required order. Processing is capped at 10,000 data records. | Shows the observed count or specific ID differences. Missing reference data is `not_checked`; exact mismatches are `issue_found`. Inputs beyond the cap are rejected with HTTP 413 and no findings. | Only the supplied synthetic expectations are authoritative for these checks; no prediction-value or competition scoring semantics are checked. `SYN-011`–`SYN-016`; record-boundary and blank-record cases are generated in `tests/test_checks.py` and `tests/test_api.py`. |
| Execution evidence | Reads only the profile’s execution-record field; the app does not run cells. | Always reports execution as `not_checked` and says no execution was performed by this app. | Cannot establish clean-start success or runtime behavior. `SYN-027`. |
| Runtime and credential patterns | Scans visible source for install commands, imports outside the synthetic list, network calls, local paths, and selected credential-like strings. | Shows a bounded source excerpt and cell location as `needs_coach_review`; secret-like matches are pattern-redacted. | Static patterns can miss aliases, dynamic behavior, and unfamiliar secret formats, and can flag harmless code. No secret case is in synthetic-v2; a synthetic unit case covers redaction. `SYN-017`–`SYN-020`. |
| Possible leakage patterns | Looks for a narrow set of train/test transform and test-label access patterns. | Shows the matching cell excerpt as `needs_coach_review`, never a leak verdict. | Cannot follow general data flow; both false alarms and misses are expected. `SYN-021`, `SYN-022`. |
| Possible prediction-alignment pattern | Looks for a narrow combination of sorted IDs, predictions, and `zip`. | Shows the matching cell as `needs_coach_review`; CSV ID checks remain a separate deterministic check. | Cannot track arbitrary row permutations or prove misalignment. `SYN-023`, `SYN-024`. |
| Fallback static scan | Runs only when no configured heuristic finding was produced. | `no_issue_found` means no configured static pattern matched. | It does not mean the notebook is safe, compliant, or leak-free. Clean-control coverage is in `SYN-001` and `SYN-002`. |

CSV parse failures return HTTP 400; over-limit CSVs return HTTP 413. Neither failure may retain earlier notebook/profile findings as a partial review.

## 3. Test layers

### Unit checks

For each check, test positive, negative, missing-input, malformed-input, and edge cases. Examples: wrong/missing/extra CSV columns; duplicate, missing, reordered, or extra IDs; malformed notebook JSON; unusual cell metadata; empty notebook; very large text/output; secret-like strings that must be redacted. CSV coverage includes exactly 10,000 data records, rejection at 10,001, blank-record counting, CSV parser errors, and no partial findings on rejection.

### Integration checks

- Run the synthetic cases through the FastAPI route and compare the corresponding check status with the authored expectation.
- Complete the browser flow: load a fixture, run checks, change a disposition and note, and export HTML and JSON.
- Run `npm run test:e2e` from `frontend/` after `npx playwright install chromium`. Playwright starts a local API/UI pair and a separate invite-protected hosted-mode API/UI pair on loopback. The hosted-mode UI uses a temporary self-signed HTTPS certificate; Playwright ignores certificate errors for that origin, which does not verify a provider certificate or TLS setup.
- The browser suite covers no-invite and invalid-invite states, then the valid hosted invite flow through synthetic fixture review, coach disposition/note, and both report downloads. It also exercises the local demo. Nine axe WCAG 2/2.1/2.2 A/AA scans cover local desktop/mobile and hosted setup/findings/export screens. The suite fails on browser errors or non-loopback requests; mobile local screens are checked for horizontal overflow. These automated checks do not replace manual screen-reader, broader keyboard, browser-coverage, or usability review.
- Confirm each report includes evidence, synthetic profile/version, decisions, a no-execution statement, and limitations.
- In hosted synthetic-demo mode, confirm the local-file option is hidden and the UI names the hosted, invite-only synthetic boundary.

### Security checks

- Confirm deterministic mode makes no external content request; separately verify the explicit AI opt-in sends only eligible redacted excerpts.
- Confirm source and outputs are not recorded in application logs.
- Confirm embedded HTML/JavaScript is displayed as inert text.
- Confirm unsupported files, oversized inputs, and CSV parser errors are rejected safely.
- Confirm a 10,001-record CSV produces HTTP 413, an empty findings response, and a visible frontend error; blank records count toward the 10,000-data-record cap.
- Confirm local API rejects arbitrary origins and non-loopback clients and rejects oversized requests.
- Confirm hosted mode refuses startup without required host, HTTPS origin, and signing-key configuration.
- Confirm profile, fixture-catalog, individual-fixture, and review routes require a valid invite in hosted mode; missing, malformed, expired, or tampered tokens receive HTTP 401. Valid invites can review only an exact bundled fixture. Health and readiness remain public for service probes.
- Confirm hosted mode rejects arbitrary or modified notebook/output contents, rejects an unapproved origin/host, disables AI even if AI environment variables are set, and adds security/no-store headers.
- Confirm `/api/health` reports liveness and `/api/ready` returns 503 when required synthetic fixture inputs are unavailable.
- Confirm review concurrency is bounded per worker and deployment gates require provider-level rate limiting; an in-process cap is not evidence of global capacity.
- Require the CI Python/npm dependency audits, full-history secret scan, and high/critical container image scan to pass. Before hosted exposure, verify TLS and proxy behavior at the selected provider and complete an independent security review.
- Confirm selected credential-pattern fixtures are redacted in finding evidence; verify and document report fields that are not covered by that pattern redaction.

### Usability checks

Coach usability is not established by automated UI tests. Interviews and outreach remain skipped by founder preference; do not treat synthetic flow completion as evidence of user demand. Any future real-user study requires separate authorization and applicable privacy/competition review.

## 4. Synthetic gold set

Use the synthetic-v2 corpus. Its cases are fabricated and expected outcomes are authored before evaluation. Keep the frozen holdout separate from rule design and do not use this benchmark as customer evidence. No notebook is executed. Public competition text and synthetic rules remain distinct.

Track per check:

- true positives and false positives
- true negatives and false negatives
- not-checked and human-review outcomes
- correctly reported “not checked” and “needs coach review” outcomes
- examples not covered by the check

Do not collapse all checks into one accuracy number. Exact schema checks and heuristic source scans have different expectations.

## 5. Proposed release gates

These are suggested operational rules, not established market facts:

- No critical parser or export failure on the supported synthetic set.
- Exact-format checks must match expected results on represented held-out fixtures before they are considered technically feasible for those cases.
- Heuristic warnings must show the triggering evidence and state that they need review.
- No false “clean execution,” “compliant,” or “no leakage” result is permitted.
- Coach usability and repeat use cannot be assessed in the current no-contact phase.
- Security review validates the actual approved processing boundary before any real files are accepted. The current hosted mode remains synthetic-only; no official profile or provider-level controls are configured.
- Load testing reports a documented workload cap, latency, error rate, and memory headroom at the supported limit and at twice the declared peak.

## 6. Defect severity

- **Critical:** data exposure, code execution, false all-clear for a required exact check, or report reveals a full secret.
- **High:** wrong exact schema/ID result or report attributes a requirement to the wrong source.
- **Medium:** confusing or unsupported finding that wastes coach time.
- **Low:** presentation issue with no change to check results.

Critical and high defects block a release to real pilot users.

## 7. What not to test as a promise

- Competition score improvement.
- Guaranteed compliance with all competition rules.
- Proof of no leakage.
- Reliable runtime estimate for arbitrary hardware.
- Safe execution of arbitrary student code.
