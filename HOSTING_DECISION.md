# Hosting Candidate for a Hosted Synthetic Demo

**Decision status:** Render is the provisional staging candidate; it is not approved for account creation, spending, or deployment.
**Research checked:** 14 December 2026.
**Release target:** Public static shell and health probes; invite-protected synthetic review APIs. No real files.

## Current direction

The repository remains a local MVP. The owner has requested preparation for a possible hosted demo and selected a reviewed monthly allowance with billing alerts and adult manual shutdown if spending rises. This is not a hard spending cap. No adult-owner terms review, account, spend allowance, provider configuration, or deployment approval is recorded. Do not create a billable resource or expose a public service until those gates pass.

## Provisional provider and access model

Use a Render Web Service built from the reviewed Dockerfile in the Singapore region as the first staging candidate. Start with the paid `0.5c-512mb` plan, currently listed at $7/month. The Hobby workspace includes 5 GB outbound bandwidth and currently lists $0.15/GB beyond that. Taxes, currency conversion, workspace/build costs, and usage may change the bill. The plan is not a capacity claim; if the documented load target fails, keep staging blocked and obtain renewed approval before considering a larger plan. [Web services and Docker](https://render.com/docs/web-services), [regions](https://render.com/docs/regions), [pricing](https://render.com/pricing), [outbound bandwidth](https://render.com/docs/outbound-bandwidth).

Render documents a default `PORT=10000`, managed TLS, and public web-service URLs. The container now reads `PORT` and defaults to 10000. The static app and `/api/health` and `/api/ready` are public; profile, fixture, and review APIs remain invite-protected. Confirm provider proxy behavior, edge abuse/rate controls, logs, and retention in staging; managed TLS alone does not establish those controls. [Web services](https://render.com/docs/web-services), [health checks](https://render.com/docs/health-checks), [logging](https://render.com/docs/logging).

## Required before account or deployment

- The adult account owner reviews current terms, account eligibility, privacy and data location, logs and retention, and incident obligations. The founder is a minor; this note does not interpret legal requirements. [Render terms](https://render.com/terms).
- The adult owner records approval of the $7/month base estimate, expected taxes and usage, and a monthly operating allowance. Configure alerts at 50%, 80%, and 100% of that allowance where available. The adult owner checks actual usage and disables the service at the allowance. Render’s documented pipeline spend limit is not a hard cap on service compute and bandwidth; alerts and manual shutdown cannot guarantee a maximum bill. If this residual risk is unacceptable, do not host on this candidate. [Pricing](https://render.com/pricing), [billing FAQ](https://render.com/docs/faq), [build pipeline](https://render.com/docs/build-pipeline).
- Verify that an edge abuse/rate limit can be enforced. If Render cannot provide a suitable control, keep the service private/undeployed until an approved edge control or a separately reviewed application-level limit is implemented.
- Confirm trusted proxy, host/origin, HTTPS, secret-management, logging, and content-free monitoring behavior before any invite is issued.
- Keep one instance, no database or persistent disk, no hosted AI provider, and no automatic deployment until the release gates are complete.

## Scope and release effect

This recommendation covers only a hosted synthetic demo. Hosted review continues to accept exact bundled synthetic fixtures only; notebooks are never executed, real student or competition materials are prohibited, and no compliance, safety, execution, or no-leakage guarantee is made. It does not authorize account creation, spending, public deployment, invite distribution, real-file handling, or a production launch. Continue using the local demo until all gates have written evidence and the adult owner approves the specific release.
