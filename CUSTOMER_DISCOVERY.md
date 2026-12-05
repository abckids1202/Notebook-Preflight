# Evidence-Led Validation

**Current path:** public-source research and synthetic technical validation.  
**Interviews/outreach:** skipped by founder preference.  
**Customer demand, coach usage, and willingness to pay:** unvalidated.

## Current work status — 5 December 2026

- Public-source research is recorded in the evidence register. It supports the existence of some competition settings and adjacent tools; it does not establish coach pain, workflow fit, buyer authority, or demand.
- The deterministic synthetic-v2 baseline matched expected status, finding code, and evidence pointers for 28/28 authored cases. Because the checker, cases, and expectations were prepared in the same work session, this is not an independent accuracy result.
- Independent evaluation is pending an independent technical reviewer. A handoff brief is provided at [`benchmarks/synthetic-v2/INDEPENDENT_REVIEW_BRIEF.md`](benchmarks/synthetic-v2/INDEPENDENT_REVIEW_BRIEF.md). No reviewer has been selected or contacted.
- The AI comparison protocol is prepared but has not been run. This chat has seen the expected outcomes, so it is not a valid context for blinded scoring. No provider call has been made.
- The current decision is to pause an event-specific prototype while keeping the synthetic checker as a technical experiment.

These are status labels, not customer evidence. There is no customer validation in this project record.

## Purpose

Assess whether a narrow set of notebook/submission checks can be evaluated against explicit requirements using synthetic inputs. Public competition pages establish context and may supply documented requirements; they cannot establish demand. Synthetic results establish only technical behavior on the fixtures tested.

## In scope

1. Maintain a dated public evidence register. Label claims verified fact, reasonable inference, or unknown.
2. Review official competition and platform documentation for explicit workflow, file, output, runtime, internet, and data-use rules.
3. Compare the deterministic baseline with narrowly bounded, manually evaluated AI assistance using public sources and synthetic cases only.
4. Evaluate the synthetic-v2 benchmark with prewritten expected outcomes, held-out templates, per-check error counts, evidence accuracy, and abstention behavior.
5. Record a bounded technical decision. “Proceed” means only another technical experiment; it does not mean the product is customer-validated.

## Not in scope

- Interviews, surveys, outreach, prospecting, or contact with real people. This is skipped by founder preference and is not a future phase in this roadmap.
- Real student data, competition notebooks, active-event code, credentials, private datasets, or personal data.
- Notebook execution, notebook upload, model/API integration, product launch, or deployment.
- Claims that coaches need, use, or will pay for the product.

## Evidence rules

- A public competition page supports the existence of an event, not the presence of a coach-facing notebook problem.
- Pricing for an unrelated platform or competition entry is not willingness-to-pay evidence for Notebook Preflight.
- Every source claim includes a URL, date, label, and limitation in [`research/public-evidence-register.md`](research/public-evidence-register.md).
- Every synthetic case is identified as `SYN-###` and must remain separate from public source material and any future customer evidence.
- The final memo must state: **“Technical feasibility assessed on synthetic fixtures; customer demand not validated.”** Qualify that statement as fixture-conformance only until an independent benchmark is completed; do not generalize its result.

## Superseded materials

[`discovery/INTERVIEW_GUIDE.md`](discovery/INTERVIEW_GUIDE.md), [`discovery/OUTREACH_DRAFTS.md`](discovery/OUTREACH_DRAFTS.md), the old tracker, prospect shortlist, and `P01`–`P08` placeholder notes are archived or marked inactive. They are not instructions to contact anyone and contain no completed interview evidence.
