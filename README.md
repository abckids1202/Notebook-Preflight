# Notebook Preflight

Notebook Preflight is a local-first MVP for reviewing a notebook and supplied output against a **fictional synthetic practice profile**. It demonstrates technical feasibility and a coach review workflow. It does not validate customer demand, willingness to pay, or competition performance, and it has no production deployment.

**Customer interviews and outreach were skipped by founder preference. Demand, usage, and willingness to pay remain unvalidated.** The included cases are synthetic test scenarios, never prospects or customer evidence.

## What works

- React interface and FastAPI service for one default synthetic profile plus fixture-specific synthetic variants.
- The default **Synthetic fixture demo** uses only bundled `SYN-###` cases and has no file picker.
- A separate **Local synthetic files** mode accepts one `.ipynb` and an optional `.csv` after an explicit synthetic-only confirmation. This acknowledgement cannot inspect or guarantee file contents; do not use real student, personal, licensed, or active competition material.
- Parse basic notebook v4 structure without executing cells.
- Check expected file inventory, output filename, exact CSV columns, row count, and IDs where the profile supplies those values.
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
npm install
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

Open `http://127.0.0.1:5173`. Stay in **Synthetic fixture demo**, choose a `SYN-###` case under **Synthetic example**, and select **Load fixture** to begin. This is the recommended portfolio walkthrough and does not render local-file controls. The separate local-file mode is for synthetic files only and requires an acknowledgement. The API intentionally accepts loopback requests only. For a built local bundle, run `npm run build` from `frontend/`, then start the API; FastAPI serves `frontend/dist` at `http://127.0.0.1:8000`.

## AI configuration (optional)

AI explanations are disabled unless all three server-side environment variables are set:

- `NOTEBOOK_PREFLIGHT_AI_ENDPOINT` — HTTPS OpenAI-compatible chat-completions endpoint; HTTP is allowed only for a loopback provider.
- `NOTEBOOK_PREFLIGHT_AI_MODEL` — provider model identifier.
- `NOTEBOOK_PREFLIGHT_AI_API_KEY` — secret kept in the API process environment. Never put it in frontend code or commit it.

When a provider is configured, the UI presents an unchecked per-review opt-in. A request is made only after that opt-in and only when there are existing heuristic findings. The provider receives up to five finding labels, limitations, allowed citation IDs, and short redacted source excerpts. It does not receive notebook outputs, the selected CSV, CSV rows, or the whole notebook. Static checks remain authoritative for exact values; AI cannot change check statuses or issue compliance, safety, execution-success, or no-leakage verdicts. Provider configuration enables an external transfer, so keep AI off unless that transfer is intended. Do not use real student or competition files for this synthetic MVP.

To verify a configured real provider, run the explicit synthetic-only smoke check from the project root:

```powershell
python tools/validation/check_ai_integration.py --send-synthetic-fixture
```

This sends only eligible, redacted heuristic excerpts from bundled case `SYN-019` to the provider configured in the API process environment. The command's explicit flag is required before it can send anything. It prints `PASS` only if the provider returns a usable explanation with allowed citations; it prints `SKIP` if no complete provider configuration exists. Do not claim a real provider works unless this check prints `PASS`. Redaction is pattern-based and can miss sensitive text; the fixture is synthetic.

## Privacy and security boundaries

- Bind the API to `127.0.0.1`; do not expose it on a LAN or public interface.
- Files are held in request/session memory. The app has no database, accounts, analytics, or server-side file store. A report is saved only if the user explicitly downloads it.
- Notebook cells, shell commands, and embedded HTML/JavaScript are never executed or rendered as active content. Source is handled as text.
- Files are bounded to 2 MB each, notebooks to 500 cells, and review requests to 8 MB.
- Suspected credentials are redacted in findings. Pattern matching can miss secrets; do not use sensitive files.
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
```

Tests cover exact checks, missing evidence, synthetic fixture expectations, local API boundaries, no-execution behavior, AI opt-in and smoke-check guard, report escaping, and the UI flow. A local browser walkthrough exercised fixture load, review, findings, coach dispositions, and export controls; the UI test asserts the generated JSON/HTML and coach decision. The in-app browser did not confirm saved downloads; automated UI tests use jsdom. See [`QUALITY_TEST_PLAN.md`](QUALITY_TEST_PLAN.md) for limitations and later security review items.

## Project documents

- [`PRODUCT_REQUIREMENTS.md`](PRODUCT_REQUIREMENTS.md) — product hypothesis and scope.
- [`CUSTOMER_DISCOVERY.md`](CUSTOMER_DISCOVERY.md) — skipped-interview choice and evidence boundaries.
- [`research/public-evidence-register.md`](research/public-evidence-register.md) — dated public evidence and unknowns.
- [`benchmarks/synthetic-v2/README.md`](benchmarks/synthetic-v2/README.md) — synthetic corpus and split limits.
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — implemented local-first architecture and data flow.
- [`SECURITY_PRIVACY.md`](SECURITY_PRIVACY.md) — privacy, competition, and security constraints.
- [`QUALITY_TEST_PLAN.md`](QUALITY_TEST_PLAN.md) — checks and technical quality gates.
- [`PROJECT_ASSESSMENT.md`](PROJECT_ASSESSMENT.md) — as-built feature status, test evidence, gaps, and project risks.
- [`PORTFOLIO.md`](PORTFOLIO.md) — portfolio case study, demo script, and interview-ready technical explanations.
