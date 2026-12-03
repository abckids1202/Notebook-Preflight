# Notebook Preflight — Project and System Assessment

**Assessment date:** 2 December 2026
**Scope:** Repository review, current automated checks, saved synthetic benchmark results, local browser workflow including saved report downloads, and consistency between implemented behavior and project documents. No customer research was performed as part of this assessment.

## Executive assessment

Notebook Preflight is a functioning **local synthetic MVP** that demonstrates a narrow technical workflow: parse a notebook as data, compare supplied output to explicit synthetic profile values, show limited static signals with evidence, record temporary coach decisions, and export a report. The default deterministic path does not execute notebook code or require an external provider.

The project is **not production-ready and not customer-validated**. The selectable profile and fixtures are synthetic; a separate local-file mode requires a synthetic-only acknowledgement but cannot verify selected contents; optional AI may send redacted excerpts to a configured external provider after explicit opt-in; and there is no official competition profile, external security review, real-user pilot, or demand evidence. The defensible status sentence is:

> **Technical feasibility assessed on synthetic fixtures; customer demand not validated.**

Interviews and outreach were skipped by founder preference. Demand, use, buyer identity/authority, and willingness to pay remain unvalidated. Public-source research supports only dated claims about the existence of some competition settings and adjacent tools; it does not establish coach pain or buying behavior.

## Repository state relevant to the assessment

| Area | Current contents and role |
|---|---|
| Frontend | `frontend/src/App.jsx`, `api.js`, and `report.js`: React UI defaults to a built-in fixture demo with no file picker; a separate local-file mode requires a synthetic-only acknowledgement before enabling file selection. Findings/dispositions and HTML/JSON downloads are supported. Vite configuration and tests are in `frontend/`. |
| Backend | `backend/app.py`: FastAPI routes, loopback/request bounds, synthetic profile/fixture loading, review endpoint, optional provider wiring. `backend/checks.py`: notebook parsing and exact/static checks. `backend/ai_provider.py`: opt-in explanation transport and response filtering. |
| Tests | Python tests cover checks, API/loopback boundaries, fixtures, no-execution guard, AI filtering. Frontend tests cover the app/report modules. |
| Synthetic data | `benchmarks/synthetic-v1/` and `benchmarks/synthetic-v2/`. The current v2 corpus has 28 `SYN-###` cases, per-case expected output, and saved deterministic baseline reports. |
| Evaluation tools | `tools/validation/build_synthetic_v2.py` creates the corpus; `evaluate_synthetic_v2.py` evaluates the deterministic checks without running notebooks and writes reports. |
| Planning and evidence | PRD, workflow, architecture, roadmap, privacy/security, quality plan, customer-discovery notes, public evidence register, and coding-agent constraints. |
| Packaging | `frontend/package-lock.json` exists. Python dependencies are specified with version ranges in requirements files, not a pinned lock. `.gitignore` is present. |

The project has a local Git repository with baseline commit `a66510d` (`Establish local synthetic MVP baseline`) and hardening commit `17cbfde` (`Harden synthetic local demo workflow`). Branch `main` tracks `origin/main`. Generated directories, caches, `node_modules`, and `.env` remain ignored by `.gitignore`. No CI workflow was found in the inspected project files.

## Feature status

