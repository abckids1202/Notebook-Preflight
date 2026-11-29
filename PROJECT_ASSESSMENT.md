# Notebook Preflight — Project and System Assessment

**Assessment date:** 29 November 2026  
**Scope:** Repository review, current automated checks, saved synthetic benchmark results, and consistency between implemented behavior and project documents. No customer research was performed as part of this assessment.

## Executive assessment

Notebook Preflight is a functioning **local synthetic MVP** that demonstrates a narrow technical workflow: parse a notebook as data, compare supplied output to explicit synthetic profile values, show limited static signals with evidence, record temporary coach decisions, and export a report. The default deterministic path does not execute notebook code or require an external provider.

The project is **not production-ready and not customer-validated**. The selectable profile and fixtures are synthetic; the file picker can still accept arbitrary notebook/CSV files despite the synthetic-only warning; optional AI may send excerpts to a configured external provider; and there is no official competition profile, external security review, real-user pilot, or demand evidence. The defensible status sentence is:

> **Technical feasibility assessed on synthetic fixtures; customer demand not validated.**

Interviews and outreach were skipped by founder preference. Demand, use, buyer identity/authority, and willingness to pay remain unvalidated. Public-source research supports only dated claims about the existence of some competition settings and adjacent tools; it does not establish coach pain or buying behavior.

## Repository state relevant to the assessment

| Area | Current contents and role |
|---|---|
| Frontend | `frontend/src/App.jsx`, `api.js`, and `report.js`: React user flow, calls to the local API, findings/dispositions, HTML/JSON downloads. Vite configuration and tests are in `frontend/`. |
| Backend | `backend/app.py`: FastAPI routes, loopback/request bounds, synthetic profile/fixture loading, review endpoint, optional provider wiring. `backend/checks.py`: notebook parsing and exact/static checks. `backend/ai_provider.py`: opt-in explanation transport and response filtering. |
| Tests | Python tests cover checks, API/loopback boundaries, fixtures, no-execution guard, AI filtering. Frontend tests cover the app/report modules. |
| Synthetic data | `benchmarks/synthetic-v1/` and `benchmarks/synthetic-v2/`. The current v2 corpus has 28 `SYN-###` cases, per-case expected output, and saved deterministic baseline reports. |
| Evaluation tools | `tools/validation/build_synthetic_v2.py` creates the corpus; `evaluate_synthetic_v2.py` evaluates the deterministic checks without running notebooks and writes reports. |
| Planning and evidence | PRD, workflow, architecture, roadmap, privacy/security, quality plan, customer-discovery notes, public evidence register, and coding-agent constraints. |
| Packaging | `frontend/package-lock.json` exists. Python dependencies are specified with version ranges in requirements files, not a pinned lock. `.gitignore` is present. |

`git rev-parse --show-toplevel` did not find a Git worktree at the project path. There is no repository history or commit baseline available for this assessment. No CI workflow was found in the inspected project files.

## Feature status

| Feature/system area | Status | As-built scope and limitation |
|---|---|---|
| Local review interface | **Implemented** | React app loads the local API, selects synthetic examples or local notebook/CSV files, displays findings, allows per-finding coach disposition/note, and provides report downloads. UI test coverage is small; no browser E2E suite was found. |
| API/service | **Implemented for local use** | FastAPI exposes health, synthetic profile/fixtures, and review routes; restricts to loopback and bounds request size. It has no user accounts, persistence, hosted API, or production operations. |
| Notebook structure | **Implemented, deliberately basic** | Notebook JSON and selected document structure are parsed as input data. Cells are not executed. This is not a full Jupyter compatibility or semantic validator. |
| Exact submission checks | **Implemented when evidence exists** | Supported checks include expected output filename, CSV headers, row count, and prediction IDs/order where explicit profile values are supplied. Missing inputs lead to a non-pass/“not checked” result. It does not validate score quality or arbitrary event-specific output semantics. |
| Required files/path | **Partial** | Inventory/path checks can run when an explicit synthetic file inventory and profile requirements are present. The app does not reconstruct a real competition environment or prove paths will resolve there. |
| Static code signals | **Partial/heuristic** | Pattern checks identify selected install/network/import/path/credential and train-test/alignment patterns. They can miss behavior and produce false alarms; they are not a security, leakage, or compliance analyzer. |
| Rule profiles | **Synthetic only** | The default selectable profile is fictional. Fixtures load synthetic profile variations to exercise behavior. There is no official event profile, editor, source-validation process, or source update system. |
| Missing/ambiguous evidence | **Implemented in represented cases** | Checker can return `not_checked` or `needs_coach_review`; saved fixtures cover selected cases. No broad independent evaluation of abstention behavior exists. |
| Coach disposition | **Implemented, transient** | Accepted/dismissed/unresolved and a note are kept in current browser state and included when exporting. No saved sessions, shared review, or persistent history. |
| Reports | **Partial** | HTML and JSON are generated for browser download, with escaped content and limitations. There is no report preview screen inside the current UI, although architecture planning text mentions preview. Downloaded files remain under user/OS control. |
| AI explanation | **Implemented as optional integration; external path not integration-tested** | Off unless configured and separately opted in. It receives eligible heuristic finding excerpts, not full notebook/CSV content, and validated output cannot change deterministic status. Unit tests use controlled/fake results; no real or controlled-network provider call was exercised. Pattern redaction can miss sensitive data, and citation validation does not establish truth. |
| Privacy and security | **Designed for synthetic local use; not independently reviewed** | No database or telemetry path is present in the assessed code. Default processing is local; optional AI is an external-transfer exception. The synthetic-only policy is a warning/instruction, not a hard enforcement control. No independent threat-model, penetration, fuzz, or privacy review is documented as completed. |
| Customer evidence | **Not collected by choice** | No interviews, outreach, pilot, usability evidence, customer notebook, quote, product usage, or willingness-to-pay evidence. Do not show discovery artifacts as evidence of real prospects. |
| Deployment/reliability | **Not implemented** | No hosted service, monitoring, backups, incident response, release pipeline, or production deployment. The MVP is run locally. |

