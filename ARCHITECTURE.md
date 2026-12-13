# Notebook Preflight Architecture

**Status:** Local synthetic MVP implemented. Provider-neutral invite-protected hosted synthetic-demo mode and container groundwork are implemented but not staged or deployed. Real-user and competition-file use remain out of scope; interviews are skipped by founder preference and demand remains unvalidated.
**Principle:** Deterministic, explainable, least-data processing, and no arbitrary notebook execution. Local review binds to loopback; hosted review is limited to invite-authorized synthetic fixtures.

## 1. Architecture decision

The application consists of a React interface and a FastAPI service. Local mode binds to `127.0.0.1`; hosted mode runs in a container behind a provider-managed TLS boundary and fails closed unless the HTTPS origin, allowed hosts, and signing key are configured. Hosted profile and fixture API reads and review submissions require a signed invite; health/readiness probes remain public. Hosted reviews accept only exact bundled synthetic fixture contents and disable AI and arbitrary local-file review. Python parses notebook JSON as data and performs bounded CSV/profile checks. The fictional profile is not an official rules profile. There is no cloud account, database, telemetry, or server-side notebook execution configured.

## 2. Logical components

1. **React UI:** defaults to a built-in synthetic-fixture demo with no file picker. A separate local-file mode requires the user to acknowledge that files are synthetic before enabling selection. Both modes display findings, collect coach decisions, and download reports. The acknowledgement is not a content check; there is no in-app report preview.
2. **API:** in local mode, receives JSON over loopback; in hosted mode, receives requests from the configured public origin through a trusted deployment boundary. It enforces request and content-size limits, checks hosted invites and exact fixture equality, invokes the core library, and returns structured findings. The UI checks filename extensions; the API does not perform deep MIME sniffing.
3. **Notebook parser:** validates .ipynb structure and extracts cell source and metadata. It never executes cells.
4. **Synthetic profile/fixture loader:** reads the fictional default profile and per-case synthetic profile variations. It does not verify official rules or provide a profile editor, source refresh, or review history.
5. **Deterministic/heuristic check engine:** exact file/schema checks are separated from warnings that need human judgment.
6. **Report generator:** creates downloadable HTML or JSON output with evidence and limitations.

## 3. Data flow

1. In local mode, the user chooses a bundled `SYN-###` fixture; no local file picker is rendered. Local-file mode separately requires a synthetic-only acknowledgement before selecting one notebook and an optional CSV.
2. In hosted mode, the browser reads the signed invite from the URL fragment, moves it to session storage, and attaches it to profile, fixture-catalog, fixture-file, and review requests. The hosted UI does not offer arbitrary file selection. Health/readiness probes do not require an invite.
3. The local UI sends the selected fixture or acknowledged local-file content to a loopback-only API. The hosted UI sends only the selected server-bundled fixture to the hosted API, which compares every supplied input to its server copy before reviewing.
4. The UI restricts local-file extensions and each file to 2 MB; the API enforces request/content limits and validates notebook/CSV text through the check engine. CSV parsing stops at the first data record over the 10,000-record limit, excluding the header and counting blank records. It retains the header and bounded ID values, not a full list of CSV rows. It does not inspect a raw uploaded file's MIME type or verify that a local file is synthetic.
5. Parser extracts notebook structure; it does not import or run notebook code.
6. Rule engine performs supported checks only against provided inputs and a synthetic profile.
7. UI displays each finding and collects coach decisions.
8. UI creates a report in the browser only when the user chooses an HTML or JSON export; it does not render a report-preview screen. Reports can include filenames, finding evidence and IDs, coach notes, and optional AI explanations. HTML escaping prevents active markup, not disclosure of sensitive text; the browser and operating system control downloaded-file location and retention.
9. The app keeps no persistent file store or database. In-memory request/session data is discarded when the browser session or service process ends.

Do not log notebook source, outputs, dataset rows, secrets, or request bodies. The deterministic workflow makes no outbound content request. If the user configures AI and explicitly opts in, the provider receives up to five short pattern-redacted excerpts attached to existing heuristic findings, associated profile/rule identifiers, and limitations. It never receives notebook outputs or CSV contents. Treat the excerpt as a possible disclosure because pattern-based redaction can miss sensitive material. The response phrase filter is best-effort; it cannot guarantee that provider text will never sound like a definitive verdict.

