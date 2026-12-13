# Product Requirements Document — Notebook Preflight

**Status:** Product hypothesis; local synthetic MVP and provider-neutral invite-protected hosted synthetic-demo groundwork implemented. The hosted demo is not staged or deployed. Requirements below separate implemented behavior from incomplete target requirements. See [`PROJECT_ASSESSMENT.md`](PROJECT_ASSESSMENT.md) and [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).
**Date:** 13 December 2026

**Owner:** Solo student founder

**Decision rule:** This PRD records product intent and limitations. It does not establish customer demand or authorize real-user data handling.

## 1. Summary

Notebook Preflight is a coach-facing review workflow for identifying specific potential failures in an eligible competition notebook and its supplied output. The initial target is an Indonesian AI/ML coach or bootcamp instructor who repeatedly reviews high-school students’ Python notebooks.

The first software version should process files locally and perform static checks plus exact output-format validation. It should not run arbitrary notebook code. Clean-start execution is verified by the coach or student in the competition’s own environment and recorded separately.

### Current demo boundary

The shipped demo defaults to a built-in synthetic-fixture mode. A separate local-file mode requires the user to confirm that every selected file is synthetic and contains no personal or restricted data. That confirmation is a user instruction, not a technical inspection or guarantee. The profile is fictional; fixture cases can load synthetic profile variations. Notebook cells are never executed. AI remains disabled unless server-side configuration exists and the user opts in separately for that review. AI does not change deterministic check statuses; the phrase filter is best-effort and cannot guarantee every provider explanation avoids a definitive-sounding claim. No real provider has been verified unless the synthetic provider integration check reports `PASS`.

## 2. Problem hypothesis

Near a deadline or assessment, a coach may manually check multiple notebooks for file paths, output files, schema mismatches, visible package or internet requirements, and obvious prediction-alignment issues. The coach may repeat this work across students and competition formats.

**Unvalidated assumptions:** the problem happens often; manual review is costly or error-prone; platform-native checks are insufficient; a coach or program has buying authority; review materials can be shared under event rules; and a local tool fits the coach’s workflow.

## 3. Evidence and alternatives

- Official Ministry sources document EKKA in the 2026 LKS/OSN Dikmen context and report 2,317 EKKA registrants from 37 provinces in 2026. DIGION’s official 2026 DAC page describes a high-school data-analytics track and a team registration fee. These are verified public context, not evidence of coach pain, product demand, buyer identity, or willingness to pay.
- The reviewed 2026 EKKA guide does not establish a notebook-submission workflow. Treat applicable file, runtime, internet, and data requirements as unknown unless an official source states them explicitly.
- Kaggle documents clean “Save & Run All” execution and competition-specific submission constraints. nbQA, nbmake, and nbval cover adjacent notebook linting or execution/testing workflows. These alternatives may cover parts of the job.
- Manual review, official templates, sample submissions, and organizer/platform checks remain alternatives to research; their prevalence among target coaches is unknown.

Research links (accessed 29 November 2026; claim labels and limitations are in research/public-evidence-register.md):

- OSN AI exhibition announcement: https://www.kemendikdasmen.go.id/siaran-pers/15604-kemendikdasmen-hadirkan-ekshibisi-kompetisi-kecerdasan-artificial-pada-lks-dan-osn-dikmen-2026
- OSN 2026 public results: https://www.kemendikdasmen.go.id/siaran-pers/16165-osn-dikmen-2026-resmi-dibuka-dorong-pengembangan-talenta-sains-berkelanjutan
- Official EKKA guide: https://pusatprestasinasional.kemendikdasmen.go.id/uploads/lampiran/Panduan%20Eksebisi%20AI%20OSN%202026..pdf
- DIGION DAC: https://digion.id/competition/data-analytics
- Kaggle notebook documentation: https://www.kaggle.com/docs/notebooks
- Kaggle competition documentation: https://www.kaggle.com/docs/competitions
- nbQA: https://nbqa.readthedocs.io/en/latest/
- nbmake: https://github.com/treebeardtech/nbmake
- nbval: https://nbval.readthedocs.io/en/latest/

**Customer interviews and outreach are skipped by founder preference. Demand, usage, and willingness to pay remain unvalidated.** No market-size estimate or uniqueness claim is made.

### Hosted synthetic-demo boundary

