# Product Requirements Document — Notebook Preflight

**Status:** Product hypothesis; synthetic MVP implemented  
**Date:** 29 November 2026  
**Owner:** Solo student founder  
**Decision rule:** This PRD records product intent and limitations. It does not establish customer demand or authorize real-user data handling.

## 1. Summary

Notebook Preflight is a coach-facing review workflow for identifying specific potential failures in an eligible competition notebook and its supplied output. The initial target is an Indonesian AI/ML coach or bootcamp instructor who repeatedly reviews high-school students’ Python notebooks.

The first software version should process files locally and perform static checks plus exact output-format validation. It should not run arbitrary notebook code. Clean-start execution is verified by the coach or student in the competition’s own environment and recorded separately.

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

1. Make one validated coach workflow more consistent.
2. Show evidence, source, confidence, and limitation for every finding.
3. Keep files on the user’s device in the first software version.
4. Support one competition/task profile before expanding.
5. Measure usefulness, false alarms, repeat use, and willingness to pay.

### Non-goals

- Improve scores or choose models.
- Guarantee execution, compliance, or absence of leakage.
- Execute arbitrary user code on a hosted server.
- Interpret every rule automatically.
- Support every platform, language, or file format.
- Store student accounts or educational records.
- Replace platform-native clean runs or organizer validation.

## 7. MVP scope

### In scope

- One notebook file in .ipynb format.
- One manually reviewed competition or practice profile.
- Profile fields: official source, requirements, output filename, columns, row/ID constraints, internet/package/runtime notes, and last-reviewed date.
- Notebook structural validation.
- Static signals: selected visible network access, shell installs, hard-coded paths, and potential secret patterns. All are warnings requiring review.
- Submission checks against coach-supplied expectations: exact headers, row count, missing values, duplicate IDs, and ID alignment where a reference ID list is supplied.
- Coach review states: accepted, dismissed, unresolved.
- Local report export with findings, sources, decisions, checked/not-checked status, and limitations.
- Loopback-only file handling; no database, login, or analytics of file contents. Optional evidence-grounded AI explanations are disabled unless configured and separately opted in; this sends short redacted heuristic excerpts to an external provider.

### Out of scope

- Notebook execution in the product.
- Uploaded/live competition files where rules restrict sharing.
- Training data or automated model scoring.
- Automated leakage verdict or rule violation decision.
- Multiple competition profiles before one profile is validated.
- Cloud accounts, collaboration, billing, or organization management in the first MVP.

## 8. Functional requirements and acceptance criteria

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-01 | Select notebook | A valid .ipynb loads; malformed or unsupported files produce a helpful error and no partial “pass.” |
| FR-02 | Select profile | The profile shows name, rules source, last-reviewed date, constraints, and expected output. |
| FR-03 | Validate structure | Invalid notebook structure is reported with a reason and location when available. |
| FR-04 | Run static signals | Each signal is labeled heuristic, cites relevant cell text, and can be dismissed. |
| FR-05 | Validate supplied output | Exact schema/ID checks run only when required expected values are provided. Missing reference data yields “not checked.” |
| FR-06 | Review findings | Coach can accept, dismiss, or mark a finding unresolved and optionally add a note. |
| FR-07 | Export report | Report contains evidence, source, status, limits, and review decision; it never claims leak-free or guaranteed compliance. |
| FR-08 | Protect files | Deterministic mode makes no external content request or persistent copy; optional AI sends only the consented redacted excerpt payload. User-requested exports are downloaded by the browser. |
| FR-09 | Handle unknown rules | Ambiguous or stale profile details are marked “needs review,” never silently interpreted as authoritative. |

## 9. Report requirements

Each finding includes:

- Finding ID and title
- Status: issue found, no issue found by this check, not checked, or needs coach review
- Severity and confidence, with the basis for each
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
- No outbound file transfer or hidden external dependency.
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
