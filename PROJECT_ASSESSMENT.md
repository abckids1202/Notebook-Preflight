# Notebook Preflight — Project and System Assessment

**Assessment date:** 13 December 2026
**Scope:** Local MVP, invite-protected hosted synthetic-demo mode, synthetic benchmark, CI/container hardening, current documentation, and available local/GitHub verification. No customer research or real-data review was performed.

## Executive assessment

Notebook Preflight is a functioning **local synthetic MVP with hosted invite-protected demo groundwork**. It parses notebook files as data, compares supplied output to synthetic profile values, shows limited static signals with evidence, records temporary coach decisions, and exports reports. A hosted configuration accepts only exact bundled fixtures, requires a signed invite for profile/fixture/review APIs, disables AI, and never executes notebook code. The container and CI scan pipeline are present, but there is no provider deployment or staging environment.

The project is **not ready for hosted release, real-file use, production, or customer claims**. The profile and fixtures are synthetic; local-file mode's acknowledgement cannot verify selected contents; optional local AI may send best-effort redacted excerpts after explicit opt-in; hosted mode disables AI and arbitrary files. Provider-level TLS/proxy/rate limits, staging workflow, workload evidence, accessibility review, independent security/privacy review, official event profile, user validation, and demand evidence are absent. The defensible status sentence is:

> **Technical feasibility assessed on synthetic fixtures; customer demand not validated.**

Interviews and outreach were skipped by founder preference. Demand, use, buyer identity/authority, and willingness to pay remain unvalidated. Public-source research supports only dated claims about the existence of some competition settings and adjacent tools; it does not establish coach pain or buying behavior.

## Repository state relevant to the assessment

| Area | Current contents and role |
|---|---|
| Frontend | `frontend/src/App.jsx`, `api.js`, and `report.js`: React UI defaults to a built-in fixture demo with no file picker; a separate local-file mode requires a synthetic-only acknowledgement before enabling file selection. Findings/dispositions and HTML/JSON downloads are supported. Vite configuration and tests are in `frontend/`. |
| Backend | `backend/app.py`: local/hosted routes, invite enforcement, host/origin and request bounds, synthetic profile/fixture loading, review endpoint, optional local provider wiring. `backend/runtime.py` validates hosted settings; `backend/invites.py` creates/verifies short-lived signed links. `backend/checks.py` performs notebook parsing and exact/static checks. |
| Tests | Python tests cover checks, API/loopback boundaries, fixtures, no-execution guard, AI filtering. Frontend tests cover the app/report modules. |
| Synthetic data | `benchmarks/synthetic-v1/` and `benchmarks/synthetic-v2/`. The current v2 corpus has 28 `SYN-###` cases, per-case expected output, and saved deterministic baseline reports. |
| Evaluation tools | `tools/validation/build_synthetic_v2.py` creates the corpus; `evaluate_synthetic_v2.py` evaluates the deterministic checks without running notebooks and writes reports. |
| Planning and evidence | PRD, workflow, architecture, roadmap, privacy/security, quality plan, customer-discovery notes, public evidence register, and coding-agent constraints. |
| Packaging and CI | Multi-stage non-root Dockerfile with Alpine runtime and `/api/ready` health check. `.github/workflows/ci.yml` runs Python/frontend checks and dependency, Gitleaks history, and high/critical Trivy scans. Python requirements use bounded ranges rather than a lockfile. |

