from pathlib import Path
import json
import argparse
import sys
from src.health_check import check_ollama

from crewai import Crew, Process

from src.test_runner import (
    run_tests,
    normalize_test_results
)

from src.static_analysis import (
    analyze_code,
    normalize_results
)

from src.report_builder import (
    build_report,
    save_report
)

from src.agents import (
    create_code_analyst,
    create_security_reviewer,
    create_test_engineer,
    create_lead_reviewer
)

from src.tasks import (
    create_analysis_task,
    create_security_task,
    create_testing_task,
    create_lead_review_task
)

def parse_arguments():
    parser = argparse.ArgumentParser(
        description=(
            "AI-powered code reviewer combining "
            "multi-agent analysis, static analysis "
            "and unit testing."
        )
    )

    parser.add_argument(
        "--source",
        type=Path,
        default=Path("examples/buggy_code.py"),
        help="Path to the Python source file."
    )

    parser.add_argument(
        "--tests",
        type=Path,
        default=Path("tests/test_generated.py"),
        help="Path to the trusted pytest test file."
    )

    args = parser.parse_args()

    if not args.source.is_file():
        parser.error(f"Source file not found: {args.source}")

    if args.source.suffix.lower() != ".py":
        parser.error("Source file must be a Python file.")

    if not args.tests.is_file():
        parser.error(f"Test file not found: {args.tests}")

    if args.tests.suffix.lower() != ".py":
        parser.error("Test file must be a Python file.")

    return args


def main():
    args = parse_arguments()

    print("\n--- OLLAMA HEALTH CHECK ---\n")

    health_status = check_ollama()

    print("Ollama server is available.")

    for model in health_status["required_models"]:
        print(f"Required model available: {model}")

        file_path = args.source
        test_path = args.tests

        print(f"\nSource file: {file_path}")
        print(f"Test file: {test_path}")

        source_code = file_path.read_text(
            encoding="utf-8"
        )

        Path("reports").mkdir(exist_ok=True)

    # 1. Static analysis
    print("\n--- STATIC ANALYSIS ---\n")

    raw_results = analyze_code(str(file_path))
    static_findings = normalize_results(raw_results)

    static_report = json.dumps(
        static_findings,
        indent=2
    )

    Path("reports/static_analysis.json").write_text(
        static_report,
        encoding="utf-8"
    )

    print(static_report)

    print(
        f"\nStatic analysis completed: "
        f"{len(static_findings)} unique findings."
    )

    # 2. Unit test execution
    print("\n--- UNIT TEST EXECUTION ---\n")

    test_results = run_tests(str(test_path))

    Path("reports/test_results.json").write_text(
        json.dumps(test_results, indent=2),
        encoding="utf-8"
    )

    if (
        test_results["exit_code"] not in (0, 1)
        or not test_results["xml_report"]
    ):
        raise RuntimeError(
            f"Test execution incomplete: "
            f"{test_results['status']}"
        )

    # 3. Normalize test results
    test_summary = normalize_test_results(
        test_results["xml_report"]
    )

    test_report = json.dumps(
        test_summary,
        indent=2
    )

    Path("reports/test_summary.json").write_text(
        test_report,
        encoding="utf-8"
    )

    print(test_report)

    # 4. Agent creation
    analyst = create_code_analyst()
    security_reviewer = create_security_reviewer()
    test_engineer = create_test_engineer()
    lead_reviewer = create_lead_reviewer()

    # 5. Task creation
    analysis_task = create_analysis_task(
        analyst,
        source_code
    )

    security_task = create_security_task(
        security_reviewer,
        source_code,
        static_report
    )

    testing_task = create_testing_task(
        test_engineer,
        source_code,
        str(file_path)
    )

    lead_review_task = create_lead_review_task(
        lead_reviewer,
        source_code,
        analysis_task,
        security_task,
        testing_task,
        static_report,
        test_report
    )

    # 6. Crew configuration
    crew = Crew(
        agents=[
            analyst,
            security_reviewer,
            test_engineer,
            lead_reviewer
        ],
        tasks=[
            analysis_task,
            security_task,
            testing_task,
            lead_review_task
        ],
        process=Process.sequential,
        verbose=True
    )

    # 7. AI execution
    print("\n--- AI CODE REVIEW ---\n")

    result = crew.kickoff()

    ai_review = result.raw

    # 8. Build final report
    print("\n--- BUILDING FINAL REPORT ---\n")

    final_report = build_report(
        static_findings,
        test_summary,
        ai_review
    )

    report_path = save_report(final_report)

    # 9. Display final report
    print("\n--- FINAL CODE REVIEW ---\n")

    print(final_report)

    print(f"\nReport saved to {report_path}")


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print(
            "\nExecution interrupted by user.",
            file=sys.stderr
        )
        sys.exit(130)

    except Exception as error:
        print(
            f"\nERROR: {error}",
            file=sys.stderr
        )
        sys.exit(1)