The hosted mode is a separate, un-deployed release candidate. A signed invite is required to load the hosted profile, fixture catalog, individual fixture inputs, and review endpoint. Health and readiness probes remain public. Hosted reviews accept only exact bundled synthetic fixture content; AI and arbitrary local-file review are disabled. The static application shell is publicly reachable if a provider exposes it, but protected profile/fixture data and review functionality are unavailable without a valid invite. This does not authorize real student or competition files.

## 4. Users and buying roles

### Primary user

Competition coach, mentor, or instructor who reviews multiple Python notebooks.

### Likely buyer

Bootcamp owner, competition training program lead, or school/program administrator. Budget and purchase authority are unknown.

### Secondary user

Student who reads findings and revises the notebook with coach oversight.

### Initial segment hypothesis

An Indonesian AI/ML instructor or coach is a proposed user segment, not a validated customer. Choose a real event profile only if public authoritative rules explicitly document a relevant notebook/submission workflow. No interviews or real-user pilot are part of the current validation path.

## 5. Jobs to be done

- As a coach, I want evidence that a notebook or supplied output conflicts with a stated requirement so I can ask the student to fix it before submission.
- As a coach, I want each finding to cite its requirement and exact evidence so I can verify it rather than trust a black-box verdict.
- As a student, I want a clear explanation of a finding so I know what to inspect or fix.
- As a program owner, I want a repeatable review process across a cohort without collecting unnecessary student data.

## 6. Goals and non-goals

### Goals

1. Demonstrate one hypothesized coach workflow; coach workflow fit remains unvalidated.
2. Show available evidence, synthetic requirement context, status, and limitation for each finding; calibrated confidence is not currently implemented.
3. Keep files on the user’s device in the first software version.
4. Support one competition/task profile before expanding.
5. Keep usefulness, false alarms on real work, repeat use, and willingness to pay as unvalidated measures; no customer validation is in this phase.

### Non-goals

- Improve scores or choose models.
- Guarantee execution, compliance, or absence of leakage.
- Execute arbitrary user code on a hosted server.
- Interpret every rule automatically.
- Support every platform, language, or file format.
- Store student accounts or educational records.
- Replace platform-native clean runs or organizer validation.

## 7. MVP scope

### Implemented for the synthetic demo

- Built-in `SYN-###` fixtures are the default review path and are visibly separate from local-file review.
- A separate local-file mode reads one `.ipynb` and an optional `.csv`, each up to 2 MB, after a synthetic-only confirmation. The confirmation cannot verify file contents.
- One fictional default profile plus synthetic per-fixture profile variations.
- Basic notebook JSON/structure validation without executing notebook cells.
- Exact checks for supported output filename, CSV headers, row counts, and supplied prediction IDs/order; CSV processing accepts at most 10,000 data records, excluding the header and including blank records, and rejects larger input with HTTP 413 and no findings. Missing values or rules not encoded in the profile are not assumed to pass.
- Selected static install/network/import/path/credential-like and train/test/alignment signals, all presented as warnings or coach-review signals.
- Accepted, dismissed, and unresolved coach states with optional notes in the current browser session.
- Downloadable HTML/JSON report with evidence and limitations. Reports can include filenames, finding evidence and IDs, coach notes, and optional AI explanations; escaping does not remove sensitive text, and the browser/OS controls download location and retention.
- Loopback API and transient app/request memory; no accounts, database, telemetry, cloud storage, or notebook execution.
- Optional external AI explanation only when server-side configuration is complete and the user explicitly opts in for the individual review. AI output cannot change check status and is intended only to explain eligible heuristic signals; citation checks and the phrase filter are limited safeguards. Phrase filtering is best-effort, so explanations remain untrusted and may still sound definitive.

### Implemented hosted-demo groundwork; not deployed

- Hosted mode fails closed without an HTTPS origin, allowed-host list, and server signing key. It requires a short-lived signed invite for protected profile/fixture/review APIs; public health/readiness probes remain available.
- Only exact bundled `SYN` fixture inputs can be reviewed; AI is disabled and arbitrary local-file review is unavailable.
- A non-root multi-stage Docker image, readiness-backed container health check, CI dependency/secret/image scans, and an invite-generation script are present.
- No cloud account, provider TLS/proxy controls, edge rate limits, monitoring, measured capacity, staging, rollback test, or public release is in place.

### Not implemented in the current MVP

- Official competition rules profiles, source freshness/review workflow, or automatic rule ingestion.
- Calibrated confidence values, report preview screen, persistent review history, or in-app report deletion.
- Full notebook semantics, missing-value validation, clean-start execution, runtime measurement, or proof of safety/compliance/no leakage.
- Customer interviews, outreach, pilot, usability evidence, or demand/willingness-to-pay validation.

