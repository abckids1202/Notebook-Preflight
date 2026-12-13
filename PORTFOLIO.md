# Notebook Preflight — Portfolio Case Study

## Project at a glance

**Notebook Preflight** is a local-first prototype that checks notebook structure and a supplied output file against a fictional practice profile. It separates exact file checks from cautious static signals, shows the evidence behind each result, and leaves ambiguous findings for a person to review.

| | |
|---|---|
| Project type | Full-stack product prototype and technical feasibility assessment |
| Intended user | Competition coach or instructor (hypothesis; not validated) |
| Stack | React, Vite, FastAPI, Python, pytest, Vitest, Docker, GitHub Actions |
| Data used | Synthetic fixtures only |
| Current status | Synthetic local MVP with hosted invite-only demo groundwork; not deployed |
| Evidence statement | **Technical feasibility assessed on synthetic fixtures; customer demand not validated.** |

> **Portfolio honesty:** interviews and outreach were skipped by founder preference. No prospect, coach quote, user frequency, buyer, budget, product usage, or willingness-to-pay evidence is claimed. Public competition activity establishes context only. The project cannot establish that coaches have this problem or would use or pay for this product.

## The product hypothesis

The product hypothesis is that an instructor reviewing a student's competition notebook may want a quick pre-sign-off check for specific structural and submission-format mistakes. That hypothesis has not been validated with coaches. Public documentation and competition activity help define the setting, but they are not evidence of workflow pain or demand.

The prototype intentionally answers a smaller technical question: can a local tool inspect a notebook as data, compare supplied output against explicit synthetic requirements, and explain what it did and did not check—without executing notebook code?

## What I built

- A React interface that defaults to a built-in synthetic-fixture demo, with a separate local-file mode. The latter requires a synthetic-only acknowledgement before selecting `.ipynb`/optional `.csv` files; it cannot verify their contents.
- A FastAPI service with a loopback-only local mode and an invite-protected hosted mode. Hosted profile and fixture APIs require an invite, reviews accept only exact bundled synthetic fixtures, AI is disabled, and liveness/readiness probes remain public; it is not deployed.
- A Python check engine that parses notebook JSON without running cells, checks exact output properties when required evidence is supplied, and labels static code-pattern signals for coach review. CSV processing is capped at 10,000 data records; malformed or over-limit CSVs return explicit errors without partial findings.
- HTML and JSON report downloads with limitation language and escaped markup. Reports may contain filenames, finding evidence/IDs, coach notes, and optional AI explanations; escaping does not redact sensitive text, and downloaded files are managed by the browser and operating system.
- Added visible focus outlines, including around visually hidden file inputs, and reduced-motion support. This is a focused usability improvement, not a complete accessibility audit.
- An optional, disabled-by-default AI explanation path. It can explain existing heuristic findings after explicit per-review opt-in and server-side provider configuration; the guarded smoke command only sends fixture `SYN-019` and claims provider success only on `PASS`.
- A synthetic benchmark corpus with 28 cases and authored expected results.

The local-file checkbox is an acknowledgement and remains a product instruction, not a technical block against selecting non-synthetic files. This prototype is not approved for real student or active competition material.

## Architecture and data flow

```mermaid
flowchart LR
    U[Coach using local browser] -->|selected files| UI[React and Vite UI]
    UI -->|loopback HTTP| API[FastAPI on 127.0.0.1]
    API --> PARSE[Parse notebook JSON as data]
    PARSE --> CHECK[Python deterministic checks and static signals]
    PROFILE[Synthetic profile and fixtures] --> CHECK
    CHECK -->|findings, evidence, limits| UI
    UI -->|local download on request| REPORT[Escaped HTML or JSON report]
    CHECK -. optional opt-in only .-> AI[Configured AI provider explains eligible heuristic signals]
```

The deterministic local flow does not require an external service, database, login, telemetry, or notebook execution. The hosted synthetic demo processes only its bundled fixture inputs in memory. Optional AI exists only in local mode, remains off by default, and has not passed a live provider integration check.

## Key engineering and product decisions

### Exact checks and heuristics have different labels

CSV headers, row counts, filenames, and prediction identifiers can be checked deterministically when the profile supplies the expected values. Static scans for commands, imports, paths, credentials, or possible train/test alignment are signals. They can miss conditions or raise false alarms, so they are displayed as requiring human review.

### Missing evidence means “not checked”

The checker does not turn an absent output file, schema, reference identifier list, or runtime record into a pass. That makes the boundary of a result visible and reduces the risk of an unsupported all-clear.

### Notebook execution stays out of scope

Notebook cells are treated as untrusted text and are not run. The product therefore cannot claim that a notebook executes cleanly, is safe, follows every competition rule, or contains no leakage. A coach or student would have to verify execution in the target environment separately.

### Local-first has an explicit exception

