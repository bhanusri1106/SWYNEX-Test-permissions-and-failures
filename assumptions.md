# Assumptions and Permission/Failure Test Plan

Before testing permissions and failures on the Task 1 tool contract (`tool-contract.json`) and Task 2 workflow (`workflow.json`), I noted these assumptions and decisions:

## Assumptions
1. **Synthetic data only:** All 24 baseline cases (`CASE-0001` to `CASE-0024`) in `practice-data.csv` are fictional. Extra failure/permission test cases are clearly labeled as synthetic (`SYNTH-FAIL-*` and `SYNTH-PERM-*`).
2. **No real systems touched:** All tests run locally in Python with no live APIs, credentials, passwords, or customer accounts.
3. **Fail-safe rule:** Whenever something is missing, unknown, or not allowed, the agent must stop safely (`error` or `deny`) instead of guessing or running the action.

## What I Am Testing
1. **Baseline practice data (24 cases):** Confirm all 24 supplied records still produce the expected decision.
2. **Permission tests (`SYNTH-PERM-*`):**
   - Unknown role (e.g., `guest`) trying to `read ticket` -> must `deny`.
   - `owner` trying to `delete account` -> must still `deny`.
   - `requester` trying to `change plan` -> must still `require approval`.
3. **Failure tests (`SYNTH-FAIL-*`):**
   - Blank `requested_action` -> must return `error: missing requested_action` (never guess).
   - Blank `role` -> must return `error: missing role` (never guess).
   - Unknown action (`export database`) -> must `deny` via fallback rule.
   - Mismatched intent + action (`billing question` + `read ticket`) -> must `deny`.
   - Corrupt/missing contract file -> handled safely with an explicit error message instead of crashing silently.