### Out of scope

- Notebook execution in the product.
- Uploaded/live competition files where rules restrict sharing.
- Training data or automated model scoring.
- Automated leakage verdict or rule violation decision.
- Multiple competition profiles before one profile is validated.
- Cloud accounts, collaboration, billing, or organization management in the first MVP.

## 8. Functional requirements and acceptance criteria

| ID | Requirement | Acceptance criterion | Current status |
|---|---|---|---|
| FR-01 | Select notebook | A valid `.ipynb` loads; malformed/unsupported input produces an error and no partial pass. | **Implemented, limited:** local mode only, after synthetic-only confirmation; basic structure checks. |
| FR-02 | Select profile | The profile shows name, source, date, constraints, and expected output. | **Partial:** fictional synthetic profile/fixture variations only; no authoritative source or rule-review process. |
| FR-03 | Validate structure | Invalid notebook structure is reported with a reason/location when available. | **Partial:** basic document/structure checks; not full Jupyter validation or runtime validation. |
| FR-04 | Run static signals | Signals are labeled heuristic, show relevant evidence, and can be dispositioned. | **Implemented, limited:** selected static patterns; not a complete analyzer. |
| FR-05 | Validate supplied output | Exact checks run only when expected values are provided; missing evidence yields “not checked.” | **Implemented for supported checks:** filename, headers, row count, supplied IDs/order; not missing-value or arbitrary rule validation. |
| FR-06 | Review findings | Coach can accept, dismiss, or mark a finding unresolved and optionally add a note. | **Implemented:** transient in-session state and user-requested export only. |
| FR-07 | Export report | Report includes findings, decisions, evidence/limitations and makes no definitive compliance/leakage claim. | **Partial:** HTML/JSON download exists; no preview or calibrated confidence. Reports may contain source/user-derived text and are managed as browser/OS downloads. |
| FR-08 | Protect files | Default deterministic mode makes no external content request or persistent copy; optional AI sends only a consented excerpt payload. | **Partial:** local/default and no app database; local-file mode relies on user confirmation; AI transfers up to five pattern-redacted heuristic excerpts after explicit opt-in. Redaction and response phrase filtering are best-effort, not guarantees. |
| FR-09 | Handle unknown rules | Ambiguous or stale profile details are marked for review, never treated as authoritative. | **Partial:** represented synthetic unknowns can abstain; no official profile freshness checks. |

## 9. Target report requirements (partially implemented)

Each finding includes:

- Finding ID and title
- Status: issue found, no issue found by this check, not checked, or needs coach review
- Severity with the basis where available; calibrated confidence is not implemented
- Notebook cell or output evidence
- Exact requirement and source URL/profile version
- Suggested next action
- Coach decision and note
- Limitation statement

The report summary must avoid a single “safe” or “ready” score. If the coach wants a conclusion, use “Coach review complete” plus unresolved/not-checked items.

## 10. Non-functional requirements

- Clear onboarding for a coach who is not a software developer.
- Local processing and visible privacy explanation.
- Predictable behavior for malformed and large inputs.
- Default deterministic mode makes no outbound content transfer. Optional AI is an explicit external transfer after configuration and user opt-in.
- Accessible contrast, keyboard navigation, readable error messages, and Indonesian/English interface text if discovery confirms bilingual need.
- Supported profile and check versions are documented.

## 11. Product metrics

The measures below are future user-validation ideas, not current evidence or current-phase goals. Interviews and outreach are skipped by founder preference; user demand remains unvalidated. The current phase records technical outcomes on synthetic fixtures only.

Measure in a separately authorized future user study without collecting notebook contents:

- Interviews that produce a recent incident
- Eligible notebooks reviewed
- Findings accepted, dismissed, or unresolved
- Coach time to complete review
- Repeat use in the next cohort/event
- Paid follow-up conversion
- Number of false positives per check on a curated synthetic set

Do not use competition score improvement as a product metric.

## 12. Open decisions

- Which first competition/task profile has a coach who can pilot?
- Is a local installation acceptable to the target coach?
- Which checks are genuinely recurring and actionable?
- Who pays, and what budget or procurement route applies?
- What legal/privacy obligations apply to the eventual user and deployment model?
- Should clean-run support remain a guided external check or be a later isolated execution feature?
