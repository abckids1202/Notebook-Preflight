# Notebook Preflight — Local Portfolio Demo Release Notes

**Status:** Verified local synthetic demo; not deployed or offered as a hosted service.
**Current direction:** Keep the demo local. Hosted release work is deferred until the owner changes this decision and completes the approval and readiness gates in [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).

## Short description

Notebook Preflight is a local portfolio demonstration of a coach review workflow for notebook submissions. It runs deterministic checks against a fictional synthetic profile, presents evidence-linked findings for human review, and exports JSON or HTML reports. It demonstrates technical feasibility only; customer demand, repeat use, buyer authority, and willingness to pay remain unvalidated.

## Recommended demo flow

1. Start the loopback API and Vite interface using the Windows commands in [`README.md`](README.md).
2. Stay in **Synthetic fixture demo** and load bundled case `SYN-019`.
3. Run the review. Inspect the visible network-call signal and its evidence; treat it as a coach-review finding, not proof of rule violation or safe/unsafe behavior.
4. Set a coach disposition and add a short synthetic note.
5. Download and inspect both JSON and print-friendly HTML reports. Confirm the report states that no notebook was executed and that the result does not prove compliance or absence of leakage.

The browser E2E suite automates this local workflow and a separate invite-protected hosted-mode flow on loopback HTTPS. It reads downloaded report contents and checks nine screens with axe. GitHub Actions run [#24](https://github.com/abckids1202/Notebook-Preflight/actions/runs/49119745286) passed all five jobs, including four Playwright/Chromium tests. The hosted-mode test accepts a temporary self-signed certificate and does not verify provider TLS. These are automated local checks, not user validation or a full accessibility audit.

## Included capabilities

- Bundled synthetic `SYN-###` fixtures and a fictional practice profile.
- Basic notebook JSON parsing without executing cells.
- Exact checks only for requirements represented in the supplied synthetic evidence.
- Cautious static signals with evidence locations and coach dispositions.
- In-session notes and JSON/HTML report downloads.
- Local-only browser and API workflow; default API binding is loopback.

## Boundaries

- Use the bundled synthetic fixture demo for this portfolio walkthrough. The separate local-file mode accepts files after a synthetic-only acknowledgement, but that acknowledgement cannot verify file contents; this project is not approved for real student, personal, licensed, or active competition data.
- Keep optional AI off for the demo. No live AI provider integration has been verified; provider configuration and explicit per-review opt-in would transfer eligible excerpts externally.
- Notebook cells are never executed. The product cannot prove successful execution, rule compliance, safety, or absence of leakage.
- The profile is fictional and has no official competition source. Findings are bounded review aids; a “no issue found” result applies only to checks that ran on the supplied evidence.
- Interviews and outreach were skipped by founder preference. No customer, demand, usability, or willingness-to-pay validation is claimed.
- The project is not production-ready. Hosted deployment, staging, provider configuration, independent security/privacy review, manual screen-reader review, and hosted load/rollback verification remain open.

This document describes the current local portfolio demo. It does not announce a hosted release. Revisit hosting only after an explicit direction change and completion of the approvals and gates documented in [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).
