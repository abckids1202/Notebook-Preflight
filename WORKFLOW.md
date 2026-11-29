# User Workflow

**Status:** Proposed coach workflow. The current local demo implements only the synthetic-fixture path and a separate, acknowledged local synthetic-file path. It does not implement real coach onboarding, official profile selection, outside-platform execution verification, or a real-user sign-off process.

## 1. Roles

- **Coach:** selects the profile, reviews evidence, decides whether findings apply, and shares the report only with authorized people.
- **Student:** fixes or explains findings under coach guidance.
- **Program owner:** may approve and pay for the workflow; not necessarily the day-to-day user.

## 2. Supported first journey

The first version is designed for one coach reviewing one eligible practice or completed-event notebook and an optional submission file. The supported competition profile is manually reviewed and narrow. Do not assume every competition supports the same rules or formats.

### Step 1 — Confirm authorization

Before selecting files, confirm that the notebook author permits the review and that competition rules allow the code and data to be shared for this purpose. If uncertain, do not transfer the notebook. Use synthetic or completed-event materials instead.

### Step 2 — Select competition profile

The coach reviews the event/task name, official source URL, profile revision, last-reviewed date, expected output, and known runtime/internet/package restrictions. If the rules have changed or are ambiguous, stop and mark the profile as needing review.

### Step 3 — Select files

Select one notebook and, if available, the already-generated output file plus expected column names or an authorized reference ID list. The first version does not fetch competition data and does not run the notebook.

### Step 4 — Review checks

For each check, show one of:

- **Issue found:** exact check condition failed.
- **No issue found by this check:** the check ran and did not find its defined condition.
- **Not checked:** required input or execution evidence is missing.
- **Needs coach review:** the result is heuristic or the rule is ambiguous.

Never treat “no issue found” as an overall guarantee.

### Step 5 — Coach disposition

The coach marks each finding accepted, dismissed, or unresolved and may add a brief note. A dismissal is retained only in the exported report; the product should not silently alter code.

### Step 6 — Verify clean execution outside the product

The student or coach runs the notebook from a clean session in the required platform/environment and records the result. For Kaggle, use the platform’s clean “Save & Run All” process where applicable. A report can say “execution verified by coach” only if the coach records the relevant environment and result; otherwise it says “not checked by this tool.”

### Step 7 — Export and delete

Export the report locally. Clear the review session and temporary files according to the product’s documented cleanup behavior. Do not upload reports or code to public portfolios without permission.

## 3. Example report summary

**Review state:** Coach review complete; one unresolved item; execution not checked by this tool.

| Check | Result | Evidence | Coach action |
|---|---|---|---|
| Output header | Issue found | Supplied CSV contains `id` and `target`; profile expects `id` and `prediction` | Accepted; student asked to regenerate |
| Duplicate IDs | No issue found by this check | No duplicate values in supplied ID column | Accepted |
| Internet access | Needs coach review | Notebook cell contains a visible network request | Unresolved; compare with event rules |
| Clean execution | Not checked | Notebook was not executed by this tool | Student to run in official environment |
| Leakage | Not checked | Static scanning cannot prove absence of leakage | Coach review required |

## 4. Error workflow

- Invalid notebook: explain that the file could not be parsed; do not show partial passing results.
- Missing expected schema: mark output checks not checked and explain the missing input.
- Stale or ambiguous competition profile: halt rule-sensitive checks and request coach review.
- Unsupported language or format: state unsupported; do not infer a pass.
- Suspected secret: show a local warning without printing the entire secret; advise rotation if it may have been exposed.
