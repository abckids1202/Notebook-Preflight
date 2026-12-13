# Security, Privacy, Competition Rules, and Launch Review

**Research checked:** 27 November 2026. This is product guidance, not legal advice. A qualified Indonesian privacy/legal professional should review any public service or real student-data processing.

**Current MVP note (2 December 2026):** interviews and outreach are skipped by founder preference; demand is unvalidated. The local MVP is implemented for synthetic technical testing only. Its deterministic mode sends no file content to an external service. A separately configured AI explanation mode is disabled by default and requires a per-review opt-in; it can send short pattern-redacted excerpts from detected heuristic findings to the configured external provider. It does not send notebook outputs or CSV rows. Redaction and response phrase filtering are best-effort, not guarantees. Reports may contain filenames, finding evidence and IDs, coach notes, and optional AI explanations; downloads are managed by the browser and operating system. Do not use sensitive or real competition content with this MVP.

The UI's default fixture-demo mode only loads bundled synthetic cases and does not render local-file controls. A separate local-file mode keeps its picker disabled until the user acknowledges that selected files are synthetic. This is not content verification; the application cannot prove a local file is synthetic. The optional real-provider check is restricted to bundled `SYN-019` and requires an explicit command-line flag.

## 1. Data inventory and default policy

Potentially sensitive inputs include notebook source, saved outputs, student names/emails in Markdown, local paths, API keys, private dataset excerpts, competition data, and coach notes. A notebook is executable code and may contain more than the author expects.

MVP behavior and defaults:

- Process files on the user’s device.
- Do not store accounts, student profiles, notebook content, or outputs in a database.
- Do not send source to analytics or logs. Do not make external requests in deterministic mode.
- If all AI provider environment variables are configured, show a separate unchecked consent control. Only after opt-in, send up to five pattern-redacted heuristic excerpts with citations and limitations; redaction is incomplete. Never send notebook outputs or CSV content.
- The UI never asks users to paste credentials. A configured AI key is held only in the API process environment; do not place it in frontend code, a notebook, or a committed file.
- Do not request private datasets or student personal data.
- Warn users to remove outputs, identifiers, and secrets before permitted review.
- Keep file contents in request/browser memory without a database or server file store. User-requested reports are created in the browser and may include filenames, source-derived finding evidence/IDs, coach-entered notes, and optional AI explanations. HTML escaping prevents active markup but does not redact sensitive text. The browser/OS controls the download location and retention; there is no in-app report deletion control.
- CSV submissions are limited to 2 MB and 10,000 data records; the header is excluded and blank records count. The API rejects the first record beyond the limit with HTTP 413 and no findings.

### Hosted synthetic-demo boundary

The provider-neutral hosted mode is a synthetic demo, not authorization to handle real files. It requires an explicit HTTPS public origin, allowed host list, and 32-byte-or-longer server signing key; it disables AI and requires a valid invite for profile and fixture-catalog reads as well as review requests. A hosted review must submit the exact contents of a bundled synthetic fixture. Only health and readiness endpoints are public for service probes. Arbitrary file review is disabled in this mode until an official profile and all release gates are completed.

Invite links are bearer credentials carried in the URL fragment, then placed in browser session storage and sent only in protected API `Authorization` headers. The hosted UI shows an invite-required state if protected profile or fixture requests fail. Links expire within 24 hours but can be replayed until expiry. There is no per-link revocation registry; rotate the signing key to invalidate all outstanding links. Do not log invite headers or tokens at the provider, proxy, application, or monitoring layer.

