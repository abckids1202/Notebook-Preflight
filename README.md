# Notebook Preflight

Notebook Preflight is a local-first MVP for reviewing a notebook and supplied output against a **fictional synthetic practice profile**. It demonstrates technical feasibility and a coach review workflow. It does not validate customer demand, willingness to pay, or competition performance, and it has no production deployment.

**Customer interviews and outreach were skipped by founder preference. Demand, usage, and willingness to pay remain unvalidated.** The included cases are synthetic test scenarios, never prospects or customer evidence.

## What works

- React interface and FastAPI service for one default synthetic profile plus fixture-specific synthetic variants.
- The default **Synthetic fixture demo** uses only bundled `SYN-###` cases and has no file picker.
- A separate **Local synthetic files** mode accepts one `.ipynb` and an optional `.csv` after an explicit synthetic-only confirmation. This acknowledgement cannot inspect or guarantee file contents; do not use real student, personal, licensed, or active competition material.
- Parse basic notebook v4 structure without executing cells.
- Check expected file inventory, output filename, exact CSV columns, row count, and IDs where the profile supplies those values.
- Limit CSV review to 10,000 data records (header excluded; blank records included). Reject malformed or over-limit CSVs explicitly without returning partial findings.
- Show static review signals for visible install/network commands, imports outside the synthetic package list, local paths, credential-like patterns, and possible data/alignment concerns. Signals require coach review.
- Record accepted, dismissed, or unresolved decisions and a short note in the current browser session.
- Export a print-friendly HTML report or JSON report.
- Optionally request an evidence-grounded AI explanation after explicit opt-in, if a provider is configured. No AI provider is enabled by default.

The local-file confirmation is an instruction, not a technical content-verification control. Treat the whole app as a synthetic demo, not an approved real-data workflow.

The 28-case corpus includes development and held-out templates. Its holdout is a conformance smoke set, not an independent accuracy estimate. See [`benchmarks/synthetic-v2/README.md`](benchmarks/synthetic-v2/README.md).

## Run locally on Windows

Open PowerShell in this project directory. Python 3.11+ and Node.js 20+ are expected.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Set-Location frontend
npm ci
```

Start the API in one PowerShell window from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Start the UI in a second PowerShell window:

```powershell
Set-Location frontend
npm run dev
```

Open `http://127.0.0.1:5173`. Stay in **Synthetic fixture demo**, choose a `SYN-###` case under **Synthetic example**, and select **Load fixture** to begin. This is the recommended portfolio walkthrough. The separate local-file mode is for synthetic files only and requires an acknowledgement. The default local API accepts loopback requests only. For a built local bundle, run `npm run build` from `frontend/`, then start the API; FastAPI serves `frontend/dist` at `http://127.0.0.1:8000`.

## Hosted synthetic-demo mode

The repository now contains a provider-neutral container and a fail-closed hosted mode, but **it is not a production release**. Hosted mode requires `NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS`, an HTTPS `NOTEBOOK_PREFLIGHT_PUBLIC_ORIGIN`, and a signing key of at least 32 bytes in `NOTEBOOK_PREFLIGHT_INVITE_SIGNING_KEY`. A valid invite is required to load the hosted profile and fixture catalog or run an exact bundled synthetic review. AI is disabled and arbitrary local-file selection is hidden. `/api/health` and `/api/ready` remain public for service probes. The app reports `official_profile_ready: false` because no source-backed profile exists.

