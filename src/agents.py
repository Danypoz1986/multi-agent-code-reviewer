from crewai import Agent
from src.config import get_llm


def create_code_analyst():
    return Agent(
        role="Python Code Analyst",
        goal=(
            "Identify bugs, logical errors and "
            "code quality issues in Python source code."
        ),
        backstory=(
            "You are an experienced Python software developer "
            "specialized in code review, debugging and clean code."
        ),
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

def create_security_reviewer():
    return Agent(
        role="Python Security Reviewer",
        goal=(
            "Identify security vulnerabilities, unsafe operations "
            "and missing input validation in Python source code."
        ),
        backstory=(
            "You are a cybersecurity specialist experienced "
            "in secure software development and Python security."
        ),
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

def create_test_engineer():
    return Agent(
        role="Python Test Engineer",
        goal=(
            "Generate accurate and executable unit tests "
            "using the pytest framework."
        ),
        backstory=(
            "You are a software quality assurance engineer "
            "specialized in Python testing, edge cases "
            "and regression testing."
        ),
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

def create_lead_reviewer():
    return Agent(
        role="Lead Code Reviewer",
        goal=(
            "Consolidate and critically evaluate code analysis, "
            "security findings and generated unit tests."
        ),
        backstory=(
            "You are a senior software engineer experienced "
            "in software architecture, cybersecurity, "
            "quality assurance and technical documentation."
        ),
        llm=get_llm("qwen2.5-coder:7b"),
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )


