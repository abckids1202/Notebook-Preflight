# Controlled Synthetic Demo — Draft Release Notes

**Status:** Pre-release; not deployed or available to invitees.
**Release target:** Invite-only hosted synthetic demonstration.
**Current direction:** Keep the demo local for now. These hosted release notes remain an inactive draft until a provider, account owner, and total spend cap are explicitly approved.

## Short description

Notebook Preflight is a portfolio demonstration of how a coach could review selected notebook and submission signals before sign-off. This release target uses only bundled synthetic examples. It demonstrates exact checks, evidence-linked findings, coach dispositions, and report exports; it does not claim customer demand or real-world competition readiness.

## Planned demo capabilities

- Choose from bundled `SYN-###` examples and run deterministic checks against the fictional synthetic profile.
- Inspect exact mismatches and cautious static signals with evidence locations and limitations.
- Record a coach disposition and note for the current session.
- Export the review as JSON or print-friendly HTML.
- Access the hosted demonstration through a short-lived invite link, once staging and the required release gates are approved.

## Boundaries

- Hosted review accepts only exact bundled synthetic fixtures. It does not accept arbitrary local uploads or real student or competition material.
- AI is disabled in hosted mode. Notebook cells are never executed.
- A result applies only to the evidence and checks shown. The product cannot prove rule compliance, safety, successful execution, or absence of data leakage.
- Invite links are bearer credentials and can be replayed until expiry. They expire within 24 hours; rotating the signing key invalidates outstanding links.
- Customer interviews and outreach were skipped by founder preference. Demand, repeat use, buyer authority, willingness to pay, and user-validated usability remain unvalidated.
- This draft is not an announcement of availability. The service has not been deployed, staging has not been verified, and it is not ready for production use.

## Release gate

Do not distribute invite links until a hosting provider and cost are approved, provider-level TLS/network controls are configured, hosted browser and accessibility checks pass, workload and rollback tests pass in staging, and an independent security/privacy review is complete. Keep the demo synthetic-only unless a separate future release authorizes a source-backed profile and real-file handling.
