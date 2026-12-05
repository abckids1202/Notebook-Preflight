# AI-First Validation Decision Memo

**Decision date:** 5 December 2026.
**Decision:** Pause an event-specific product prototype and all real-data or production work; retain the small offline synthetic checker as a technical experiment.
**Customer interviews:** Skipped by founder preference; 0 recorded.  
**Customer demand, coach usage, and willingness to pay:** **Unvalidated.**

## Evidence summary

- **Verified fact:** Indonesia’s Ministry documents EKKA activity in the 2026 LKS/OSN Dikmen setting and reports 2,317 EKKA registrants from 37 provinces. See the [16 June announcement](https://www.kemendikdasmen.go.id/siaran-pers/15604-kemendikdasmen-hadirkan-ekshibisi-kompetisi-kecerdasan-artificial-pada-lks-dan-osn-dikmen-2026) and [16 September release](https://www.kemendikdasmen.go.id/siaran-pers/16165-osn-dikmen-2026-resmi-dibuka-dorong-pengembangan-talenta-sains-berkelanjutan).
- **Verified fact:** the [official EKKA guide](https://pusatprestasinasional.kemendikdasmen.go.id/uploads/lampiran/Panduan%20Eksebisi%20AI%20OSN%202026..pdf) describes a secondary-school AI exhibition. Whether it requires notebook submissions or a coach review flow is **unknown** from reviewed sources.
- **Verified fact:** DIGION’s [2026 Data Analytics Competition page](https://digion.id/competition/data-analytics) describes a high-school analytics event and lists a team entry fee. That fee is not willingness-to-pay evidence for Notebook Preflight.
- **Verified fact:** Kaggle provides clean “Save & Run All” notebook runs and competition-specific submission requirements. [nbQA](https://nbqa.readthedocs.io/en/latest/), [nbmake](https://github.com/treebeardtech/nbmake), and [nbval](https://nbval.readthedocs.io/en/latest/) provide adjacent notebook linting or execution/output-testing capabilities. The direct-product search was not exhaustive; no uniqueness claim is made.
- **No customer evidence:** no outreach, interviews, pilots, buyer conversations, or product purchase behavior were collected. Public activity only supports a possible setting.

Full claims, dates, classifications, and limitations are in [`research/public-evidence-register.md`](../research/public-evidence-register.md).

## Deterministic synthetic results

The offline harness evaluated all 28 authored `synthetic-v2` cases. Status, finding code, and evidence pointer matched the prewritten expectation on **28/28 cases**. The 8 reserved cases also matched, but this is **not a blind or independent holdout**: the case definitions and checker were authored in the same work session. Treat the outcome as a fixture-conformance smoke result, not an accuracy estimate. An independent technical reviewer has not been selected or contacted; no independent benchmark result exists. The handoff brief specifies the conditions required before a later result may be called independent.

Per-check sample sizes are too small for general performance claims; most checks have one or no reserved cases, so precision/recall are not estimable. The report is [`benchmarks/synthetic-v2/results/deterministic-baseline.md`](../benchmarks/synthetic-v2/results/deterministic-baseline.md), with machine-readable details in the adjacent JSON. No notebook was executed.

## AI comparison

**Not run.** The comparison protocol and structured prompt are in [`benchmarks/synthetic-v2/AI_EVALUATION_PROTOCOL.md`](../benchmarks/synthetic-v2/AI_EVALUATION_PROTOCOL.md). This chat has already seen the expected outcomes, so it is not a clean context for scoring held-out examples. Run only in a fresh, already-authorized chat using public sources and synthetic fixtures; otherwise leave the result unassessed. AI must not issue compliance, safety, execution, or no-leakage verdicts.

## Decision and limits

The baseline shows that a small local checker can match the expected results for these deliberately authored synthetic cases. It does not show that the checks fit a real competition workflow, that the official target events require notebooks, or that a coach would use or pay for them.

**Decision:** Pause an event-specific prototype until an authoritative source documents a relevant notebook/submission requirement and the synthetic checker receives an independent technical evaluation. Keep production and real-data work gated on both demand evidence and qualified privacy/security review. Interviews and outreach remain skipped by founder preference, so demand, repeat use, buyer authority, and willingness to pay remain unvalidated. Any later technical prototype decision would still leave customer demand unvalidated.

**Required statement:** “Technical feasibility assessed on synthetic fixtures; customer demand not validated.” Here, “assessed” refers only to the authored synthetic cases and their conformance run, not independent accuracy, general performance, or event fit. The AI comparison remains unrun, and no real AI provider was contacted.
