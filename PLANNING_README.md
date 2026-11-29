# Notebook Preflight — Project Plan

> Local synthetic MVP and evidence-planning workspace. The MVP demonstrates a single-profile review workflow; it is not validated with real users or competition submissions.

## Current phase

The founder has chosen a public-source and synthetic-benchmark validation path. **Interviews and outreach are skipped by founder preference.** There are no interview or pilot records. Demand, coach usage, and willingness to pay remain **unvalidated**.

Delivered: a dated public evidence register, 28 synthetic-v2 cases, an offline benchmark evaluator, a baseline report, a manual AI comparison protocol, and a local React/FastAPI MVP. Automated checks cover all 28 fixture expectations. The corpus holdout is not blind or an independent accuracy estimate. The AI evaluation protocol remains unassessed; optional in-app AI is disabled unless configured and opted into. No notebook was executed, and no real student/competition content was used.

## Product hypothesis

Notebook Preflight may help an AI/ML coach review a notebook and submission against explicit requirements. Competition activity supports a possible setting; it does not show that coaches experience this problem or would use or pay for a product.

## Implemented MVP boundaries

- Local-first UI/API processing. Deterministic mode makes no external content request; optional AI can send only consented, redacted heuristic excerpts.
- Notebook files are untrusted data and are never executed.
- Exact checks apply only when expected values and authoritative rules are supplied.
- Static install, internet, package, runtime, and leakage patterns remain coach-review signals.
- No compliance, safety, clean-execution, score, or leak-free guarantee. Demand remains unvalidated.

## Planning pack

- `PRODUCT_REQUIREMENTS.md` — hypotheses and proposed product requirements.
- `CUSTOMER_DISCOVERY.md` — current evidence-led validation scope; interview path marked skipped.
- `WORKFLOW.md` — proposed coach workflow.
- `ARCHITECTURE.md` — implemented local-first architecture and data flow.
- `SECURITY_PRIVACY.md` — privacy, competition, and launch constraints.
- `QUALITY_TEST_PLAN.md` — synthetic evaluation protocol.
- `ROADMAP.md` — stage status and gates.
- `PROJECT_ASSESSMENT.md` — current as-built assessment, verification results, and known gaps.
- `PORTFOLIO.md` — truthful portfolio case study and demo/interview explanations.
- `CODING_AGENT_PROMPT.md` — project-specific agent constraints.

## Current evidence

See [`research/public-evidence-register.md`](research/public-evidence-register.md) for dated public sources, evidence labels, alternatives, and limits. See [`benchmarks/synthetic-v2/README.md`](benchmarks/synthetic-v2/README.md) for the synthetic corpus. Technical results on synthetic fixtures cannot establish customer demand.
