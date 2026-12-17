# Multi-Agent Code Reviewer

A local AI-powered Python code review system that combines multi-agent collaboration, static analysis, automated testing and structured report generation.

## Overview

This project explores how Large Language Models (LLMs) can assist software development and quality assurance by combining AI-generated insights with deterministic evidence from established software analysis tools.

The system uses CrewAI to orchestrate four specialized AI agents, running locally through Ollama without requiring paid cloud-based LLM APIs.

## Key Features

- Multi-agent code review with four specialized AI agents.
- Local LLM inference using Qwen 2.5 Coder.
- Static code and security analysis using Bandit and Ruff.
- Deduplication of overlapping static analysis findings.
- Automated execution of trusted pytest tests.
- JUnit XML parsing and structured test result normalization.
- AI-assisted unit test generation.
- Markdown report generation.
- Ollama server and model availability checks.
- Command-line interface with configurable source and test files.
- Timeout and exception handling.
- 35 automated unit tests for the application components.

## Architecture

```mermaid
flowchart TD
    A[Python Source and Trusted Tests] --> B[CLI Validation]
    B --> C[Ollama Health Check]
    C --> D[Static Analysis]
    D --> E[Bandit and Ruff]
    E --> F[Normalized Findings]
    F --> G[Pytest Execution]
    G --> H[JUnit XML Parsing]

    H --> I

    subgraph CrewAI[CrewAI Sequential Multi-Agent Review]
        direction TB
        I[Code Analyst - Qwen 3B] --> J[Security Reviewer - Qwen 3B]
        J --> K[Test Engineer - Qwen 3B]
        K --> L[Lead Reviewer - Qwen 7B]
    end

    L --> M[Report Builder]
    F --> M
    H --> M
    M --> N[Final Markdown Report]
```

## AI Agents

| Agent | Model | Responsibility |
|---|---|---|
| Code Analyst | Qwen 2.5 Coder 3B | Identifies logical bugs and incorrect behavior |
| Security Reviewer | Qwen 2.5 Coder 3B | Evaluates vulnerabilities and security risks |
| Test Engineer | Qwen 2.5 Coder 3B | Generates proposed pytest unit tests |
| Lead Reviewer | Qwen 2.5 Coder 7B | Consolidates and critically evaluates findings |

The agents are orchestrated using CrewAI's sequential execution process.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| CrewAI | Multi-agent orchestration |
| LiteLLM | LLM integration support |
| Ollama | Local LLM inference |
| Qwen 2.5 Coder | Code-oriented language models |
| Bandit | Python security analysis |
| Ruff | Static code analysis |
| Pytest | Automated testing |
| JSON / XML | Structured data processing |
| Markdown | Report generation |
| Git | Version control |

## Project Structure

```
multi-agent-code-reviewer/
├── docs/
├── examples/
│   └── buggy_code.py
├── src/
│   ├── __init__.py
│   ├── agents.py
│   ├── config.py
│   ├── health_check.py
│   ├── report_builder.py
│   ├── static_analysis.py
│   ├── tasks.py
│   └── test_runner.py
├── tests/
│   ├── test_generated.py
│   └── unit/
│       ├── test_health_check.py
│       ├── test_report_builder.py
│       ├── test_static_analysis.py
│       └── test_test_runner.py
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

The `reports/` directory is created during execution and excluded from version control.

## Installation

### Prerequisites

- Python 3.12
- Git
- Ollama
- Sufficient RAM and storage for the local language models

A compatible GPU is recommended but not required.

> **Note:** The project has been tested on Windows.
> Linux and macOS compatibility has not been verified.

### Clone the Repository

```bash
git clone https://github.com/Danypoz1986/multi-agent-code-reviewer.git
cd multi-agent-code-reviewer
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Install Local Language Models

Install Ollama from https://ollama.com and download the required models:

```bash
ollama pull qwen2.5-coder:3b
ollama pull qwen2.5-coder:7b
```

Make sure the Ollama server is running before starting the application.

## Usage

Run the default demonstration:

```bash
python main.py
```

Specify a custom Python source file and a corresponding trusted test file:

```bash
python main.py --source examples/buggy_code.py --tests tests/test_generated.py
```

Display available command-line options:

```bash
python main.py --help
```

The final review is saved to:

```
reports/code_review.md
```

Additional intermediate reports are generated in JSON, XML, Markdown and plain text formats.

## Testing

Run the application's unit test suite:

```bash
python -m pytest tests/unit -v
```

Development test results:

| Component | Passed |
|---|---:|
| Static Analysis | 12 |
| Test Runner | 11 |
| Report Builder | 7 |
| Health Check | 5 |
| **Total** | **35/35** |

The unit tests cover normal behavior, error conditions, subprocess failures, timeouts, malformed JSON, invalid XML and unavailable LLM services.

Mocking is used to test external service interactions without requiring actual LLM inference.

## Demonstration Results

The repository includes an intentionally defective Python module containing logical bugs and security vulnerabilities.

During development, the review pipeline produced the following results:

| Metric | Result |
|---|---:|
| Unique static analysis findings | 2 |
| Executed demonstration tests | 18 |
| Passed demonstration tests | 16 |
| Failed demonstration tests | 2 |

The identified security findings include:

- A hardcoded password.
- Unsafe use of Python's `eval()` function.

The failed demonstration tests expose incorrect behavior when finding the maximum value of an empty list or a list containing only negative numbers.

The expected behavior for empty inputs depends on the intended function contract.

The demonstration failures are intentional and are separate from the application's own unit test suite.

[View the generated demonstration report](docs/sample_report.md)

## Evidence-Based Reporting

A central design decision is to separate tool-generated evidence from AI-generated interpretation.

The final report contains:

1. Static analysis findings.
2. Actual unit test execution results.
3. Test failure details.
4. AI-generated analysis and recommendations.

The deterministic report builder preserves the findings and test results independently of the language model's interpretation.

## Security and Limitations

This project is an experimental code review assistant, not a replacement for professional security auditing or human code review.

- Local language models may produce inaccurate findings or incorrect recommendations.
- Static analysis cannot identify every possible vulnerability.
- Generated tests may contain unjustified assumptions.
- AI-generated tests are not automatically executed.
- Only trusted source code and test files should be used for test execution.
- Test execution is not sandboxed.
- Inference performance depends on available hardware and model size.
- Local inference does not by itself guarantee complete application-level privacy.
- The current implementation focuses on individual Python source files.

## Development Environment

The project was developed and tested using:

- Windows
- Python 3.12.10
- Intel Core i7-8750H
- 16 GB RAM
- NVIDIA GeForce GTX 1060 with 6 GB VRAM

## Learning Objectives

This project was developed to explore practical applications of:

- AI-assisted software engineering.
- Multi-agent systems.
- Local language models.
- Software testing and quality assurance.
- Static code and security analysis.
- Evidence-based AI workflows.
- Modular Python application architecture.
- Error handling and external tool integration.

## Author

Daniel Pozzoli

Bachelor of Business Administration — Business Information Technology, Laurea University of Applied Sciences.