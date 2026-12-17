from pathlib import Path


def build_report(static_findings, test_summary, ai_review):
    lines = [
        "# Multi-Agent Code Review",
        "",
        "## Verified Static Analysis Evidence",
        "",
        f"Total findings: {len(static_findings)}",
        ""
    ]

    if not static_findings:
        lines.append("No static analysis findings detected.")

    for finding in static_findings:
        lines.extend([
            f"### Finding — Line {finding['line']}",
            "",
            f"- **Message:** {finding['message']}",
            f"- **Tool severity:** {finding['severity']}",
            f"- **Confidence:** {finding['confidence']}",
            f"- **Tools:** {', '.join(finding['tools'])}",
            f"- **Rules:** {', '.join(finding['rules'])}",
            ""
        ])

    lines.extend([
        "## Verified Unit Test Results",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Total | {test_summary['total']} |",
        f"| Passed | {test_summary['passed']} |",
        f"| Failed | {test_summary['failed']} |",
        f"| Errors | {test_summary['errors']} |",
        f"| Skipped | {test_summary['skipped']} |",
        "",
        "### Test Failure Details",
        ""
    ])

    if not test_summary["failures"]:
        lines.append("No test failures or errors reported.")

    for failure in test_summary["failures"]:
        lines.extend([
            f"#### {failure['test']}",
            "",
            f"**Status:** {failure['status']}",
            "",
            "```text",
            failure["message"],
            "",
            failure["details"],
            "```",
            ""
        ])

    lines.extend([
        "---",
        "",
        "## AI Analysis and Recommendations",
        "",
        "> AI-generated analysis may contain inaccuracies.",
        "> Verify recommendations against the source code",
        "> and the evidence above.",
        "",
        ai_review.strip(),
        ""
    ])

    return "\n".join(lines)


def save_report(report, output_path="reports/code_review.md"):
    path = Path(output_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        report,
        encoding="utf-8"
    )

    return path