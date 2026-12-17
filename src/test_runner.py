import subprocess
import sys
from pathlib import Path
import xml.etree.ElementTree as ET


def run_tests(test_path, timeout=60):
    report_path = Path("reports/pytest_results.xml")

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path.unlink(missing_ok=True)

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                test_path,
                "-v",
                "--tb=short",
                "--color=no",
                f"--junitxml={report_path}"
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout
        )

    except subprocess.TimeoutExpired:
        return {
            "exit_code": None,
            "status": "TIMEOUT",
            "stdout": "",
            "stderr": (
                f"Test execution exceeded "
                f"the {timeout}-second timeout."
            ),
            "xml_report": None
        }

    except OSError as error:
        return {
            "exit_code": None,
            "status": "EXECUTION_ERROR",
            "stdout": "",
            "stderr": str(error),
            "xml_report": None
        }

    return {
        "exit_code": result.returncode,
        "status": {
            0: "PASSED",
            1: "FAILED",
            2: "INTERRUPTED",
            3: "INTERNAL_ERROR",
            4: "USAGE_ERROR",
            5: "NO_TESTS_COLLECTED"
        }.get(result.returncode, "UNKNOWN"),
        "stdout": result.stdout,
        "stderr": result.stderr,
        "xml_report": (
            str(report_path)
            if report_path.exists()
            else None
        )
    }

def normalize_test_results(xml_path):
    try:
        root = ET.parse(xml_path).getroot()

    except FileNotFoundError as error:
        raise RuntimeError(
            f"XML report not found: {xml_path}"
        ) from error

    except ET.ParseError as error:
        raise RuntimeError(
            f"Invalid XML report: {xml_path}"
        ) from error

    except OSError as error:
        raise RuntimeError(
            f"Unable to read XML report: {xml_path}"
        ) from error

    if root.tag not in ("testsuites", "testsuite"):
        raise RuntimeError(
            f"Invalid JUnit XML structure: {xml_path}"
        )

    summary = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "failures": []
    }

    for testcase in root.iter("testcase"):
        summary["total"] += 1

        failure = testcase.find("failure")
        error = testcase.find("error")
        skipped = testcase.find("skipped")

        if failure is not None:
            summary["failed"] += 1

            summary["failures"].append({
                "test": testcase.get("name"),
                "status": "FAILED",
                "message": failure.get("message", ""),
                "details": failure.text or ""
            })

        elif error is not None:
            summary["errors"] += 1

            summary["failures"].append({
                "test": testcase.get("name"),
                "status": "ERROR",
                "message": error.get("message", ""),
                "details": error.text or ""
            })

        elif skipped is not None:
            summary["skipped"] += 1

        else:
            summary["passed"] += 1

    return summary