| Feature/system area | Status | As-built scope and limitation |
|---|---|---|
| Local review interface | **Implemented for synthetic demo** | The default mode selects bundled synthetic fixtures and renders no file picker. A separate local-file mode requires an explicit synthetic-only acknowledgement before enabling notebook/CSV selection. The acknowledgement cannot verify file contents. Findings, per-finding coach disposition/note, and report downloads are supported. UI test coverage is small; no automated browser E2E suite was found. |
| API/service | **Implemented for local use** | FastAPI exposes health, synthetic profile/fixtures, and review routes; restricts to loopback and bounds request size. It has no user accounts, persistence, hosted API, or production operations. |
| Notebook structure | **Implemented, deliberately basic** | Notebook JSON and selected document structure are parsed as input data. Cells are not executed. This is not a full Jupyter compatibility or semantic validator. |
| Exact submission checks | **Implemented when evidence exists** | Supported checks include expected output filename, CSV headers, row count, and prediction IDs/order where explicit profile values are supplied. CSV parsing is bounded to 10,000 data records (header excluded; blank records included); over-limit input returns HTTP 413, and malformed CSV returns HTTP 400 with no partial findings. Missing inputs lead to “not checked.” It does not validate score quality or arbitrary event-specific output semantics. |
| Required files/path | **Partial** | Inventory/path checks can run when an explicit synthetic file inventory and profile requirements are present. The app does not reconstruct a real competition environment or prove paths will resolve there. |
| Static code signals | **Partial/heuristic** | Pattern checks identify selected install/network/import/path/credential and train-test/alignment patterns. They can miss behavior and produce false alarms; they are not a security, leakage, or compliance analyzer. |
| Rule profiles | **Synthetic only** | The default selectable profile is fictional. Fixtures load synthetic profile variations to exercise behavior. There is no official event profile, editor, source-validation process, or source update system. |
| Missing/ambiguous evidence | **Implemented in represented cases** | Checker can return `not_checked` or `needs_coach_review`; saved fixtures cover selected cases. No broad independent evaluation of abstention behavior exists. |
| Coach disposition | **Implemented, transient** | Accepted/dismissed/unresolved and a note are kept in current browser state and included when exporting. No saved sessions, shared review, or persistent history. |
| Reports | **Partial** | HTML and JSON are generated for browser download, with escaped content and limitations. They may contain filenames, finding evidence/IDs, coach notes, and optional AI explanations. There is no report preview screen. Escaping protects markup, not sensitive text; downloaded files remain under user/OS control. |
| AI explanation | **Implemented as optional integration; external path not integration-tested** | Off unless configured and separately opted in. It receives eligible heuristic finding excerpts, not full notebook/CSV content, and validated output cannot change deterministic status. Unit tests use controlled/fake results; no real or controlled-network provider call was exercised. Pattern redaction and response phrase filtering are best-effort; neither guarantees removal of sensitive information or definitive-sounding claims. Citation validation does not establish truth. |
| Privacy and security | **Designed for synthetic local use; not independently reviewed** | No database or telemetry path is present in the assessed code. Default processing is local; optional AI is an external-transfer exception. Local-file mode requires acknowledgement, but it cannot technically verify that a file is synthetic. No independent threat-model, penetration, fuzz, or privacy review is documented as completed. |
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
| FR-08 — Protect files | **Partial:** default path is local with bounded input and optional external AI. Local-file mode requires a synthetic-only acknowledgement but cannot verify input contents; reports can contain source-derived or coach-entered text; external provider transfer has not been integration-tested. |
| FR-09 — Handle unknown rules | **Implemented for represented synthetic requirements:** no official rule-source freshness/staleness verification exists. |

The architecture document now labels report preview and official source-backed profile review as absent capabilities rather than current implementation.

## Verification performed for this assessment

| Command/check | Result |
|---|---|
| `python -m pytest -q` from project root | **25 passed**, one `DeprecationWarning` from the installed Starlette test client using the deprecated `anyio.abc.BlockingPortal` alias; 9.87 seconds. |
| `npm test -- --run` from `frontend/` | **8 passed** across 2 files; 5.16 seconds. Covers fixture review, coach decisions, AI opt-in, local-file safeguards, CSV error handling, and JSON/HTML report state. Vitest test timeout is set to 15 seconds because a test exceeded the default 5 seconds during this run; assertions are unchanged. |
| `npm run build` from `frontend/` | **Passed**; Vite 6.4.6 transformed 31 modules and produced the bundle in 1.22 seconds. |
| `python tools/validation/check_ai_integration.py` | **No-send guard verified (exit 2):** without the explicit flag it makes no provider request. |
| `python tools/validation/check_ai_integration.py --send-synthetic-fixture` | **Skipped (exit 2):** no complete provider configuration is present in the API process environment. No provider request was made; no real provider is claimed as verified. |
| Manual local-browser workflow on 2 December | Desktop Chrome loaded synthetic case `SYN-019` and ran the review; the visible network request was `needs_coach_review`, execution evidence was `not_checked`, and the network finding was marked `dismissed` with a review note. Fresh JSON and HTML downloads (`notebook-preflight-report (1).json`, `notebook-preflight-report (1).html`) were verified in Downloads on 2 December; parsed JSON and HTML checks confirmed the evidence, disposition, note, and no-execution statements, while the older 30 November files kept their original sizes and timestamps. AI was off and no notebook was executed. This is a manual smoke run, not an automated browser E2E suite. |
| `npm audit` from `frontend/` | **0 vulnerabilities reported** by npm for the current lockfile/dependency tree. This is not a security review. |
| Saved `benchmarks/synthetic-v2/results/deterministic-baseline.json` and `.md` | **28 cases; 0 expected-result mismatches** for status, finding code, and evidence pointer. No evaluator was rerun during this documentation task. |

