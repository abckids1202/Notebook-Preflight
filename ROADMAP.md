# Execution Roadmap

**Planning baseline:** 29 November 2026. Ranges assume part-time work around school; they are not deadlines.

**Current path:** public-source research, synthetic technical validation, and a local synthetic MVP are delivered. Interviews and outreach are skipped by founder preference; demand, usage, and willingness to pay remain unvalidated. No contact or real-user pilot is planned. Later roadmap entries are deferred reference material and are not approved next steps.

## Phase 0 — Public-source evidence reset and research

**Goal:** Separate public facts, inferences, unknowns, and customer evidence.  
**Tasks:** Mark interviews skipped by founder preference; remove placeholder prospect rows from active tracking; research official competition/platform requirements, alternatives, and dated public business signals.  
**Deliverable:** Evidence register and corrected project status.  
**Done when:** Claims have source URLs and publication/access dates, and none is presented as demand evidence.  
**Gate:** Is there an authoritative requirement source for a target notebook workflow? If not, use a synthetic profile and keep event-specific fit unknown.

## Phase 1 — Synthetic technical validation

**Goal:** Assess deterministic-check behavior on known synthetic cases and bound any AI contribution.  
**Tasks:** Freeze a development/holdout split; add missing/ambiguous evidence cases; evaluate static exact checks without running notebooks; compare only evidence-grounded AI tasks using synthetic fixtures and public source material.  
**Deliverable:** Synthetic benchmark, per-check evaluation report, AI comparison record, and bounded decision memo.  
**Done when:** Every result has an expected outcome, evidence location, status, and limitation; demand remains labeled unvalidated.  
**Gate:** Proceed only to a technical prototype if represented held-out checks work, clean controls stay clean, and required evidence is authoritative. This does not validate customer demand.

## Phase 2 — Manual pilot

**Goal:** Test report usefulness without software.  
**Tasks:** Offer review to 3 coaches; accept up to two notebooks per coach only when authorized; manually perform the checks; deliver evidence-based reports; collect coach corrections and repeat-use intent.  
**Deliverable:** Up to six reports and a pilot summary.  
**Done when:** Reports are used to make or defer a concrete coach decision.  
**Time:** 1–2 weeks.  
**Gate:** Apply the pass/revise/stop thresholds in CUSTOMER_DISCOVERY.md.

## Phase 3 — Product specification

**Goal:** Define one supported job and check set.  
**Tasks:** Choose one event/task profile; write requirements, non-goals, acceptance criteria, profile source, data flow, and limitation language; decide whether local installation is acceptable.  
**Deliverable:** Approved PRD and profile draft.  
**Done when:** Every check has clear inputs, expected output, evidence, and limitation.  
**Time:** 2–4 days.  
**Gate:** Is there a useful product that does not require uploading or running untrusted code?

## Phase 4 — Prototype

**Goal:** Validate report and workflow comprehension.  
**Tasks:** Produce sample report and clickable/local prototype using synthetic files; observe 2–3 coaches; record confusion and missing steps.  
**Deliverable:** Prototype and usability findings.  
**Done when:** Coaches can explain what a finding means and what it does not mean.  
**Time:** About 1 week.  
**Gate:** Do users understand the scope and want to use the next version?

## Phase 5 — MVP

**Status:** Synthetic local MVP implemented 29 November 2026. Deterministic checks, coach review, and HTML/JSON export are tested against synthetic fixtures. Optional evidence-grounded AI is disabled by default and is not part of the deterministic baseline. This status does not authorize real-user data handling or a pilot.

**Goal:** Build one local-first workflow.  
**Tasks:** React UI; local FastAPI; notebook parser; one synthetic profile; deterministic output checks; cautious static signals; coach disposition; report export; no database, login, or notebook execution; optional AI explanations only after configuration and opt-in.  
**Deliverable:** Local MVP for synthetic and authorized inputs.  
**Demo acceptance:** A person can complete the synthetic flow locally. Automated checks do not establish coach usability or repeat use.  
**Time:** 2–4 weeks.  
**Gate:** Does the tool save review effort and surface trusted, actionable findings?

## Phase 6 — Quality and security

**Goal:** Verify core behavior and privacy claims.  
**Tasks:** Run synthetic gold set, edge cases, network inspection, local API security review, report wording review, deletion review, and adult developer review.  
**Deliverable:** Test results, threat-model update, known limitations.  
**Done when:** No critical/high defect remains; no path executes notebook code; files do not leave the device.  
**Time:** 1–2 weeks.  
**Gate:** Is it appropriate for an adult-supervised real pilot?

## Phase 7 — Paid pilot

**Goal:** Test actual purchasing behavior.  
**Tasks:** Offer one scoped price to three validated coaches/programs; observe use; track accepted/dismissed findings, time, repeat use, and purchase friction.  
**Deliverable:** Paid-pilot result and decision.  
**Done when:** At least one real buyer pays or secures approved purchasing, or the refusal reason is documented.  
**Time:** 2–4 weeks.  
**Gate:** Repeat, revise price/segment, or stop.

## Phase 8 — Small public launch

**Goal:** Let a limited group self-serve.  
**Tasks:** Adult/legal review; check PSE applicability; finalize privacy notice, terms, supported profiles, setup, deletion, support, and limitations; publish a small launch.  
**Deliverable:** Public product and documentation for one supported workflow.  
**Done when:** Users can install, use, understand limits, and remove data without founder hand-holding.  
**Time:** 1–2 weeks after prior gates.  
**Gate:** Expand only after repeated use and support burden are understood.

## Scope control

At the end of every phase, write a short decision: continue, revise, or stop. Do not start a later phase because the calendar says so. In particular, do not add hosted execution, multiple competitions, AI rule parsing, accounts, or billing before customer evidence supports that work.
