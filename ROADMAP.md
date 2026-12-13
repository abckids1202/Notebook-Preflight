# Execution Roadmap

**Status reviewed:** 5 December 2026. Ranges are not commitments or deadlines.

## Current position

Notebook Preflight is a local synthetic MVP. Its deterministic baseline matched the prewritten expectations for 28 authored synthetic cases. This is fixture-conformance evidence only; the holdout was not independently authored or blind, and it does not establish general accuracy or event fit.

A provider-neutral hosted synthetic-demo foundation now exists: invite-gated exact bundled fixtures, validated hosted settings, per-worker concurrency limits, security headers, a container build, and CI checks. It is not a production deployment. The service has no official profile, provider configuration, edge rate limiting, measured capacity target, or independent security review. See [`DEPLOYMENT_READINESS.md`](DEPLOYMENT_READINESS.md).

Customer interviews, outreach, pilots, and usability research are **skipped by founder preference**. No contact is planned. Demand, repeat use, buyer authority, and willingness to pay remain **unvalidated**. This choice is recorded as a product constraint, not an incomplete task to pursue in this roadmap.

The MVP does not execute notebooks or measure clean-start success or runtime. It cannot prove event-rule compliance, safety, or absence of leakage. Those are not uncompleted promises to resolve through static scanning; they remain explicit product limits.

## Active evidence and technical-readiness work

### 1. Maintain evidence boundaries — current documentation pass

Keep public facts, bounded inferences, unknowns, synthetic results, and customer evidence separate. Recheck only public source claims needed for a technical decision, record source and access dates, and do not infer a coach workflow from competition activity or unrelated pricing.

**Acceptance:** The evidence register and decision memo label claims and limits; no public source or synthetic result is presented as demand evidence. Customer demand remains unvalidated.

### 2. Independent synthetic benchmark — pending independent reviewer

The current synthetic-v2 results remain a non-independent conformance smoke test. An independent reviewer must author fresh, structurally distinct synthetic scenarios and seal expected outcomes before the frozen checker is evaluated. Use the handoff brief at [`benchmarks/synthetic-v2/INDEPENDENT_REVIEW_BRIEF.md`](benchmarks/synthetic-v2/INDEPENDENT_REVIEW_BRIEF.md).

**Gate:** Do not call the result independent until the reviewer was not involved in authoring the checker or current expected cases, the new cases were not exposed to the implementation author before predictions were frozen, and per-check outcomes include errors, evidence accuracy, and abstention behavior. No notebooks are executed.

### 3. AI comparison — prepared, not run

The manual protocol in [`benchmarks/synthetic-v2/AI_EVALUATION_PROTOCOL.md`](benchmarks/synthetic-v2/AI_EVALUATION_PROTOCOL.md) is the only approved comparison scope: evidence-grounded requirement drafting and deterministic-finding explanation, using public excerpts and synthetic cases only. This conversation has seen expected outcomes, so it cannot score the sealed cases. No provider is configured and no provider call has been made.

**Gate:** AI remains advisory and outside check-status logic. Report it as useful only if citations and evidence locations are accurate, status and limitations are preserved, required abstentions occur, and no unsupported requirement is introduced. Otherwise record that added value was not demonstrated.

### 4. Establish event fit — unknown

The reviewed official sources establish that competition settings exist but do not establish a relevant coach-facing notebook-review workflow or all applicable notebook/submission requirements. Do not create an official profile from inference. Revisit only if an authoritative source states the exact workflow and rules needed for one narrowly scoped profile.

**Gate:** If no authoritative requirement is available, keep the fictional synthetic profile, mark event fit unknown, and do not proceed to an event-specific product prototype.

### 5. Record a bounded decision

The current decision is to pause an event-specific product prototype and retain the synthetic checker as a technical experiment. A later decision may authorize a narrow technical experiment only; it cannot imply customer validation.

## Deferred product work and launch gate

Real-data workflows, production deployment, accounts, cloud storage, billing, and multiple profiles are deferred. Reconsider them only after both (a) actual demand evidence is separately authorized and collected, and (b) qualified privacy, security, competition-rule, and applicable legal review is complete. No such evidence or reviews are recorded now. Do not use real student data, active competition artifacts, credentials, or private datasets in this validation work.

Notebook execution remains out of scope. Any future proposal to execute untrusted notebooks requires a separate security design and authorization; this roadmap does not approve it.

## Stopping point

Stop this validation work after the evidence record, independent synthetic evaluation, bounded AI comparison record (or an explicit “not run” result), and decision memo are accurate. If no independent reviewer or authoritative event requirement is available, record that dependency and stop with demand unvalidated. Do not start deferred product or launch work by default.
