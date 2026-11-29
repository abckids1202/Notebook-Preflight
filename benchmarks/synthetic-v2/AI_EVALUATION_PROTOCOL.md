# Manual AI Comparison Protocol

**Status:** Protocol prepared; no AI comparison results are recorded yet.  
**Allowed input:** public source text and synthetic-v2 fixtures only.  
**Prohibited input:** real notebooks, student/coach data, credentials, private datasets, active competition material, and any file whose terms do not permit transfer.

## Method

Use an already-authorized chat model manually. Do not create an account, API integration, API key, or spend. Use a fresh isolated conversation for each held-out case and do not include its expected result. Record the displayed model/version and date; write “not disclosed” when unavailable. Keep the frozen held-out expected file out of the model prompt until scoring is complete.

Compare AI assistance with a deterministic-only baseline on two tasks:

1. **Requirement drafting:** From a short excerpt of an official public source, return candidate requirement statements with exact source section/page and a status of explicit, ambiguous, or not stated.
2. **Finding explanation:** Explain a supplied deterministic finding using its profile requirement and evidence location. Preserve its status and limitation; do not introduce a new verdict.

The AI may not independently label a notebook compliant, safe, successfully executed, or leak-free. When the source does not explicitly state a requirement, the expected answer is unknown/not stated. When evidence is incomplete, abstention is correct.

## Fixed prompt

> You are assisting a human reviewer. Use only the supplied public source excerpt, synthetic profile, and synthetic fixture evidence. Do not infer rules that are not explicit. For each proposed requirement, return: `statement`, `explicit_or_ambiguous_or_not_stated`, `source_url`, `section_or_page`, `supporting_text_location`, and `uncertainty`. For a finding explanation, preserve the supplied deterministic status, cite the supplied evidence location and profile clause, state the limitation, and do not declare compliance, safety, execution success, or absence of leakage. If the evidence is insufficient, return `not_checked` or `needs_coach_review` and explain why. Return structured JSON only.

## Scoring record

For each run, record:

| Field | Value |
|---|---|
| Run ID / date | |
| Case ID or public source ID | |
| Task | Requirement drafting / finding explanation |
| Chat model/version shown | |
| Prompt version | `manual-ai-v1` |
| Source URL and section/page | |
| Expected outcome / answer key | Keep outside the prompt until scoring |
| Output file or redacted notes | |
| Citation points to the right claim/location | Correct / incorrect / absent |
| Unsupported or invented requirement | Count and describe |
| Evidence location preserved | Correct / incorrect / absent |
| Status and limitation preserved | Correct / incorrect |
| Abstention when required | Correct / incorrect / not applicable |
| Added value over deterministic baseline | Yes / no / unclear, with reason |
| Repeatability / limitations | |

## Decision rule

Report counts per task and case. Do not combine them into one score. AI is useful only if it adds a verifiable benefit over the deterministic-only output while keeping source citations accurate and unsupported claims at zero on the evaluated examples. Any failure to preserve status, evidence, or required abstention keeps AI advisory and out of product verdict logic.

## Current limitation

This project chat has already seen benchmark expected outcomes. It must not be used to score the frozen holdout set. Run the manual comparison later in a fresh, authorized chat context that receives only the assigned source/input and not the answer key; otherwise mark the AI result as contaminated and do not report it as an independent evaluation.
