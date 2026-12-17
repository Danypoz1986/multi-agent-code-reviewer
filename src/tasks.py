from crewai import Task


def create_analysis_task(agent, source_code):
    return Task(
        description=(
            "Review the following Python source code.\n"
            "Identify logical bugs and incorrect behavior.\n"
            "Consider empty inputs, negative numbers, "
            "boundary values and unexpected input types.\n"
            "Distinguish confirmed bugs from possible improvements.\n"
            "Explain the root cause of each bug.\n"
            "Preserve intended functionality when suggesting fixes.\n"
            "Do not rewrite the entire source code.\n"
            "Keep the analysis under 250 words.\n\n"
            f"Source code:\n{source_code}"
        ),
        expected_output=(
            "A concise list of logical bugs, "
            "root causes and suggested fixes."
        ),
        agent=agent,
        output_file="reports/analysis.md"
    )


def create_security_task(agent, source_code, static_report):
    return Task(
        description=(
            "Review the source code for security vulnerabilities.\n"
            "Use static analysis findings as supporting evidence.\n"
            "Explain the security impact of each vulnerability.\n"
            "Recommend mitigations that preserve functionality.\n"
            "Do not retain insecure fallback values.\n"
            "Keep the report under 200 words.\n\n"
            f"Source code:\n{source_code}\n\n"
            f"Static analysis findings:\n{static_report}"
        ),
        expected_output=(
            "A concise security analysis with "
            "contextual risks and recommended mitigations."
        ),
        agent=agent,
        context=[],
        output_file="reports/security.md"
    )


def create_testing_task(agent, source_code, source_path):
    return Task(
        description=(
            "Generate pytest unit tests for the Python code below.\n"
            "Cover normal inputs, empty inputs, negative numbers, "
            "boundary values and invalid inputs where applicable.\n"
            "Include tests that expose logical bugs.\n"
            "Do not assume undocumented requirements.\n"
            f"Import the functions from the source file: {source_path}.\n"
            "Use an appropriate Python import strategy.\n"
            "Do not execute unsafe expressions or system commands.\n"
            "Return only Python code without Markdown fences.\n\n"
            f"Source code:\n{source_code}"
        ),
        expected_output="Valid Python pytest test code.",
        agent=agent,
        context=[],
        output_file="reports/generated_tests.txt"
    )


def create_lead_review_task(
    agent,
    source_code,
    analysis_task,
    security_task,
    testing_task,
    static_report,
    test_report
):
    return Task(
        description=(
            "Critically evaluate the previous agent outputs.\n"
            "Prioritize actual execution evidence over AI claims.\n"
            "Explain the root cause of every failed test.\n"
            "Check whether test expectations are justified.\n"
            "Distinguish executed tests from proposed tests.\n"
            "Reject incorrect findings and unsafe fixes.\n"
            "Preserve intended functionality.\n"
            "Do not reproduce raw evidence or full source code.\n"
            "Keep the analysis under 350 words.\n\n"
            f"Original source code:\n{source_code}\n\n"
            f"Static analysis findings:\n{static_report}\n\n"
            f"Actual pytest results:\n{test_report}"
        ),
        expected_output=(
            "A concise Markdown analysis containing:\n"
            "### Executive Summary\n"
            "### Logical Bug Analysis\n"
            "### Security Risk Assessment\n"
            "### Test Failure Analysis\n"
            "### Prioritized Recommendations"
        ),
        agent=agent,
        context=[
            analysis_task,
            security_task,
            testing_task
        ],
        output_file="reports/ai_review.md"
    )