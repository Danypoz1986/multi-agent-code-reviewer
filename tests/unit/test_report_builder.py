from src.report_builder import build_report, save_report


def empty_summary():
    return {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "failures": []
    }


def test_report_sections():
    report = build_report(
        [],
        empty_summary(),
        "AI review example."
    )

    assert "# Multi-Agent Code Review" in report
    assert "## Verified Static Analysis Evidence" in report
    assert "## Verified Unit Test Results" in report
    assert "## AI Analysis and Recommendations" in report


def test_empty_findings():
    report = build_report(
        [],
        empty_summary(),
        ""
    )

    assert "Total findings: 0" in report
    assert "No static analysis findings detected." in report
    assert "No test failures or errors reported." in report


def test_static_findings():
    findings = [
        {
            "line": 24,
            "message": "Unsafe eval",
            "severity": "MEDIUM",
            "confidence": "HIGH",
            "tools": ["Bandit", "Ruff"],
            "rules": ["B307", "S307"]
        }
    ]

    report = build_report(
        findings,
        empty_summary(),
        ""
    )

    assert "Total findings: 1" in report
    assert "Line 24" in report
    assert "Unsafe eval" in report
    assert "MEDIUM" in report
    assert "HIGH" in report
    assert "Bandit, Ruff" in report
    assert "B307, S307" in report


def test_unit_test_summary():
    summary = {
        "total": 18,
        "passed": 16,
        "failed": 2,
        "errors": 0,
        "skipped": 0,
        "failures": []
    }

    report = build_report([], summary, "")

    assert "| Total | 18 |" in report
    assert "| Passed | 16 |" in report
    assert "| Failed | 2 |" in report
    assert "| Errors | 0 |" in report
    assert "| Skipped | 0 |" in report


def test_failure_details():
    summary = {
        "total": 1,
        "passed": 0,
        "failed": 1,
        "errors": 0,
        "skipped": 0,
        "failures": [
            {
                "test": "test_find_max_negative",
                "status": "FAILED",
                "message": "assert 0 == -1",
                "details": "AssertionError"
            }
        ]
    }

    report = build_report([], summary, "")

    assert "test_find_max_negative" in report
    assert "FAILED" in report
    assert "assert 0 == -1" in report
    assert "AssertionError" in report


def test_ai_review_included():
    ai_review = "The code contains logical bugs."

    report = build_report(
        [],
        empty_summary(),
        ai_review
    )

    assert ai_review in report
    assert "AI-generated analysis may contain inaccuracies." in report


def test_save_report(tmp_path):
    output_path = tmp_path / "reports" / "review.md"

    content = "# Test Report"

    saved_path = save_report(
        content,
        output_path
    )

    assert saved_path == output_path
    assert saved_path.exists()
    assert saved_path.read_text(encoding="utf-8") == content