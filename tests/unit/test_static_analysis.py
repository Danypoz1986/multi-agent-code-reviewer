from src.static_analysis import normalize_results
import subprocess
import pytest
from src.static_analysis import run_tool
from src.static_analysis import run_bandit, run_ruff


def test_empty_results():
    results = {
        "bandit": {"results": []},
        "ruff": []
    }

    assert normalize_results(results) == []


def test_bandit_only():
    results = {
        "bandit": {
            "results": [
                {
                    "line_number": 19,
                    "test_id": "B105",
                    "issue_text": "Hardcoded password",
                    "issue_severity": "LOW",
                    "issue_confidence": "MEDIUM"
                }
            ]
        },
        "ruff": []
    }

    findings = normalize_results(results)

    assert len(findings) == 1
    assert findings[0]["line"] == 19
    assert findings[0]["severity"] == "LOW"
    assert findings[0]["tools"] == ["Bandit"]
    assert findings[0]["rules"] == ["B105"]


def test_ruff_only():
    results = {
        "bandit": {"results": []},
        "ruff": [
            {
                "location": {"row": 10},
                "code": "F401",
                "message": "Unused import"
            }
        ]
    }

    findings = normalize_results(results)

    assert len(findings) == 1
    assert findings[0]["line"] == 10
    assert findings[0]["severity"] == "UNCLASSIFIED"
    assert findings[0]["tools"] == ["Ruff"]
    assert findings[0]["rules"] == ["F401"]


def test_duplicate_findings():
    results = {
        "bandit": {
            "results": [
                {
                    "line_number": 24,
                    "test_id": "B307",
                    "issue_text": "Unsafe eval",
                    "issue_severity": "MEDIUM",
                    "issue_confidence": "HIGH"
                }
            ]
        },
        "ruff": [
            {
                "location": {"row": 24},
                "code": "S307",
                "message": "Unsafe eval"
            }
        ]
    }

    findings = normalize_results(results)

    assert len(findings) == 1
    assert findings[0]["tools"] == ["Bandit", "Ruff"]
    assert findings[0]["rules"] == ["B307", "S307"]
    assert findings[0]["severity"] == "MEDIUM"
    assert findings[0]["confidence"] == "HIGH"


def test_findings_sorted_by_line():
    results = {
        "bandit": {"results": []},
        "ruff": [
            {
                "location": {"row": 24},
                "code": "S307",
                "message": "Unsafe eval"
            },
            {
                "location": {"row": 10},
                "code": "F401",
                "message": "Unused import"
            }
        ]
    }

    findings = normalize_results(results)

    assert [finding["line"] for finding in findings] == [10, 24]

def test_tool_timeout(monkeypatch):
    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="bandit",
            timeout=1
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    with pytest.raises(
        RuntimeError,
        match="exceeded the 1-second timeout"
    ):
        run_tool("bandit", [], timeout=1)


def test_tool_execution_error(monkeypatch):
    def mock_run(*args, **kwargs):
        raise OSError("Unable to start process")

    monkeypatch.setattr(subprocess, "run", mock_run)

    with pytest.raises(
        RuntimeError,
        match="Unable to execute bandit"
    ):
        run_tool("bandit", [])


def test_tool_invalid_exit_code(monkeypatch):
    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=["ruff"],
            returncode=2,
            stdout="",
            stderr="Internal error"
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    with pytest.raises(
        RuntimeError,
        match="ruff failed with exit code 2"
    ):
        run_tool("ruff", [])


def test_tool_invalid_json(monkeypatch):
    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(
            args=["bandit"],
            returncode=0,
            stdout="This is not JSON",
            stderr=""
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    with pytest.raises(
        RuntimeError,
        match="bandit returned invalid JSON"
    ):
        run_tool("bandit", [])

def test_bandit_scan_errors(monkeypatch):
    monkeypatch.setattr(
        "src.static_analysis.run_tool",
        lambda *args, **kwargs: {
            "results": [],
            "errors": [
                {"reason": "Unable to parse source file"}
            ]
        }
    )

    with pytest.raises(
        RuntimeError,
        match="Bandit reported scan errors"
    ):
        run_bandit("example.py")


def test_bandit_invalid_structure(monkeypatch):
    monkeypatch.setattr(
        "src.static_analysis.run_tool",
        lambda *args, **kwargs: []
    )

    with pytest.raises(
        RuntimeError,
        match="Bandit returned an invalid report structure"
    ):
        run_bandit("example.py")


def test_ruff_invalid_structure(monkeypatch):
    monkeypatch.setattr(
        "src.static_analysis.run_tool",
        lambda *args, **kwargs: {}
    )

    with pytest.raises(
        RuntimeError,
        match="Ruff returned an invalid report structure"
    ):
        run_ruff("example.py")