The current release work is on `codex/controlled-synthetic-release`, pushed to its upstream. GitHub Actions run [#22](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119126610) passed all five jobs on commit `d8cdd347e7e254244fb3af38015a447eab59538b`, including local and loopback hosted-mode Chromium browser flows. The browser suite verifies invite-required/invalid-invite handling and the valid hosted synthetic review/export path. Local generated caches, `node_modules`, `.env`, evaluation corpora, and datasets are ignored as configured.

## Feature status

| Feature/system area | Status | As-built scope and limitation |
|---|---|---|
| Local review interface | **Implemented for synthetic demo** | The default mode selects bundled synthetic fixtures and renders no file picker. A separate local-file mode requires an explicit synthetic-only acknowledgement before enabling notebook/CSV selection. The acknowledgement cannot verify file contents. Findings, per-finding coach disposition/note, and report downloads are supported. Playwright/Chromium covers both the local synthetic flow and the hosted-mode UI/API flow on loopback HTTPS; this does not exercise a provider deployment or replace manual assistive-technology review. |
| API/service | **Implemented locally and in hosted synthetic mode** | Local mode is loopback-only. Hosted mode is fail-closed, validates host/origin settings, requires a signed invite for profile, fixture catalog, fixture file, and review APIs, accepts exact bundled fixture inputs only, disables AI, bounds requests, and includes health/readiness endpoints. Health/readiness remain public for platform probes. No accounts or persistence. |
| Notebook structure | **Implemented, deliberately basic** | Notebook JSON and selected document structure are parsed as input data. Cells are not executed. This is not a full Jupyter compatibility or semantic validator. |
| Exact submission checks | **Implemented when evidence exists** | Supported checks include expected output filename, CSV headers, row count, and prediction IDs/order where explicit profile values are supplied. CSV parsing is bounded to 10,000 data records (header excluded; blank records included); over-limit input returns HTTP 413, and malformed CSV returns HTTP 400 with no partial findings. Missing inputs lead to “not checked.” It does not validate score quality or arbitrary event-specific output semantics. |
| Required files/path | **Partial** | Inventory/path checks can run when an explicit synthetic file inventory and profile requirements are present. The app does not reconstruct a real competition environment or prove paths will resolve there. |
| Static code signals | **Partial/heuristic** | Pattern checks identify selected install/network/import/path/credential and train-test/alignment patterns. They can miss behavior and produce false alarms; they are not a security, leakage, or compliance analyzer. |
| Rule profiles | **Synthetic only** | The default selectable profile is fictional. Fixtures load synthetic profile variations to exercise behavior. There is no official event profile, editor, source-validation process, or source update system. |
| Missing/ambiguous evidence | **Implemented in represented cases** | Checker can return `not_checked` or `needs_coach_review`; saved fixtures cover selected cases. No broad independent evaluation of abstention behavior exists. |
| Coach disposition | **Implemented, transient** | Accepted/dismissed/unresolved and a note are kept in current browser state and included when exporting. No saved sessions, shared review, or persistent history. |
| Reports | **Partial** | HTML and JSON are generated for browser download, with escaped content and limitations. They may contain filenames, finding evidence/IDs, coach notes, and optional AI explanations. There is no report preview screen. Escaping protects markup, not sensitive text; downloaded files remain under user/OS control. |
| AI explanation | **Implemented as optional integration; external path not integration-tested** | Off unless configured and separately opted in. It receives eligible heuristic finding excerpts, not full notebook/CSV content, and validated output cannot change deterministic status. Unit tests use controlled/fake results; no real or controlled-network provider call was exercised. Pattern redaction and response phrase filtering are best-effort; neither guarantees removal of sensitive information or definitive-sounding claims. Citation validation does not establish truth. |
| Privacy and security | **Synthetic boundaries implemented; review incomplete** | No database, analytics, or content logging path is intended. Local AI is an explicit external-transfer exception; hosted AI is disabled. Hosted profile/fixture/review APIs require a bearer invite. Invite links are replayable until expiry and have no per-link revocation. Provider logs/TLS termination are unverified. No independent security/privacy review or full adversarial assessment is complete. |
| Customer evidence | **Not collected by choice** | No interviews, outreach, pilot, usability evidence, customer notebook, quote, product usage, or willingness-to-pay evidence. Do not show discovery artifacts as evidence of real prospects. |
| Deployment/reliability | **Foundation implemented; not deployed** | Non-root multi-stage container, readiness/health endpoints, invite issuance script, and GitHub CI/scans exist. No provider, region, account, spending, edge rate limit, monitoring, staging, load test, rollback rehearsal, or public deployment has been approved or completed. |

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
| `python -m pytest -q` from project root | **42 passed**, one Starlette/AnyIO deprecation warning; GitHub Actions run #22 passed the same backend suite on commit `d8cdd34`. |
| `npm test` from `frontend/` | **15 passed** across 3 files, including hosted invite API handling and invite-required UI. |
| `npm run build` from `frontend/` | **Passed**; Vite transformed 31 modules. |
| `npm run test:e2e` from `frontend/` | **4 passed** in local Chromium. The tests ran the local and loopback hosted-mode `SYN-019` flows, checked missing/invalid invite denial, recorded a coach disposition and note, and read both actual download files. Nine local desktop/mobile/hosted axe scans reported no WCAG A/AA violations; the 390×844 local flow had no horizontal overflow. |
| `python tools/validation/check_ai_integration.py` | **No-send guard verified (exit 2):** without the explicit flag it makes no provider request. |
| `python tools/validation/check_ai_integration.py --send-synthetic-fixture` | **Skipped (exit 2):** no complete provider configuration is present in the API process environment. No provider request was made; no real provider is claimed as verified. |
| Manual local-browser workflow on 2 December | Desktop Chrome loaded synthetic case `SYN-019` and ran the review; the visible network request was `needs_coach_review`, execution evidence was `not_checked`, and the network finding was marked `dismissed` with a review note. Fresh JSON and HTML downloads (`notebook-preflight-report (1).json`, `notebook-preflight-report (1).html`) were verified in Downloads on 2 December; parsed JSON and HTML checks confirmed the evidence, disposition, note, and no-execution statements, while the older 30 November files kept their original sizes and timestamps. AI was off and no notebook was executed. This is a manual smoke run, not an automated browser E2E suite. |
| `npm audit --audit-level=high` from `frontend/` | **0 high/critical vulnerabilities** reported in GitHub Actions. This is not a security review. |
| Saved `benchmarks/synthetic-v2/results/deterministic-baseline.json` and `.md` | **28 cases; 0 expected-result mismatches** for status, finding code, and evidence pointer. No evaluator was rerun during this documentation task. |

The v2 split is 20 development cases and 8 reserved holdout cases. Corpus documentation explicitly says the holdout is not blind because fixtures and evaluator were authored in the same work session. Several check types have only one case; many checks have no holdout examples. Therefore the benchmark shows conformance to authored examples only. It does not estimate real-world precision/recall or establish product utility.

The frontend has jsdom tests and local Chromium E2E for both modes. The browser suite covers desktop/mobile local screens plus the hosted-mode invite-required, invalid-invite, and valid-invite review/export flow on loopback HTTPS. Nine axe scans reported no violations; the 390×844 local viewport had no horizontal overflow. Playwright ignores the temporary self-signed certificate, so this does not verify trusted TLS or a provider deployment. It does not replace manual screen-reader review or full cross-browser coverage. Local browser reviews also exercised keyboard interaction and corrected a low-contrast focus indicator. GitHub Actions run [#22](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119126610) passed all five jobs with these four browser tests. No real provider was called, no notebook was run, and no real student/competition files were used.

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
- No provider-hosted browser E2E, manual screen-reader audit, comprehensive accessibility review, cross-platform install, or independent adversarial security assessment is recorded. The loopback hosted-mode browser test does not establish provider deployment, trusted TLS, or edge behavior.
- Python dependency versions are bounded but not locked; Docker build and CI improve repeatability but do not make dependency resolution fully reproducible.

### Privacy, competition, and operational readiness

- The system has no persistent server store, but it cannot control user-managed downloads and is not a certified secure environment.
- Real artifacts could contain code, identifiers, credentials, licensed data, or restricted competition material. Rules and authorization must be checked for the exact event before any future real-file phase.
- Any future external or public use needs a qualified privacy/legal review and adult/guardian involvement for business, provider, contracts, or data-handling decisions as project guidance already notes.
- Provider-specific deployment, incident handling, monitoring/alerts, retention verification, staging, and rollback have not been configured or verified. Provider-neutral drafts are in [`OPERATIONS_RUNBOOK.md`](OPERATIONS_RUNBOOK.md) and [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).

## Recommended next steps under the current local-only choice

1. Continue using the loopback-only local synthetic demo; keep real student and active competition files out of scope.
2. Finish the unverified local quality work that can be completed without hosting: manual screen-reader and broader viewport review, then fix blocking issues and update the evidence record. The new local Chromium suite covers its defined screens and current viewport only.
3. Keep provider recommendation and budget approval dormant. If the owner later chooses to revisit hosting, [`HOSTING_DECISION.md`](HOSTING_DECISION.md) is a research note only; an adult account owner must review current terms, total costs, and the explicit spending cap before any account or staging work.
4. Treat provider-hosted staging, provider TLS/accessibility checks, provider-level load targets, monitoring, incident, and rollback verification as future gates. The loopback hosted-mode browser test is not staging evidence. Do not distribute invite links before those gates pass.
5. Treat real-file handling as a separate future release requiring an authoritative profile plus qualified privacy, security, competition-rule, and legal review. Customer interviews and demand validation remain skipped/unvalidated by founder choice.

## Stopping point

Current evidence supports a local synthetic MVP and hosted synthetic-demo groundwork only. The current decision is to keep it local; no provider, spend cap, or deployment is approved, and no invite links have been distributed. Stop before real-user research, real data processing, official competition claims, external AI testing with private content, commercial claims, or public launch. Demand and willingness to pay remain unvalidated.
