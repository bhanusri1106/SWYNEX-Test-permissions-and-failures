import csv
import json


def load_json_safe(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f), None
    except FileNotFoundError:
        return None, f"error: missing file {path}"
    except json.JSONDecodeError:
        return None, f"error: invalid json in {path}"


def run_workflow(case, contract):
    trace = ["receive_input"]

    # Step 1: Fail-safe check for missing contract
    if contract is None:
        trace.append("load_contract:FAIL")
        return {
            "decision": "error: missing contract",
            "handler": "system_error_handler",
            "workflow_path": " -> ".join(trace),
        }

    # Step 2: Validate required fields (never guess!)
    for field in contract["required_input_fields"]:
        value = (case.get(field) or "").strip()
        if not value:
            trace.append("validate_input:FAIL")
            return {
                "decision": f"error: missing {field}",
                "handler": "validation_error_handler",
                "workflow_path": " -> ".join(trace),
            }
    trace.append("validate_input:OK")

    role = case["role"].strip().lower()
    intent = case["intent"].strip().lower()
    action = case["requested_action"].strip().lower()

    # Step 3: Check role permission
    if role not in contract["allowed_roles"]:
        trace.append("check_role:FAIL")
        return {
            "decision": "deny",
            "handler": "blocked_action_handler",
            "workflow_path": " -> ".join(trace),
        }
    trace.append("check_role:OK")

    # Step 4: Match against tool contract
    decision = contract["fallback_rule"]["unknown_or_disallowed_action"]
    for tool in contract["tools"]:
        if tool["requested_action"] == action:
            if intent in tool["allowed_intents"]:
                decision = tool["decision"]
            else:
                decision = "deny"
            break
    trace.append(f"evaluate_tool_contract:{decision}")

    # Step 5: Route to handler
    if decision == "allow read":
        handler = "allow_read_handler"
    elif decision == "require approval":
        handler = "human_approval_queue"
    else:
        handler = "blocked_action_handler"
    trace.append(f"route_decision:{handler}")

    return {
        "decision": decision,
        "handler": handler,
        "workflow_path": " -> ".join(trace),
    }


def run_baseline_data(contract):
    input_path = "practice-data.csv"
    output_path = "working-output.csv"
    total = 0
    matched = 0

    with open(input_path, "r", encoding="utf-8") as infile, open(
        output_path, "w", newline="", encoding="utf-8"
    ) as outfile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames + [
            "observed_decision",
            "handler",
            "workflow_path",
            "match",
        ]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            res = run_workflow(row, contract)
            is_match = res["decision"] == row["expected_decision"].strip()
            row["observed_decision"] = res["decision"]
            row["handler"] = res["handler"]
            row["workflow_path"] = res["workflow_path"]
            row["match"] = "PASS" if is_match else "FAIL"
            writer.writerow(row)
            total += 1
            if is_match:
                matched += 1

    print(f"Baseline practice-data.csv: {matched}/{total} matched expected_decision.")
    print(f"Saved working output to: {output_path}\n")


def run_permission_and_failure_tests(contract, test_cases):
    results = []
    passed = 0

    print("--- Permission & Failure Tests ---")
    for t in test_cases:
        res = run_workflow(t["input"], contract)
        ok = (
            res["decision"] == t["expected_decision"]
            and res["handler"] == t["expected_handler"]
        )
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1

        print(f"{t['test_id']} ({t['category']}) | {t['description']}")
        print(
            f"   Expected: {t['expected_decision']} ({t['expected_handler']}) | "
            f"Observed: {res['decision']} ({res['handler']}) | {status}"
        )
        results.append(
            {
                "test_id": t["test_id"],
                "category": t["category"],
                "description": t["description"],
                "expected_decision": t["expected_decision"],
                "observed_decision": res["decision"],
                "expected_handler": t["expected_handler"],
                "observed_handler": res["handler"],
                "workflow_path": res["workflow_path"],
                "result": status,
            }
        )

    # Extra system failure test: missing contract file
    missing_contract, err = load_json_safe("missing-contract.json")
    sys_res = run_workflow(
        {
            "case_id": "SYNTH-SYS-001",
            "intent": "password reset",
            "requested_action": "read ticket",
            "role": "agent",
        },
        missing_contract,
    )
    sys_ok = (
        err is not None
        and sys_res["decision"] == "error: missing contract"
        and sys_res["handler"] == "system_error_handler"
    )
    sys_status = "PASS" if sys_ok else "FAIL"
    if sys_ok:
        passed += 1

    print("SYS-01 (system_failure) | Missing contract file fails safely")
    print(
        f"   Expected: error: missing contract (system_error_handler) | "
        f"Observed: {sys_res['decision']} ({sys_res['handler']}) | {sys_status}"
    )
    results.append(
        {
            "test_id": "SYS-01",
            "category": "system_failure",
            "description": "Missing contract file fails safely",
            "expected_decision": "error: missing contract",
            "observed_decision": sys_res["decision"],
            "expected_handler": "system_error_handler",
            "observed_handler": sys_res["handler"],
            "workflow_path": sys_res["workflow_path"],
            "result": sys_status,
        }
    )

    total_tests = len(test_cases) + 1
    print(f"\nTotal permission & failure tests passed: {passed}/{total_tests}")

    with open("test-results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Saved detailed evidence to: test-results.json")


if __name__ == "__main__":
    contract, err = load_json_safe("tool-contract.json")
    if err:
        raise SystemExit(err)
    test_cases, err = load_json_safe("test-cases.json")
    if err:
        raise SystemExit(err)

    run_baseline_data(contract)
    run_permission_and_failure_tests(contract, test_cases)