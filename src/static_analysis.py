import subprocess
import sys
import json


def run_tool(tool_name, arguments, timeout=60):
    try:
        result = subprocess.run(
            [sys.executable, "-m", tool_name, *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout
        )

    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            f"{tool_name} exceeded the {timeout}-second timeout."
        ) from error

    except OSError as error:
        raise RuntimeError(
            f"Unable to execute {tool_name}: {error}"
        ) from error

    if result.returncode not in (0, 1):
        raise RuntimeError(
            f"{tool_name} failed with exit code "
            f"{result.returncode}: {result.stderr}"
        )

    try:
        return json.loads(result.stdout)

    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"{tool_name} returned invalid JSON."
        ) from error


def run_bandit(file_path):
    result = run_tool(
        "bandit",
        [file_path, "-f", "json"]
    )

    if (
        not isinstance(result, dict)
        or not isinstance(result.get("results"), list)
        or not isinstance(result.get("errors"), list)
    ):
        raise RuntimeError(
            "Bandit returned an invalid report structure."
        )

    if result["errors"]:
        raise RuntimeError(
            f"Bandit reported scan errors: {result['errors']}"
        )

    return result


def run_ruff(file_path):
    result = run_tool(
        "ruff",
        [
            "check",
            file_path,
            "--select", "E,F,S,B",
            "--output-format", "json"
        ]
    )

    if not isinstance(result, list):
        raise RuntimeError(
            "Ruff returned an invalid report structure."
        )

    return result

def analyze_code(file_path):
    return {
        "bandit": run_bandit(file_path),
        "ruff": run_ruff(file_path)
    }

def normalize_results(results):
    findings = {}

    for issue in results["bandit"]["results"]:
        key = (
            issue["line_number"],
            issue["test_id"][1:]
        )

        findings[key] = {
            "line": issue["line_number"],
            "message": issue["issue_text"],
            "severity": issue["issue_severity"],
            "confidence": issue["issue_confidence"],
            "tools": ["Bandit"],
            "rules": [issue["test_id"]]
        }

    for issue in results["ruff"]:
        key = (
            issue["location"]["row"],
            issue["code"][1:]
            if issue["code"].startswith("S")
            else issue["code"]
        )

        if key in findings:
            findings[key]["tools"].append("Ruff")
            findings[key]["rules"].append(issue["code"])
        else:
            findings[key] = {
                "line": issue["location"]["row"],
                "message": issue["message"],
                "severity": "UNCLASSIFIED",
                "confidence": "UNCLASSIFIED",
                "tools": ["Ruff"],
                "rules": [issue["code"]]
            }

    return sorted(
        findings.values(),
        key=lambda issue: issue["line"]
    )