from src.test_runner import normalize_test_results
import subprocess
import pytest

from src.test_runner import run_tests


def create_xml(tmp_path, content):
    xml_path = tmp_path / "results.xml"

    xml_path.write_text(
        content,
        encoding="utf-8"
    )

    return xml_path


def test_all_passed(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_one" />
                <testcase name="test_two" />
            </testsuite>
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 2
    assert summary["passed"] == 2
    assert summary["failed"] == 0
    assert summary["errors"] == 0
    assert summary["skipped"] == 0
    assert summary["failures"] == []


def test_failed_test(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_one">
                    <failure message="assert 0 == -1">
                        AssertionError
                    </failure>
                </testcase>
            </testsuite>
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 1
    assert summary["passed"] == 0
    assert summary["failed"] == 1
    assert len(summary["failures"]) == 1

    failure = summary["failures"][0]

    assert failure["test"] == "test_one"
    assert failure["status"] == "FAILED"
    assert failure["message"] == "assert 0 == -1"
    assert failure["details"].strip() == "AssertionError"


def test_execution_error(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_one">
                    <error message="Setup failed">
                        RuntimeError
                    </error>
                </testcase>
            </testsuite>
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 1
    assert summary["errors"] == 1
    assert summary["failed"] == 0
    assert summary["failures"][0]["status"] == "ERROR"


def test_skipped_test(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_one">
                    <skipped message="Not applicable" />
                </testcase>
            </testsuite>
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 1
    assert summary["skipped"] == 1
    assert summary["passed"] == 0
    assert summary["failures"] == []


def test_empty_results(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite />
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 0
    assert summary["passed"] == 0
    assert summary["failed"] == 0
    assert summary["errors"] == 0
    assert summary["skipped"] == 0
    assert summary["failures"] == []


def test_mixed_results(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_passed" />

                <testcase name="test_failed">
                    <failure message="Assertion failed" />
                </testcase>

                <testcase name="test_error">
                    <error message="Runtime error" />
                </testcase>

                <testcase name="test_skipped">
                    <skipped />
                </testcase>
            </testsuite>
        </testsuites>
    """)

    summary = normalize_test_results(xml_path)

    assert summary["total"] == 4
    assert summary["passed"] == 1
    assert summary["failed"] == 1
    assert summary["errors"] == 1
    assert summary["skipped"] == 1
    assert len(summary["failures"]) == 2

def test_run_tests_timeout(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="pytest",
            timeout=1
        )

    monkeypatch.setattr(
        subprocess,
        "run",
        mock_run
    )

    result = run_tests("test_example.py", timeout=1)

    assert result["status"] == "TIMEOUT"
    assert result["exit_code"] is None
    assert result["xml_report"] is None
    assert "timeout" in result["stderr"]


def test_run_tests_execution_error(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    def mock_run(*args, **kwargs):
        raise OSError("Unable to start subprocess")

    monkeypatch.setattr(
        subprocess,
        "run",
        mock_run
    )

    result = run_tests("test_example.py")

    assert result["status"] == "EXECUTION_ERROR"
    assert result["exit_code"] is None
    assert result["xml_report"] is None
    assert "Unable to start subprocess" in result["stderr"]

def test_missing_xml(tmp_path):
    xml_path = tmp_path / "nonexistent.xml"

    with pytest.raises(
        RuntimeError,
        match="XML report not found"
    ):
        normalize_test_results(xml_path)


def test_corrupted_xml(tmp_path):
    xml_path = create_xml(tmp_path, """
        <testsuites>
            <testsuite>
                <testcase name="test_one">
    """)

    with pytest.raises(
        RuntimeError,
        match="Invalid XML report"
    ):
        normalize_test_results(xml_path)


def test_invalid_xml_structure(tmp_path):
    xml_path = create_xml(tmp_path, """
        <document>
            <item>Invalid report</item>
        </document>
    """)

    with pytest.raises(
        RuntimeError,
        match="Invalid JUnit XML structure"
    ):
        normalize_test_results(xml_path)