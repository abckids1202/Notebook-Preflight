# Hosting Candidate for Staging

**Decision status:** Recommendation only; no provider is selected or approved.
**Research checked:** 13 December 2026.
**Release target:** Invite-protected synthetic demo. No real files.

**Current direction:** Keep the project local for now, per founder decision on 13 December 2026. No total monthly spend cap, hosting account, or deployment has been approved. Treat the provider recommendation below as dormant research; do not create an account or stage the service under this decision.

## Recommendation

Use a Render Web Service built from the existing Dockerfile for the first staging deployment, in Render's Singapore region. Start with the paid `0.5c-512mb` compute plan listed at **$7/month**. This is a staging candidate, not a claim that 512 MB will meet the capacity target. Run the agreed workload test; if memory headroom or latency fails, keep staging blocked and request approval before upgrading to the `1c-2g` plan listed at **$25/month**.

Render documents Dockerfile-based web services, FastAPI/Python support, managed TLS, and the Singapore region. Its current compute table lists the plans and prices above. A free service is a poor fit for the demo target: it can spin down after 15 idle minutes and take about a minute to wake, and Render says free instances are not for production use. [Web services and Docker](https://render.com/docs/web-services), [regions](https://render.com/docs/regions), [compute pricing](https://render.com/pricing), [free service limits](https://render.com/docs/free).

## Required before account or deployment

- Parent/guardian reviews the provider terms and owns the account and billing because the founder is a minor. Confirm eligibility and account terms directly before sign-up; this note does not interpret them.
- Approve the provider, Singapore region, initial monthly compute cost, usage limits, and an explicit maximum spend. The listed compute price may not be the full bill; verify workspace, bandwidth, build, tax, currency, and overage terms on the account's current billing view.
- Confirm the provider can meet the project’s data-location, logging, retention, and incident requirements. Keep all traffic synthetic even if the provider passes that review.
- Confirm the service’s port forwarding. The current container listens on port 8000; Render's web-service documentation says it commonly expects port 10000 but can be configured to use a different port. Record and test the selected service port instead of assuming it.
- Configure a content-free edge rate limit and validate host/origin and proxy behavior. Managed TLS does not establish these controls by itself.

## Scope and release effect

The invite gates hosted profile, fixture-catalog, individual-fixture, and review APIs. The static UI and health/readiness probes remain public if deployed as a public web service. Only synthetic bundled fixtures are exposed, and review operations still require a valid invite. Do not place real student or competition material in this service.

This recommendation does not authorize account creation, spending, deployment, invite distribution, or real-file handling. If approval is not granted, keep the hosted service undeployed and continue using the verified local demo.
