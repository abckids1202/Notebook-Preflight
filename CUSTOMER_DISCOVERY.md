# Evidence-Led Validation

**Current path:** public-source research and synthetic technical validation.  
**Interviews/outreach:** skipped by founder preference.  
**Customer demand, coach usage, and willingness to pay:** unvalidated.

## Purpose

Assess whether a narrow set of notebook/submission checks can be evaluated against explicit requirements using synthetic inputs. Public competition pages establish context and may supply documented requirements; they cannot establish demand. Synthetic results establish only technical behavior on the fixtures tested.

## In scope

1. Maintain a dated public evidence register. Label claims verified fact, reasonable inference, or unknown.
2. Review official competition and platform documentation for explicit workflow, file, output, runtime, internet, and data-use rules.
3. Compare the deterministic baseline with narrowly bounded, manually evaluated AI assistance using public sources and synthetic cases only.
4. Evaluate the synthetic-v2 benchmark with prewritten expected outcomes, held-out templates, per-check error counts, evidence accuracy, and abstention behavior.
5. Record a bounded technical decision. “Proceed” means only another technical experiment; it does not mean the product is customer-validated.

## Not in scope

- Interviews, surveys, outreach, prospecting, or contact with real people.
- Real student data, competition notebooks, active-event code, credentials, private datasets, or personal data.
- Notebook execution, notebook upload, model/API integration, product launch, or deployment.
- Claims that coaches need, use, or will pay for the product.

## Evidence rules

- A public competition page supports the existence of an event, not the presence of a coach-facing notebook problem.
- Pricing for an unrelated platform or competition entry is not willingness-to-pay evidence for Notebook Preflight.
- Every source claim includes a URL, date, label, and limitation in [`research/public-evidence-register.md`](research/public-evidence-register.md).
- Every synthetic case is identified as `SYN-###` and must remain separate from public source material and any future customer evidence.
- The final memo must state: **“technical feasibility assessed; customer demand not validated”** if the benchmark has been evaluated. Until evaluation is run, technical feasibility is **pending**.

## Superseded materials

[`discovery/INTERVIEW_GUIDE.md`](discovery/INTERVIEW_GUIDE.md), [`discovery/OUTREACH_DRAFTS.md`](discovery/OUTREACH_DRAFTS.md), the old tracker, prospect shortlist, and `P01`–`P08` placeholder notes are archived or marked inactive. They are not instructions to contact anyone and contain no completed interview evidence.