## PRD-to-implementation trace

The PRD mixes product intent and current scope. Its requirements should not all be read as completed features.

| PRD requirement | Assessment |
|---|---|
| FR-01 — Select/parse notebook | **Implemented with limits:** local `.ipynb` input and helpful error for malformed structure; only supported structural checks are claimed. |
| FR-02 — Select profile | **Partial:** one default synthetic profile, with synthetic fixture variants. No authoritative event source, full rules workflow, or official profile review metadata. |
| FR-03 — Validate structure | **Partial:** basic document structure checks; not a complete Jupyter schema or runtime validator. |
| FR-04 — Static signals with evidence/dismissal | **Implemented narrowly:** selected signals show evidence and can be dispositioned. Pattern coverage is incomplete. |
| FR-05 — Validate supplied output | **Implemented for encoded exact values:** absent reference values do not become a pass. Limited to supported CSV/file/ID rules. |
| FR-06 — Review findings | **Implemented for current session:** dispositions and notes are not persisted except in the user-created export. |
| FR-07 — Export report | **Partial:** HTML/JSON download exists. The PRD's full report preview/source/confidence detail is not all implemented; no calibrated confidence measure is supported. |
| FR-08 — Protect files | **Partial:** default path is local with bounded input and optional external AI. The UI does not technically enforce synthetic-only inputs, and external provider transfer has not been integration-tested. |
| FR-09 — Handle unknown rules | **Implemented for represented synthetic requirements:** no official rule-source freshness/staleness verification exists. |

The architecture document now labels report preview and official source-backed profile review as absent capabilities rather than current implementation.

## Verification performed for this assessment

| Command/check | Result |
|---|---|
| `python -m pytest -q` from project root | **18 passed**, one `DeprecationWarning` from the installed Starlette test client using the deprecated `anyio.abc.BlockingPortal` alias; 1.15 seconds. |
| `npm test -- --run` from `frontend/` | **4 passed** across 2 files; 3.21 seconds. |
| `npm run build` from `frontend/` | **Passed**; Vite 6.4.6 transformed 31 modules and produced the bundle. |
| `npm audit` from `frontend/` | **0 vulnerabilities reported** by npm for the current lockfile/dependency tree. This is not a security review. |
| Saved `benchmarks/synthetic-v2/results/deterministic-baseline.json` and `.md` | **28 cases; 0 expected-result mismatches** for status, finding code, and evidence pointer. No evaluator was rerun during this documentation task. |

The v2 split is 20 development cases and 8 reserved holdout cases. Corpus documentation explicitly says the holdout is not blind because fixtures and evaluator were authored in the same work session. Several check types have only one case; many checks have no holdout examples. Therefore the benchmark shows conformance to authored examples only. It does not estimate real-world precision/recall or establish product utility.

The available scripts do not include frontend lint/type checking. The automated frontend suite is not a full browser workflow, accessibility, or cross-browser test. `npm audit` is a dependency scan only. No real provider was called, no notebook was run, and no real student/competition files were used.

## Main risks and gaps

### Product and evidence

- The core problem, review frequency, time cost, target buyer, and alternative workflow remain hypotheses.
- Public-source competition participation is not evidence of coach need or purchasing behavior.
- Existing platform/manual/notebook-tool alternatives may already cover a user's actual task; the project has not compared observed user workflows.
- Synthetic rules do not establish requirements for any live competition.

### Technical quality

- Checks can be wrong outside represented cases; sparse fixture counts make broad accuracy claims unsound.
- Basic parsing and pattern scans are not full notebook/static-analysis engines.
- The user-facing “synthetic only” warning is not an input gate.
- The AI transfer boundary and provider behavior are not verified against a real/test endpoint; redaction cannot guarantee removal of sensitive content.
- No browser E2E, accessibility, cross-platform install, or independent adversarial security assessment is recorded.
- Without Git history and CI, change review and reproducibility are weaker than a portfolio-ready maintained repository should be.

### Privacy, competition, and operational readiness

- The system has no persistent server store, but it cannot control user-managed downloads and is not a certified secure environment.
- Real artifacts could contain code, identifiers, credentials, licensed data, or restricted competition material. Rules and authorization must be checked for the exact event before any future real-file phase.
- Any future external or public use needs a qualified privacy/legal review and adult/guardian involvement for business, provider, contracts, or data-handling decisions as project guidance already notes.
- No deployment, incident handling, support, retention policy, or operational monitoring exists.

## Recommended priority order for project hygiene

These are recommendations from the assessment, not authorization to advance a product phase.

1. Keep the synthetic-only claim prominent in demos and documentation; never present fixture results as customer validation.
2. Establish version control and a reproducible change baseline; retain the existing npm lockfile and decide how Python environments will be pinned.
3. Reconcile architecture/PRD statements that describe planned profile review/report preview behavior with what the UI actually does.
4. If continuing technical evaluation, create independently authored, non-template-leaking held-out fixtures and expand per-check samples before making accuracy statements.
5. Keep any later real-user/data or live-provider work behind a separate explicit authorization and security/privacy/rule review.

## Stopping point

This assessment and the portfolio case-study text are the deliverable. Current evidence supports a small synthetic technical demonstration only. Stop before real-user activity, real data processing, official competition claims, external AI testing with private content, product expansion, commercial claims, publication, or deployment. Demand and willingness to pay remain unvalidated.
