import os, json, datetime
import xml.etree.ElementTree as ET

tests = []
if os.path.exists("reports/results.xml"):
    for tc in ET.parse("reports/results.xml").getroot().iter("testcase"):
        bad = tc.find("failure")
        if bad is None:
            bad = tc.find("error")
        tests.append({"name": tc.get("name"),
                      "result": "passed" if bad is None else "failed"})

passed = sum(t["result"] == "passed" for t in tests)
failed = len(tests) - passed
report = {
    "job": os.getenv("JOB_NAME"),
    "build": os.getenv("BUILD_NUMBER"),
    "commit_sha": os.getenv("GIT_COMMIT"),
    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "tests": tests,
    "summary": {"total": len(tests), "passed": passed, "failed": failed},
    "overall_status": "PASSED" if tests and not failed else "FAILED",
}
os.makedirs("reports", exist_ok=True)
with open("reports/report.json", "w") as f:
    json.dump(report, f, indent=2)