The v2 split is 20 development cases and 8 reserved holdout cases. Corpus documentation explicitly says the holdout is not blind because fixtures and evaluator were authored in the same work session. Several check types have only one case; many checks have no holdout examples. Therefore the benchmark shows conformance to authored examples only. It does not estimate real-world precision/recall or establish product utility.

The available scripts do not include frontend lint/type checking. The automated frontend suite uses jsdom and is not a full browser automation, cross-browser suite, or accessibility audit. Visible keyboard focus and reduced-motion support were added, but broader assistive-technology review is still absent. `npm audit` is a dependency scan only. No real provider was called, no notebook was run, and no real student/competition files were used.

## Main risks and gaps

### Product and evidence

- The core problem, review frequency, time cost, target buyer, and alternative workflow remain hypotheses.
- Public-source competition participation is not evidence of coach need or purchasing behavior.
- Existing platform/manual/notebook-tool alternatives may already cover a user's actual task; the project has not compared observed user workflows.
- Synthetic rules do not establish requirements for any live competition.

### Technical quality

- Checks can be wrong outside represented cases; sparse fixture counts make broad accuracy claims unsound.
- Basic parsing and pattern scans are not full notebook/static-analysis engines.
- The local-file mode's synthetic-only checkbox is an acknowledgement, not a content-verification control.
- The AI transfer boundary and provider behavior are not verified against a real/test endpoint; redaction cannot guarantee removal of sensitive content.
- No browser E2E, comprehensive accessibility, cross-platform install, or independent adversarial security assessment is recorded. The desktop Chrome export check is a manual smoke run; it does not establish broad browser coverage.
- No CI workflow or pinned Python dependency lockfile is present; checks must currently be run locally and the Python environment is less reproducible than a locked build.

### Privacy, competition, and operational readiness

- The system has no persistent server store, but it cannot control user-managed downloads and is not a certified secure environment.
- Real artifacts could contain code, identifiers, credentials, licensed data, or restricted competition material. Rules and authorization must be checked for the exact event before any future real-file phase.
- Any future external or public use needs a qualified privacy/legal review and adult/guardian involvement for business, provider, contracts, or data-handling decisions as project guidance already notes.
- No deployment, incident handling, support, retention policy, or operational monitoring exists.

## Recommended priority order for project hygiene

These are recommendations from the assessment, not authorization to advance a product phase.

1. Keep the synthetic-only claim prominent in demos and documentation; never present fixture results as customer validation.
2. Preserve the Git history and keep the ignored environment/secret files out of commits; Python dependency versions are still not locked.
3. Keep the PRD and architecture's planned profile review/report preview clearly marked as incomplete; the current UI has no report preview or official profile review.
4. If continuing technical evaluation, create independently authored, non-template-leaking held-out fixtures and expand per-check samples before making accuracy statements.
5. Keep any later real-user/data or live-provider work behind a separate explicit authorization and security/privacy/rule review.

## Stopping point

This assessment and the portfolio case-study text are the deliverable. Current evidence supports a small synthetic technical demonstration only. Stop before real-user activity, real data processing, official competition claims, external AI testing with private content, product expansion, commercial claims, publication, or deployment. Demand and willingness to pay remain unvalidated.
