# Support Triage Agent — Test Permissions and Failures (Simulated)

This project tests the permissions, input validation, and fail-safe behavior of the simulated support triage agent built in Tasks 1 and 2. It checks both the 24 supplied practice records and clearly labeled synthetic permission/failure test cases.

## Project Files

- `practice-data.csv`, `mock-input.json`, `data-dictionary.csv` — Original supplied synthetic practice files (24 cases).
- `tool-contract.json` — Bounded tool rules from Task 1.
- `workflow.json` — 5-step agent workflow blueprint from Task 2.
- `assumptions.md` — Assumptions and permission/failure test plan.
- `test-cases.json` — 8 synthetic permission (`PERM-01`–`03`) and failure (`FAIL-01`–`05`) test cases.
- `test_permissions_and_failures.py` — Python script that runs the 24 baseline cases, all 8 synthetic tests, and 1 missing-contract system failure test (`SYS-01`).
- `working-output.csv` — Generated baseline results for all 24 practice cases.
- `test-results.json` — Detailed evidence log for all 9 permission and failure tests.
- `validation-template.csv` — Summary report card covering expected vs. observed results and evidence.

## How to Run (Reproducibility)

Make sure Python 3 is installed, then run from inside this folder:

```bash
python test_permissions_and_failures.py