The API uses short-lived signed bearer links (maximum 24 hours); links can be replayed until expiry, and rotating the signing key invalidates every outstanding link. `/api/health` is the liveness endpoint; `/api/ready` checks the bundled synthetic corpus. Latest code-check run [#24](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119745286) passed backend, frontend, secret-scan, container, and Chromium browser jobs on source commit `d75b200`. The browser job checks the local flow and an invite-protected hosted-mode flow on loopback HTTPS. Its temporary untrusted certificate is accepted by Playwright, so this does not validate provider TLS. A passing scan is not a security certification. The current direction is to keep the app local; it is not deployed or ready for production. Edge rate limiting, provider TLS/reverse-proxy configuration, hosted capacity evidence, staging, rollback verification, and independent security review remain open gates if hosting is reconsidered. Do not expose the container publicly or use real student/competition files. See [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).

## AI configuration (optional)

AI explanations are disabled unless all three server-side environment variables are set:

- `NOTEBOOK_PREFLIGHT_AI_ENDPOINT` — HTTPS OpenAI-compatible chat-completions endpoint; HTTP is allowed only for a loopback provider.
- `NOTEBOOK_PREFLIGHT_AI_MODEL` — provider model identifier.
- `NOTEBOOK_PREFLIGHT_AI_API_KEY` — secret kept in the API process environment. Never put it in frontend code or commit it.

When a provider is configured, the UI presents an unchecked per-review opt-in. A request is made only after that opt-in and only when there are existing heuristic findings. The provider receives up to five finding labels, limitations, allowed citation IDs, and short pattern-redacted source excerpts. It does not receive notebook outputs, the selected CSV, CSV rows, or the whole notebook. AI does not change check statuses. The backend applies a best-effort phrase filter to explanations; it cannot guarantee every provider response avoids a definitive-sounding claim. Treat AI text as untrusted and non-authoritative. Provider configuration enables an external transfer, so keep AI off unless that transfer is intended. Do not use real student or competition files for this synthetic MVP.

To verify a configured real provider, run the explicit synthetic-only smoke check from the project root:

```powershell
python tools/validation/check_ai_integration.py --send-synthetic-fixture
```

This sends only eligible, redacted heuristic excerpts from bundled case `SYN-019` to the provider configured in the API process environment. The command's explicit flag is required before it can send anything. It prints `PASS` only if the provider returns a usable explanation with allowed citations; it prints `SKIP` if no complete provider configuration exists. Do not claim a real provider works unless this check prints `PASS`. Redaction is pattern-based and can miss sensitive text; the fixture is synthetic.

## Privacy and security boundaries

- Bind the API to `127.0.0.1`; do not expose it on a LAN or public interface.
- Files are held in request/session memory. The app has no database, accounts, analytics, or server-side file store. Reports may contain filenames, finding evidence and IDs, coach notes, and optional AI explanations. HTML escaping protects markup; it does not remove sensitive text. Reports are saved only when requested, and their location and retention are controlled by the browser and operating system; the app has no report-deletion control.
- Notebook cells, shell commands, and embedded HTML/JavaScript are never executed or rendered as active content. Source is handled as text.
- Files are bounded to 2 MB each, notebooks to 500 cells, review requests to 8 MB, and CSV submissions to 10,000 data records. The CSV header does not count; blank records do. A larger CSV is rejected with HTTP 413 before findings are returned.
- Selected credential patterns are redacted in finding evidence. This is incomplete and does not generally redact filenames, IDs, coach notes, or AI text; do not use sensitive files.
- No external service receives file content by default. AI is the explicit, optional exception described above.

The app is a review aid with a synthetic-only profile. “No issue found by this check” applies only to the supplied evidence. It does not prove a notebook is safe, compliant with competition rules, leak-free, or guaranteed to run. There is no customer validation or production deployment. Competition rules and sharing rights differ; use the synthetic cases and do not submit active competition material.

## Checks

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

From `frontend/`:

```powershell
npm test
npm run build
npx playwright install chromium
npm run test:e2e
```

Tests cover exact checks, the 10,000-record CSV boundary and blank-record behavior, explicit CSV parser errors, missing evidence, synthetic fixture expectations, local and hosted API boundaries, invite-token validation, no-execution behavior, AI opt-in and smoke-check guard, report escaping, and UI error states. The Playwright Chromium suite tests the local synthetic `SYN-019` workflow and a loopback HTTPS hosted-mode workflow, including no/invalid invite rejection, valid invite review, coach disposition/note, and actual JSON/HTML downloads. It checks for external requests and browser errors and runs nine axe scans across local desktop/mobile and hosted screens. The temporary self-signed certificate is ignored for this test; provider TLS, manual screen-reader review, user validation, and full cross-browser coverage remain unverified. See [`QUALITY_TEST_PLAN.md`](QUALITY_TEST_PLAN.md) and [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).

## Project documents

- [`PRODUCT_REQUIREMENTS.md`](PRODUCT_REQUIREMENTS.md) — product hypothesis and scope.
- [`CUSTOMER_DISCOVERY.md`](CUSTOMER_DISCOVERY.md) — skipped-interview choice and evidence boundaries.
- [`research/public-evidence-register.md`](research/public-evidence-register.md) — dated public evidence and unknowns.
- [`benchmarks/synthetic-v2/README.md`](benchmarks/synthetic-v2/README.md) — synthetic corpus and split limits.
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — implemented local-first architecture and data flow.
- [`SECURITY_PRIVACY.md`](SECURITY_PRIVACY.md) — privacy, competition, and security constraints.
- [`QUALITY_TEST_PLAN.md`](QUALITY_TEST_PLAN.md) — checks and technical quality gates.
- [`PROJECT_ASSESSMENT.md`](PROJECT_ASSESSMENT.md) — as-built feature status, test evidence, gaps, and project risks.
- [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md) — hosted-mode implementation status and remaining production gates.
- [`HOSTING_DECISION.md`](HOSTING_DECISION.md) — researched staging-provider recommendation and approval boundary.
- [`RELEASE_NOTES.md`](RELEASE_NOTES.md) — draft positioning and release limits for the invite-only synthetic demo.
- [`OPERATIONS_RUNBOOK.md`](OPERATIONS_RUNBOOK.md) — provider-neutral staging, invite, incident, and rollback procedures; not yet exercised.
- [`PORTFOLIO.md`](PORTFOLIO.md) — portfolio case study, demo script, and interview-ready technical explanations.
