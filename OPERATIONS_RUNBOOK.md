# Hosted Synthetic Demo Operations Runbook

**Status:** Draft; provider-neutral and not exercised in staging.
**Scope:** Invite-only hosted demonstration using only bundled synthetic fixtures.
**Owner:** Project owner, with an adult/qualified reviewer involved in account, privacy, and incident decisions.

This runbook is a preparation aid. It does not authorize a provider account, spending, deployment, public access, or real-file processing. Fill in provider-specific values and verify every procedure in staging before sharing invite links.

## Local synthetic load check

The repository includes a bounded load runner for the bundled `SYN-001` control fixture. It sends the same synthetic review request repeatedly, keeps AI opt-in disabled, does not execute notebooks, and writes only aggregate timings and status counts to stdout. Its default target is loopback; the runner rejects redirects and never prints an invite token.

Start the local API in one terminal:

```powershell
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Run a short local smoke check in another terminal:

```powershell
python tools/validation/run_synthetic_load.py --concurrency 1 --duration-seconds 5 --requests-per-second 4
```

The runner defaults to at most 4 request starts per second and enforces an aggregate maximum of 100 per second; durations are capped at 1800 seconds and concurrency at 32 workers. Set the rate explicitly from a documented workload target before a longer run. Stop the server with Ctrl+C when done. Local results describe only the tested machine, one-process setup, and SYN-001 request size; they do not establish hosted capacity or memory headroom. Do not point this runner at a hosted service unless hosting has been separately approved, a test invite is available, and the operator explicitly supplies `--allow-hosted --confirm-synthetic-only` with `NOTEBOOK_PREFLIGHT_TEST_INVITE` set in the operator's shell environment. The hosted staging gate below remains unverified.

## Before staging

1. The adult account owner reviews provider terms, account eligibility, data location, logging/retention, and incident obligations. Record the approved monthly operating allowance, including expected taxes and usage. Configure billing alerts at 50%, 80%, and 100% of that allowance where available; the adult owner checks usage and disables the service at the allowance. This is manual cost control, not a hard provider-enforced cap. Do not proceed if that residual overage risk is unacceptable.
2. Build from the reviewed commit and record the immutable image digest. Require the GitHub Actions backend, frontend, secret-scan, and container-scan jobs to pass for that commit.
3. Configure `NOTEBOOK_PREFLIGHT_MODE=hosted`, `NOTEBOOK_PREFLIGHT_ALLOWED_HOSTS`, `NOTEBOOK_PREFLIGHT_PUBLIC_ORIGIN` with HTTPS, and a randomly generated `NOTEBOOK_PREFLIGHT_INVITE_SIGNING_KEY` of at least 32 bytes. Store the key in provider secret management; never place it in the image, browser bundle, logs, or repository.
4. Put the service behind provider-managed TLS and verify an edge abuse/rate limit. If the selected provider cannot enforce an appropriate control, keep the service undeployed until an approved edge control or separately reviewed application-level limit is available. Permit application traffic only from the trusted proxy. Do not trust forwarded host/protocol headers from arbitrary clients.
5. Disable request/response body capture, query-string capture, authorization-header capture, analytics, and crash dumps that could contain request data. Permit only content-free operational metrics such as counts, status codes, duration, memory, health, and readiness.
6. Keep the initial deployment to one worker until capacity tests establish a safe multi-worker model. The current in-process review cap is per worker and does not limit aggregate traffic across workers.

## Staging verification

Use synthetic inputs and a test invite only. Record the build digest, provider/region, configuration version (never secret values), test time, and outcome.

- Confirm `/api/health` and `/api/ready` succeed; verify readiness returns an error when a required bundled fixture is unavailable in a disposable test build.
- Complete fixture selection, review, evidence inspection, disposition/note, and JSON and HTML export in a supported desktop browser and a narrow/mobile viewport.
- Confirm unauthenticated access to the profile, fixture catalog, individual fixture files, and review endpoint is rejected. Confirm expired/malformed invites, wrong-origin/host requests, modified fixtures, and arbitrary-file review are rejected. Confirm `/api/health` and `/api/ready` stay reachable to probes, while the hosted UI shows the invite-required state and hides local-file selection. Confirm AI is disabled.
- Verify exports preserve coach disposition and limitation language, escape active markup, and do not imply compliance, safety, successful execution, or no leakage.
- Verify provider, proxy, application, monitoring, and backup systems retain no notebook, fixture request body, report, invite token, note, or authorization header. Retain only approved, content-free operational telemetry.
- Complete keyboard-only, screen-reader, contrast, responsive layout, and browser error review. Log blocking issues and fix them before continuing.
- Run the documented workload at supported peak, then at 2x for 30 minutes. Acceptance: p95 below 5 seconds at supported peak; below 10 seconds at 2x; unexpected server errors below 1%; at least 30% memory headroom. Record environment and results; do not extrapolate beyond measured capacity.
- Simulate failed readiness and a bad release. Roll back to the recorded previous image digest, confirm health/readiness and synthetic review, and measure recovery time.

Do not mark staging complete if any request content reaches logs, analytics, crash systems, persistent storage, or backups; any hosted boundary is bypassed; or any acceptance target fails.

## Invite handling

Generate a link only after staging gates pass and an owner approves its recipient and duration. Set the signing key in the operator's environment and run `python tools/deployment/create_invite.py` from the project root. The script prints a bearer link to the terminal and does not write it to disk. Share it only through an approved private channel; do not paste it into tickets, analytics, or logs. Links last at most 24 hours and can be replayed until expiry. There is no per-link revocation. Rotating the signing key invalidates all outstanding links and requires generating replacement invites.

## Incident response

For suspected exposure or a bypass of the synthetic-only boundary:

1. Restrict ingress or stop the service while preserving content-free operational timestamps and error codes.
2. Rotate the invite signing key to invalidate outstanding links; disable invite issuance until the cause is understood.
3. Do not copy potentially sensitive content into incident tickets or logs. Record only the affected build, time window, systems, and content-free indicators.
4. Ask the adult account owner and a qualified privacy/security professional to assess notification, retention, and legal duties before restoring access.
5. Fix and verify the issue in staging, review provider/proxy logging and retention, and restore access only after explicit owner approval.

This is not a complete legal incident-response policy. Before any public use, have a qualified professional adapt it to the selected provider, jurisdiction, and data involved.

## Rollback and closeout

1. Stop new traffic or disable invite access.
2. Redeploy the last known-good immutable image digest and its reviewed non-secret configuration.
3. Confirm `/api/health`, `/api/ready`, host/origin restrictions, invite validation, and one synthetic end-to-end review.
4. If rollback does not restore the known-good state, keep the service unavailable and escalate to the adult owner/provider support.
5. Record the incident and outcome without notebook, report, invite, note, or user-submitted content.

Close the staging release only after the deployment-readiness checklist is fully evidenced. Provider configuration, staging verification, load measurements, independent review, and rollback results are currently **not complete**.