Default checks are local. Optional AI is separate, off by default, and requires opt-in. The AI's role is explanatory; deterministic results remain authoritative for exact checks. A real provider transfer has not been tested as part of this assessment.

## Technical evidence

The repository's current checks produced on 13 December 2026:

| Check | Result | What it supports |
|---|---:|---|
| Python suite | 42 passed; 1 Starlette/AnyIO deprecation warning | Local run and GitHub Actions run #22 on commit `d8cdd34`; backend suite includes hosted boundary, readiness, and rate-limiter checks |
| Frontend suite | 15 passed across 3 files | Covers fixture workflow, local-mode guard, opt-in, hosted UI behavior, API invite handling, invite-required state, CSV error, and report state serialization |
| Production frontend build | Passed; 31 modules transformed | Vite can produce the current frontend bundle |
| Browser E2E | 4 Playwright/Chromium tests passed | Covers local and loopback HTTPS hosted-mode flows, missing/invalid invite denial, valid invite review, coach disposition/note, and JSON/HTML downloads; nine axe scans found no WCAG A/AA violations; no browser errors or external requests; local 390×844 viewport had no horizontal overflow. The temporary self-signed certificate is ignored, so provider TLS remains unverified |
| `npm audit --audit-level=high` | 0 vulnerabilities reported | Current npm dependency audit result; not a security certification |
| `pip-audit -r requirements-dev.txt` | No known vulnerabilities | Python dependencies resolve without known advisories after the pytest fix |
| Gitleaks | Full history and Git-visible worktree passed with two exact synthetic-test false positives allowlisted | No other secret-like values were found; this is not a security certification |
| GitHub Actions run [#22](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119126610) | All five jobs passed on commit `d8cdd34` | Backend (42 Python tests and pip-audit), frontend (15 tests, npm audit, Vite build), Gitleaks, Docker build and configured Trivy high/critical scan, plus 4 Playwright/Chromium E2E tests with nine axe scans passed; this is not a security certification |
| Local load-runner smoke check | 20 SYN-001 requests, all 200, zero invalid responses/errors | Five-second loopback run, paced at 4 request starts/second; this does not establish hosted capacity or memory headroom |
| Synthetic-v2 stored baseline | 28 of 28 case outputs matched authored status, finding code, and evidence expectations | The implementation conforms to these authored fixtures |

The corpus split is 20 development cases and 8 reserved holdout cases. The corpus documentation says the holdout is not blind because the expected cases and evaluator were authored in the same work session. Some checks have only one represented example, and several check types have no holdout case. These are conformance results for synthetic scenarios, not independent accuracy estimates, real notebook performance, user outcomes, or market validation. The Python warning comes from Starlette's test client using a deprecated AnyIO alias.

A desktop Chrome walkthrough on 6 December loaded `SYN-019`, ran the review, set a coach disposition and note, and downloaded JSON and HTML reports. Playwright/Chromium now automates that local flow and a separate hosted-mode flow on loopback HTTPS, including invite denial and successful invite review. Nine axe WCAG A/AA scans found no violations; the 390×844 local run had no horizontal overflow. Provider-hosted browser verification, manual screen-reader review, broader viewport/browser coverage, and staging load tests remain open. No AI provider request was made.

## Current feature boundary

### Implemented

- Local browser UI and loopback API for the synthetic workflow.
- Basic notebook document/structure parsing without execution.
- Exact checks for supported filename, CSV column, row-count, and supplied prediction-ID conditions.
- Required-file inventory checks only when an inventory is supplied.
- Limited static review signals with evidence locations and human-review wording.
- `issue_found`, `no_issue_found`, `not_checked`, and `needs_coach_review` outcomes.
- In-session accepted/dismissed/unresolved decisions and optional notes, included in user-requested report downloads.
- Synthetic fixture loading, test suite, and benchmark result artifacts.
- Optional provider integration behind configuration and per-review opt-in.
- Hosted invite-only synthetic-demo foundation with exact-fixture enforcement, no AI, request bounds, security headers, and per-worker review concurrency limits.
- Docker image definition, `/api/health` liveness, `/api/ready` fixture-corpus readiness, and CI checks/scans configured for release verification.

### Partial or limited

- The selectable/default profile is fictional. Included cases supply synthetic variations to exercise checks; there is no official event profile, profile editor, profile review process, or automatic source refresh.
- “Static review” is a bounded pattern scan, not a full Python or notebook semantic analysis. It cannot prove data leakage, detect every network call, understand execution order, or establish safety.
- Output validation checks the fields and identifiers explicitly encoded in the synthetic profile. It does not verify competition scoring semantics, prediction quality, or arbitrary CSV business rules.
- Review decisions are transient browser state until exported; there is no saved review history or account.
- Reports are downloadable HTML/JSON; the current UI has no report preview screen.
- AI settings, payload filtering, and response validation have tests, but no live or controlled-network provider integration was exercised. Citation allow-list validation does not prove that an explanation is true.
- Local-file mode relies on a user acknowledgement and does not technically reject real files; hosted mode rejects all inputs except exact bundled fixtures.

### Not implemented

- Customer interviews, outreach, coach usability testing, real-user pilot, or willingness-to-pay validation; interviews/outreach were intentionally skipped.
- Official competition rules ingestion or any claim of event compliance.
- Notebook execution, clean-start verification, runtime measurement, or sandboxing.
- Multiple coach accounts, saved workspaces, persistence, collaboration, cloud storage, telemetry, or an actual hosted deployment.
- A report/session deletion control beyond normal browser/session handling and user management of downloaded files.
- Hosted browser E2E, hosted load testing, manual screen-reader and comprehensive accessibility review, and independent security/privacy review.
- A separate, independent benchmark set or statistically useful per-check accuracy estimate.

## Delivery and project-management assessment

The code is split into a small frontend, backend, tests, synthetic fixtures, and planning/evidence documents. A frontend lockfile exists; Python dependencies use bounded version ranges rather than a lockfile. A GitHub Actions workflow runs tests, builds, and configured security scans. Release changes are committed on `codex/controlled-synthetic-release` and pushed to its upstream; the tree was clean at the latest check.

The most important next quality gate for any public demo is to keep the demo on synthetic cases and align planning claims with the actual interface. Before accepting real material, the project would need a separately authorized phase covering an official profile and source review, privacy/competition permissions, data lifecycle, threat review, and broader security/usability checks. This assessment does not authorize those activities.

## Three-minute demo script

1. **Set the boundary (20 seconds):** “This is a synthetic technical prototype. It does not establish coach demand, and it does not execute notebooks.”
2. **Stay in the built-in fixture mode (35 seconds):** Confirm the demo mode has no file picker. Choose `SYN-001`, show the supplied synthetic profile, and explain that “no issue found” applies only to checks with sufficient evidence.
3. **Show an exact mismatch (40 seconds):** Choose a fixture for the output mismatch, such as `SYN-009` for a missing required column. Point to the exact CSV evidence and synthetic requirement.
4. **Show a review signal (35 seconds):** Choose a static install/network/alignment fixture. Explain that text-pattern evidence means “needs coach review,” not a confirmed violation.
5. **Show abstention and reporting (35 seconds):** Choose a missing/ambiguous-evidence fixture such as `SYN-025` or `SYN-028`, show “not checked,” record a coach disposition, and download the HTML/JSON report.
6. **Close with limits (15 seconds):** “The authored synthetic cases pass their conformance expectations. We have not validated real-world accuracy, coach workflow fit, demand, or willingness to pay.”

Before presenting, verify fixture IDs against the case manifest and use only synthetic inputs. Do not display API keys, local personal paths, private files, or an AI provider request.

## Interview-ready explanations

**What problem are you solving?**  
“The hypothesis is that a coach might benefit from catching a few specific notebook-structure or submission-format problems before sign-off. I have not interviewed coaches, so I describe that as a hypothesis rather than a validated pain point.”

**Why not execute notebooks?**  
“Notebook cells are arbitrary code and can access files, network services, or credentials. For this prototype I kept the checker read-only and local. That makes the supported claim narrower: it inspects structure and supplied output; it does not verify a clean run.”

**Why use deterministic checks and AI together?**  
“Exact properties such as column names and IDs should use deterministic logic. AI is optional and limited to explaining an existing heuristic signal with allowed evidence references. The app does not use AI to set check status, but its phrase filter is best-effort; AI text remains untrusted and cannot be treated as a compliance, safety, or no-leakage verdict.”

**What does the benchmark prove?**  
“It proves that the current implementation matches expected outputs for 28 authored synthetic cases. The holdout is not blind, several checks have tiny samples, and none of this proves performance on real notebooks.”

**Is there product-market fit?**  
“No. Interviews and outreach were skipped by choice. Public sources establish that competition settings exist, but demand, actual use, buyer authority, and willingness to pay remain unvalidated.”

## Portfolio-safe résumé bullets

Use only the wording that matches your personal contribution:

- Built a local-first React/FastAPI prototype for static Jupyter structure and CSV submission checks, with loopback request limits and no notebook execution.
- Designed a synthetic 28-case benchmark and evaluation report that separates exact checks, heuristic review signals, and “not checked” outcomes.
- Added opt-in, evidence-grounded AI explanations behind deterministic findings, with excerpt filtering and response/citation validation; kept the feature disabled by default.
- Documented security boundaries, competition-rule uncertainty, and the distinction between technical feasibility and unvalidated customer demand.

Do not add user counts, time saved, error-reduction, competition outcomes, conversion, retention, or revenue claims unless later evidence supports them.
