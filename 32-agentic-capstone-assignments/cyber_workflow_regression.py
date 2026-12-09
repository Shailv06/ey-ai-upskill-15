"""Readable regression runner for an initialized LangGraph app."""

from datetime import datetime
from pathlib import Path
import time

TEST_CASES = [
    {"id": 1, "query": "How do I disable SMBv1 according to the CIS benchmark?", "use_rag": True, "use_cve": False, "workflow": "Planner -> Retrieval -> Validation -> Report"},
    {"id": 2, "query": "What does CIS recommend for Windows password policies?", "use_rag": True, "use_cve": False, "workflow": "Planner -> Retrieval -> Validation -> Report"},
    {"id": 3, "query": "Show the latest vulnerabilities affecting Windows SMB.", "use_rag": False, "use_cve": True, "workflow": "Planner -> Threat -> Validation -> Report"},
    {"id": 4, "query": "List the latest critical CVEs for OpenSSL.", "use_rag": False, "use_cve": True, "workflow": "Planner -> Threat -> Validation -> Report"},
    {"id": 5, "query": "How can I secure Windows SMB against recent attacks?", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
    {"id": 6, "query": "Recommend CIS controls for Apache HTTP Server and include recent CVEs.", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
    {"id": 7, "query": "How should I harden OpenSSH based on CIS recommendations and current vulnerabilities?", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
    {"id": 8, "query": "Explain how to secure Remote Desktop Protocol (RDP) and identify any known vulnerabilities.", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
    {"id": 9, "query": "What CIS recommendations exist for Windows Firewall, and are there any recent Windows Firewall-related CVEs?", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
    {"id": 10, "query": "Prepare a security assessment for Microsoft Exchange Server including CIS guidance and the latest vulnerabilities.", "use_rag": True, "use_cve": True, "workflow": "Planner -> Retrieval + Threat (Parallel) -> Validation -> Report"},
]

def _readable(value, indent=0):
    """Convert nested LangChain/LangGraph values into readable plain text."""
    pad = " " * indent
    if value is None:
        return "None"
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, dict):
        return "\n".join(
            f"{pad}{key}:\n{_readable(item, indent + 2)}"
            for key, item in value.items()
        )
    if isinstance(value, (list, tuple)):
        return "\n".join(
            f"{pad}- {_readable(item, indent + 2)}" for item in value
        ) or f"{pad}(empty)"
    content = getattr(value, "content", None)
    if content is not None:
        role = getattr(value, "type", value.__class__.__name__)
        return f"{pad}{role}:\n{_readable(content, indent + 2)}"
    return str(value)


def _get_final(result):
    if not isinstance(result, dict):
        return result
    final = result.get("final")
    if isinstance(final, dict):
        for key in ("content", "response", "answer", "output"):
            if key in final:
                return final[key]
        if "messages" in final:
            return final["messages"]
    if final is not None:
        return final
    return result.get("messages", result)


async def run_regression_tests(app, log_file="regression_results.txt",
                               test_cases=None, stop_on_error=False):
    """Run test queries sequentially and write a Notepad-friendly UTF-8 log."""
    cases = TEST_CASES if test_cases is None else test_cases
    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    outcomes = []
    run_start = datetime.now().astimezone()

    with path.open("w", encoding="utf-8-sig", newline="\n") as log:
        log.write("=" * 90 + "\n")
        log.write(f"RUN STARTED: {run_start.isoformat(timespec='seconds')}\n")
        log.write(f"TOTAL TESTS: {len(cases)}\n")

        for index, case in enumerate(cases, 1):
            started = datetime.now().astimezone()
            timer = time.perf_counter()
            print(f"[{index}/{len(cases)}] TC{case['id']:02d}: {case['query']}")
            try:
                result = await app.ainvoke({"query": case["query"]})
                final = _get_final(result)
                status, error = "SUCCESS", ""
                planner_data = {
                    key: result[key] for key in ("planner_decision", "use_rag", "use_cve")
                    if isinstance(result, dict) and key in result
                }
            except Exception as exc:
                final, status = "", "FAILED"
                error = f"{type(exc).__name__}: {exc}"
                planner_data = {}

            duration = time.perf_counter() - timer
            record = {
                "test_id": case["id"], "status": status, "query": case["query"],
                "expected_use_rag": case["use_rag"], "expected_use_cve": case["use_cve"],
                "expected_workflow": case["workflow"], "planner_data_returned": planner_data,
                "duration_seconds": round(duration, 2),
                "final": _readable(final), "error": error,
            }
            outcomes.append(record)

            log.write("\n" + "-" * 90 + "\n")
            log.write(f"TC{case['id']:02d} | {status} | {duration:.2f} seconds\n")
            log.write(f"QUERY: {case['query']}\n")
            log.write(f"EXPECTED: use_rag={case['use_rag']}, use_cve={case['use_cve']}\n")
            log.write(f"EXPECTED WORKFLOW: {case['workflow']}\n")
            if planner_data:
                log.write("PLANNER DATA RETURNED:\n" + _readable(planner_data) + "\n")
            if status == "SUCCESS":
                log.write("\nFINAL RESPONSE:\n" + _readable(final) + "\n")
            else:
                log.write("\nERROR:\n" + error + "\n")
            log.flush()

            print(f"TC{case['id']:02d}: {status} ({duration:.2f}s)")
            if status == "SUCCESS":
                print("=" * 50)
                print(_readable(final))
            else:
                print(error)
                if stop_on_error:
                    break

        passed = sum(item["status"] == "SUCCESS" for item in outcomes)
        failed = len(outcomes) - passed
        total_seconds = round(sum(item["duration_seconds"] for item in outcomes), 2)
        log.write("\n" + "=" * 90 + "\nSUMMARY\n")
        log.write(f"Passed: {passed} | Failed: {failed} | Executed: {len(outcomes)}/{len(cases)}\n")
        log.write(f"Total duration: {total_seconds} seconds\n")
        log.write(f"RUN FINISHED: {datetime.now().astimezone().isoformat(timespec='seconds')}\n")

    summary = {
        "total": len(outcomes), "passed": passed, "failed": failed,
        "duration_seconds": total_seconds, "log_file": str(path.resolve()),
        "results": outcomes,
    }
    print(f"\nSUMMARY: {passed} passed, {failed} failed, {len(outcomes)}/{len(cases)} executed")
    print(f"LOG: {path.resolve()}")
    return summary