The API adds a per-worker in-flight review cap, but it does not implement shared distributed rate limiting. `/api/health` reports liveness and `/api/ready` checks the bundled corpus. A selected hosting provider must enforce edge-level rate and abuse limits before any public exposure. TLS termination, trusted proxy configuration, cloud secrets, monitoring, and independent security review are not configured or verified. GitHub Actions run [#22 on source commit `d8cdd34`](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119126610) passed the backend, frontend, secret-history, container, and Chromium browser jobs, including dependency and configured high/critical image scans. Its hosted-mode browser path used loopback and a temporary untrusted certificate; it does not verify provider TLS. These checks are scoped and do not certify the product as secure or ready for production. Do not treat the Dockerfile or container build as production approval.

The Gitleaks ignore file contains only two exact fingerprints for historical synthetic secret-redaction test literals in the baseline commit. The current test values are low-risk demo placeholders. Do not broaden the ignore to whole test files or rules; any new finding requires review and rotation if it is a real credential.

## 2. Threat model

| Asset | Threat | MVP control |
|---|---|---|
| Coach/student notebook | Unauthorized access, accidental upload, leaked code | Loopback-only processing, no cloud upload or content logging, synthetic-only use in this MVP |
| Optional AI excerpt | External disclosure to configured provider | Provider disabled by default; explicit per-review opt-in; up to five pattern-redacted signal excerpts; no outputs/CSV; avoid sensitive files |
| Secrets/API keys | Notebook contains credentials that appear in reports | Local warning, redact suspected values, advise revocation/rotation if exposed |
| User device | Malicious notebook exploits parser or embedded HTML/JS | Never execute; treat content as untrusted; escape rendering; size/time limits; security review |
| Student personal data | Names or identifiers copied into cells/outputs | Minimize collection, remove outputs, avoid identifiers, use parent/guardian consent where processing applies |
| Competition data/code | Rules prohibit external sharing or reuse | Check exact event rules; default to synthetic/completed/authorized material; refuse uncertain active-event input |
| Local API | Malicious website makes requests to loopback service | Loopback binding, strict origin/host checks, request protections, no exposed filesystem endpoint |
| Report | Sensitive text is shared or findings are misread as proof of compliance/no leakage | Evidence per check, clear status and limitation, no overall “safe” score; document exported fields and browser/OS-controlled downloads |

## 3. Indonesian legal and regulatory sources

### Personal data

UU 27/2022 on Personal Data Protection took effect 17 October 2022. It identifies children’s data as specific personal data. Article 25 requires special handling and parent/guardian consent for processing children’s personal data. Article 46 requires written notice within 3 x 24 hours after a personal-data protection failure. Determine whether the planned activity processes personal data and which controller/processor duties apply with qualified advice.

- Official law page: https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022
- Official PDF: https://peraturan.bpk.go.id/Download/224884/UU%20Nomor%2027%20Tahun%202022.pdf

### Child protection online

PP 17/2025 on electronic-system governance for child protection is effective from 27 March 2025. Permenkomdigi 9/2026, issued 6 March 2026 and listed as in force, implements the regulation and addresses age limits, risk assessments, verification, and protections. Whether a coach-facing tool is a service for or accessible to children, and the exact duties, requires legal review.

- PP 17/2025 official record: https://peraturan.bpk.go.id/Details/316698/pp-no-17-tahun-2025
- PP 17/2025 official text: https://www.peraturan.go.id/files/pp-no-17-tahun-2025.pdf
- Permenkomdigi 9/2026 official JDIH: https://jdih.komdigi.go.id/index.php/produk_hukum/view/id/1007/t/peraturan%2Bmenteri%2Bkomunikasi%2Bdan%2Bdigital%2Bnomor%2B9%2Btahun%2B2026

### PSE registration

Komdigi’s private electronic-system registration guidance lists criteria for PSE registration; it states that meeting one criterion can make registration mandatory. A public website/app may fall within the criteria depending on its function and business model. Confirm applicability and process before public launch. The official FAQ states registration does not carry a fee.

- Criteria: https://pse.komdigi.go.id/panduan/kriteria-pendaftaran-pse-lingkup-privat
- FAQ: https://pse.komdigi.go.id/pertanyaan-umum
- PP 71/2019 official JDIH: https://jdih.komdigi.go.id/produk_hukum/view/id/695/t/common

## 4. Competition and platform rules

Rules vary by competition. Kaggle requires participants to accept the relevant competition rules; official pages describe constraints on external data, runtime, internet access, and submission format. Current Playground rules prohibit private sharing of competition code outside a team during the competition period unless specifically permitted. Some events impose separate data-use, licensing, or winner obligations.

Do not assume that a coach can share code with a tool, or that a tool can retain it. Before accepting a notebook, confirm:

1. The exact event and rule version.
2. Whether coach review and third-party transfer are permitted.
3. Whether the notebook includes competition data or another party’s code.
4. Who owns the code and can authorize review.
5. Whether the data license allows this use.

If any answer is unclear, use synthetic or completed-event material instead.

- Kaggle competition documentation: https://www.kaggle.com/docs/competitions
- Kaggle notebook documentation: https://www.kaggle.com/docs/notebooks
- Example current rules: https://www.kaggle.com/competitions/playground-series/rules
- Kaggle terms: https://www.kaggle.com/terms
- Indonesian Copyright Law record: https://peraturan.bpk.go.id/Details/38690/uu-no-28-tahun-2014

## 5. Untrusted code and execution

The MVP must not execute notebooks. Jupyter’s security documentation explains that notebook execution is arbitrary code execution and that untrusted notebook outputs can contain active HTML/JavaScript. Parse notebooks as data, render source as escaped text, and never execute embedded cells.

If a future version executes code, require an isolated per-job environment, deny network egress by default, no credentials or host mounts, strict resource/time limits, output sanitization, ephemeral cleanup, monitoring, and a security review by an experienced professional. A basic container is not sufficient assurance.

- Jupyter security: https://jupyter-server.readthedocs.io/en/latest/operators/security.html
- Docker rootless: https://docs.docker.com/engine/security/rootless/
- Docker seccomp: https://docs.docker.com/engine/security/seccomp/
- gVisor security: https://gvisor.dev/docs/architecture_guide/intro/

## 6. Founder and operational responsibility

Because the founder is 16, involve a parent/guardian in paid pilots, contracts, provider accounts, customer commitments, and data-handling decisions. Check individual provider age and account terms. Before public launch, have an adult/qualified professional review privacy notice, terms, data retention, PSE applicability, payment arrangements, and incident response.

## 7. Current synthetic-MVP checks and later launch review

- [x] Deterministic mode makes no external content request; optional AI has explicit opt-in and is off by default.
- [x] No user content is intentionally written to logs, analytics, or a database.
- [x] File size, cell count, CSV record count, and request body size are bounded.
- [x] Malformed notebook input returns a finding instead of a pass.
- [x] Notebook HTML/JavaScript is not rendered as active content and notebook cells are not executed.
- [x] Selected suspected-secret patterns are redacted in finding evidence; pattern matching can miss secrets and does not redact every report field.
- [x] Report contents, incomplete redaction, and browser/OS-managed download retention are disclosed; this does not make real-file handling safe.
- [x] Hosted mode fails closed without host/origin/signing-key configuration, requires an invite for profile/fixture/review APIs, disables AI, and accepts only exact bundled fixtures.
- [x] Hosted API responses include no-store and security headers; request concurrency is bounded per worker.
- [x] Readiness endpoint checks that all bundled synthetic fixture inputs exist inside the corpus; Docker health check uses this endpoint.
- [x] Local Python/npm dependency audits and Gitleaks source/history scans pass; two exact historical synthetic test-literal fingerprints are excluded.
- [x] Confirm GitHub Actions secret-history and high/critical container-image scan jobs pass on the release branch (run #22, source commit `d8cdd34`).
- [ ] Configure provider-level TLS, trusted proxy handling, edge rate limits, and secret management before any hosted exposure.
- [ ] Complete load testing against a documented workload model and verify resource headroom.
- [ ] Complete independent security, privacy, and profile-source review before accepting real files.
- [ ] Before any real artifact review, confirm exact rules, sharing permission, ownership, and qualified privacy review.
- [ ] Privacy/data-flow documents match actual behavior.
- [ ] Parent/guardian and qualified professional review completed before public commercial use.
- [ ] PSE applicability checked with current Komdigi guidance.
