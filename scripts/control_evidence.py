"""Join the published control matrix to one complete mocked Terraform test run."""
import json
import re
import subprocess
import sys
from pathlib import Path

REPORT = Path("control-evidence.json")
MATRIX = Path("docs/compliance-mapping.md")
EXTERNAL = {"CP-08": "—", "CP-19": "—", "CP-24": "CI itself", "CP-25": "Checkov"}


def control_results(matrix, runs):
    controls = {}
    for row in matrix.splitlines():
        if not row.startswith("| CP-"):
            continue
        _, control, _, _, _, tests, *_ = [cell.strip() for cell in row.split("|")]
        if control in controls:
            raise ValueError(f"Duplicate control {control}")
        if control in EXTERNAL and tests == EXTERNAL[control]:
            controls[control] = {"status": "outside_terraform_tests"}
            continue
        if not re.fullmatch(r"`\w+`(, `\w+`)*", tests):
            raise ValueError(f"{control}: expected explicit test names, got {tests}")
        names = re.findall(r"`(\w+)`", tests)
        for name in names:
            if name not in runs:
                raise ValueError(f"{control}: missing Terraform run {name}")
        controls[control] = {"status": "mock_tests_passed", "tests": names}
    if set(controls) != {f"CP-{i:02}" for i in range(1, 26)}:
        raise ValueError("Expected exactly CP-01 through CP-25 in the control matrix")
    return controls


def evidence(events, matrix):
    runs = {}
    summary = None
    for event in events:
        run = event.get("test_run", {})
        if run.get("progress") == "complete":
            name = run["run"]
            if name in runs or run["status"] != "pass":
                raise ValueError(f"Duplicate or unsuccessful test run: {name}")
            runs[name] = {"file": run["path"], "status": run["status"]}
        if event["type"] == "test_summary":
            if summary is not None:
                raise ValueError("Multiple Terraform summaries")
            summary = event["test_summary"]
    if not runs or summary != dict(status="pass", passed=len(runs), failed=0, errored=0, skipped=0):
        raise ValueError(f"Incomplete or unsuccessful Terraform test suite: {summary}")
    return {"scope": "mocked AWS provider", "runs": runs,
            "controls": control_results(matrix, runs)}


def main():
    REPORT.unlink(missing_ok=True)
    result = subprocess.run(["terraform", "test", "-json"], text=True, stdout=subprocess.PIPE)
    events = [json.loads(line) for line in result.stdout.splitlines()]
    for event in events:
        if event["type"] in ("diagnostic", "test_summary"):
            print(event["@message"], file=sys.stderr)
            if event["type"] == "diagnostic":
                print(event.get("@testrun", ""), event["diagnostic"]["detail"], file=sys.stderr)
    result.check_returncode()
    report = evidence(events, MATRIX.read_text())
    report["source"] = {
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"])),
    }
    report["terraform"] = next(e["terraform"] for e in events if e["type"] == "version")
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {REPORT} from {len(report['runs'])} mocked test runs")


if __name__ == "__main__":
    main()
