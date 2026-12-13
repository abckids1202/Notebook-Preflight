# Deployment Readiness

**Status reviewed:** 13 December 2026
**Decision:** Keep the verified demo local for now, as directed on 13 December 2026. The proposed invite-only hosted synthetic-demo release and any real-file production use are not ready. A provider-neutral hosted foundation exists, but provider selection, spend approval, staging, scale, accessibility, rollback, and independent-review gates remain open. A source-backed competition profile is not required for a synthetic-only demo; it is a gate for any future real-file/event-specific release.

## Implemented foundations

- Local mode remains the default and stays loopback-only.
- Hosted mode fails to start without an HTTPS public origin, an allowed-host list, and a signing key of at least 32 bytes.
- Hosted profile, fixture-catalog, fixture-file, and review API requests require an HMAC-signed bearer invite with a maximum 24-hour lifetime. The front end reads the invite from the URL fragment, moves it to session storage, and sends it only on protected API requests. Health and readiness remain public for platform probes; static HTML/JavaScript is served publicly, but the hosted review workflow shows an invite-required state and its protected API data is unavailable without a valid link.
- Hosted review accepts only the exact bundled synthetic fixture contents. It disables AI and arbitrary local-file review. The profile endpoint reports `official_profile_ready: false`.
- Request bodies are bounded; review concurrency is capped per worker; responses include security headers, and API responses are marked no-store.
- A non-root, multi-stage Dockerfile with an Alpine Python runtime, container health check, and readiness endpoint is present. The runtime image upgrades available base OS packages during build and removes pip tooling after installing runtime dependencies. Readiness fails if bundled fixture files are missing or outside the corpus.
- Latest GitHub Actions run [#17 for commit `d1949294da69aadf844ed311c889c140b9732012`](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49116016901) passed the backend, frontend, secrets, and container jobs. These scoped scans do not certify the image as vulnerability-free or the service as secure.
- The UI uses same-origin API paths in builds and a Vite proxy for local development. The current colors and simplified layout are preserved.

## Open production gates

1. **Future real-file profile:** before any real-file/event-specific release, select one competition or assessment only when its official source establishes relevant notebook/submission requirements. Record the source, cited clauses, review date, uncertainty, and permission to process relevant artifacts. This profile is not needed for the synthetic-only demo.
2. **Hosting and network boundary:** select and approve a provider and region. Configure TLS termination, trusted proxy behavior, host/origin policy, edge-level abuse and rate limits, secret management, and a deployment path. The current container does not configure any cloud provider.
3. **Capacity and reliability:** create a workload model using the declared maximum file, cell, row, and request sizes. Set the initial concurrency cap from that model, then test at twice the declared peak for 30 minutes. Require p95 review latency under 5 seconds at the supported limit, under 10 seconds at 2× load, fewer than 1% unexpected server errors, and at least 30% memory headroom. Report the test environment and measured limits; do not claim unbounded scale.
4. **Security and privacy review:** complete dependency and image scans, secret scanning, API and browser security tests, and an independent professional review. Resolve all critical and high findings before real-file access. Verify that no notebook, CSV, report, invite, or note content enters logs, analytics, crash reports, persistent storage, or backups. Document the residual risks of bearer links, in-memory processing, provider logs, and TLS termination.
5. **Feature and usability verification:** validate the complete browser workflow against the source-backed profile, including malformed and oversized inputs, exact checks, abstentions, coach dispositions, and both report exports. Complete keyboard, responsive, screen-reader, and contrast review with no blocking issues. Since interviews and usability research remain skipped, label this as internal accessibility/usability review, not user validation.
6. **Operations:** add deploy/rollback instructions, configuration validation, health/readiness behavior, content-free monitoring, alert thresholds, incident response, retention statements, and a release checklist. Test failure and rollback in staging before any controlled production release.

The provider-neutral procedures are drafted in [`OPERATIONS_RUNBOOK.md`](OPERATIONS_RUNBOOK.md). A researched staging candidate is recorded in [`HOSTING_DECISION.md`](HOSTING_DECISION.md), but it is not selected or approved; the current direction is to keep the app local. These procedures are not provider configuration and have not been exercised. Reconsider hosting only if the owner later changes that direction and obtains provider, account, and spend approval; the hosted release still requires the documented staging, monitoring, and rollback evidence.

## API and access behavior

The existing review endpoint remains the processing interface. In hosted mode `/api/profile`, `/api/fixtures`, `/api/fixtures/{case_id}`, and `/api/review` require `Authorization: Bearer <invite>`. Review accepts only a bundled fixture whose notebook, output, profile, and file inventory exactly match the server copy. `/api/health` and `/api/ready` remain public for platform probes. Neither endpoint reports an official profile as ready.

Invite links are bearer credentials and can be replayed until expiry. There is no per-link revocation registry; rotating the signing key invalidates all outstanding invites. The in-process concurrency limit is per worker and is not a substitute for provider-level rate limiting or a tested multi-instance capacity policy.

## Verification record

- Python suite on commit `d1949294da69aadf844ed311c889c140b9732012`: 42 passed, with one Starlette/AnyIO deprecation warning.
- Frontend suite: 15 passed across 3 files.
- Vite production build: passed.
- Local browser walkthrough: `SYN-019` review, coach dismissal and note, and JSON/HTML exports verified; no browser console warnings or errors were observed.
- Local keyboard and contrast spot-check (13 December 2026): selected and loaded `SYN-019`, navigated a coach decision and note with the keyboard, and visually checked the fixture picker focus indicator. Contrast calculation found the former turquoise focus ring at 2.13:1 against the page paper; focus indicators now use the existing dark border color, which measures 11.86:1 against paper and 13.66:1 against the fixture input. This is a targeted fix and spot-check, not a complete WCAG, screen-reader, responsive, or user-usability audit.
- Results and export stage changes now move keyboard focus to the new section heading, and the findings form is no longer a live region; the concise completion notice remains announced. The frontend interaction test covers the focus handoff. This improves screen-reader navigation but is not a complete screen-reader audit.
- Exploratory local throughput baseline (13 December 2026): one loopback Uvicorn worker reviewed only bundled synthetic `SYN-001`, with AI off. At 4 concurrent reviews, all 48 requests returned 200 (p50 19.20 ms, p95 25.53 ms, max 28.75 ms). At 8 concurrent reviews, all 96 returned 200 (p50 39.84 ms, p95 51.23 ms, max 52.18 ms). Every response reported `notebook_executed: false`. This short local run is not the required 30-minute staging workload, does not establish container memory headroom, and must not be used to claim hosted capacity.
- Larger-input local baseline (13 December 2026): eight synthetic reviews, sent in two waves of four to one loopback Uvicorn worker, each used a 500-cell notebook (1,799,557 bytes), a 10,000-row CSV (180,014 bytes), and an approximately 2.0 MB request body. All eight returned 200; each reported `notebook_executed: false`. Observed p50 was 938.38 ms, nearest-rank p95 988.96 ms, and max 988.96 ms. The eight-request sample is too small for a reliable tail-latency estimate; this is exploratory local evidence, not the required 30-minute staging test or a memory-headroom measurement.
- Reproducible load-runner smoke check (13 December 2026): `tools/validation/run_synthetic_load.py --concurrency 1 --duration-seconds 5 --requests-per-second 4` against loopback sent 20 bundled `SYN-001` requests; all returned 200, with zero invalid results, zero transport/response errors, and every review reporting `notebook_executed: false` (p50 4.26 ms, p95 4.81 ms, max 4.94 ms). This confirms the runner's paced local workflow only; its short duration and small fixture do not satisfy staging performance gates.
- Local hosted-mode HTTPS integration check: the static page and public health/readiness probes loaded; unauthenticated profile, fixture-catalog, individual-fixture, and review requests were rejected; a valid invite loaded protected data and reviewed `SYN-019`; `notebook_executed: false`, API no-store, modified-fixture rejection, and wrong-origin rejection were verified against a loopback server. The client trusted only the temporary test certificate; no cloud provider was involved.
- Hosted browser journey: not verified. The temporary self-signed certificate triggers a browser security interstitial; continuing past it requires a user handoff. API/UI test coverage is not equivalent to a rendered hosted browser walkthrough.
- `git diff --check`: passed for tracked changes; Git reports line-ending conversion warnings.
- `npm audit --audit-level=high`: found 0 vulnerabilities.
- `pip-audit -r requirements-dev.txt`: no known vulnerabilities after updating pytest to a fixed release.
- Gitleaks full-history and working-tree scans: passed after narrowing two historical synthetic test-literal false positives to exact fingerprints; generated ignored bytecode was excluded from the source scan.
- GitHub Actions run [#17 for source commit `d1949294da69aadf844ed311c889c140b9732012`](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49116016901): all four jobs passed after adding the aggregate load-runner rate limit. Backend tests and dependency audit, frontend tests/build/audit, secret scan, Docker build, and configured high/critical image scan passed. These are scoped checks, not an independent security certification.
- Docker build and image scan were run in GitHub Actions; Docker is unavailable locally.
- Synthetic load-runner unit tests: included in the 42-test Python suite above; local 5-second runner smoke check: passed.
- Cloud deployment, hosted 30-minute load test, independent security review, official-profile validation, and staging rollback: **not run**.

## Readiness claim

The current state is a **local MVP plus hosted synthetic-demo groundwork**, not a deployable production service. No known-bug-free or flaw-free claim is possible. Technical deployment readiness requires every open gate above to pass; customer demand and user-validated usability remain unvalidated under the current no-contact preference.