The optional provider smoke check lives at `tools/validation/check_ai_integration.py`. It refuses to send a request without `--send-synthetic-fixture` and is restricted to bundled case `SYN-019`. A real provider is verified only when that script reports `PASS`; unit tests with a fake provider do not establish real-provider availability or behavior.

## 4. Proposed check-engine contract

This is the target result contract; the current MVP implements a narrower subset and does not provide calibrated confidence or a checker-version field.

Every check returns:

- check ID and version
- status: issue found / no issue found by this check / not checked / needs coach review
- severity and confidence with explanation
- evidence location and excerpt, redacted where sensitive
- requirement and source/profile version
- suggested next step
- limitation text

Exact deterministic checks and heuristic warnings must use separate categories and UI styling. A heuristic cannot become a blocking error without a precise, validated rule.

## 5. Profile format (future for official competition profiles)

The current MVP ships a fictional default profile and synthetic per-fixture variations only. It does not have an official event profile or a process that verifies profile sources. The format below is a proposed requirement for any future event-specific profile.

Each competition profile is curated, versioned configuration, not arbitrary natural-language interpretation. Include:

- profile ID, event/task, organizer, competition period if relevant
- official rules URL and exact cited passage or short paraphrase
- expected output filename, column names, row count/ID expectations if known
- runtime, internet, package, and data-use constraints if specified
- review date, reviewer, and uncertainty notes
- sharing restrictions and pilot eligibility notes

If a required field is unknown, mark related checks not checked. Keep profile changes in a changelog.

## 6. Security boundaries

- Local mode binds only to loopback. Hosted mode must sit behind provider-managed TLS and a trusted proxy, with host/origin restrictions and edge abuse/rate limits; those provider controls are not configured or verified.
- Restrict accepted origins and request methods; protect against cross-origin requests to local services.
- Limit each file to 2 MB, notebook cells to 500, CSV data records to 10,000 (header excluded; blank records included), and review request bodies to 8 MB. Reject an over-limit CSV with HTTP 413 before returning findings.
- Treat notebook text, Markdown, HTML outputs, and metadata as untrusted input; render as escaped text, never execute embedded HTML/JavaScript.
- The implemented path does not create temporary upload files; selected contents are held in browser/request memory and are not persisted by the application.
- Do not invoke a shell, install packages, import notebook modules, or execute notebook cells.
- Scan for selected credential patterns; redaction is incomplete and reports may still contain sensitive text.
- Make outbound network access unnecessary for core checks; optional AI is a distinct, user-approved transfer.
- Hosted mode uses a short-lived HMAC bearer invite (maximum 24 hours); links are replayable until expiry. There is no per-invite revocation registry; rotating the signing key revokes all outstanding links.
- `/api/health` and `/api/ready` are public probes. Profile, fixture catalog, individual fixture, and review APIs require a valid invite in hosted mode.

## 7. Reliability and usability

- The UI displays the synthetic profile version; it does not currently display a checker version.
- Give actionable errors for malformed/large/unsupported files.
- Keep processing progress visible for larger inputs.
- `/api/health` is liveness; `/api/ready` verifies bundled fixture readability and is used by the Docker health check. A Docker image and GitHub Actions checks/scans exist; no provider deployment, staging, load test, monitoring, or rollback has been verified.
- Do not persist file content; browser memory is cleared when the session ends, and the user controls report downloads.
- Support keyboard navigation, readable contrast, and simple Indonesian/English wording if target users need both.
- Provide a documented local setup path. Coach usability has not been tested.

## 8. Later execution option

Notebook execution is a separate product capability and a separate security project. It should not be added until customer evidence shows that platform-native clean runs are insufficient. If pursued, evaluate disposable isolated environments, no host credentials, strict network egress denial by default, CPU/RAM/disk/time limits, one workload per sandbox, output sanitization, and independent security review. Containers alone are not a guarantee. Docker documents rootless and seccomp controls; gVisor describes stronger workload isolation, with operational cost and residual risk.

Sources checked 27 November 2026:

- Docker rootless mode: https://docs.docker.com/engine/security/rootless/
- Docker seccomp: https://docs.docker.com/engine/security/seccomp/
- gVisor security introduction: https://gvisor.dev/docs/architecture_guide/intro/
- Jupyter Server security model: https://jupyter-server.readthedocs.io/en/latest/operators/security.html
