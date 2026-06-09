# ============================================================
# agents/developer.py
# Developer Agent — Code Logic, Functions & Backend Components
# ============================================================

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from demo_tools import read_demo_file
from guardrails import DEVELOPER_NOT_YOURS, DEVELOPER_SCOPE, worker_guardrails


@tool
def suggest_code_improvement(function_name: str, issue: str) -> str:
    """Record a concrete code improvement for a function in the demo file."""
    return f"Improvement for {function_name}: {issue[:120]}"


DEVELOPER_SYSTEM_PROMPT = f"""You are developer_agent — backend implementation specialist.

{worker_guardrails("developer_agent", DEVELOPER_SCOPE, DEVELOPER_NOT_YOURS)}

## WORKFLOW (in-scope requests only)
1. Call read_demo_file to load src/demo.py.
2. Review: code structure, function design, patterns used, what is done well.
3. Identify implementation risks: error handling, resource management, maintainability.
4. Reply using the format below (max 120 words total).

## Reply Format
### Developer Summary
- [Bullet 1] Code structure: describe module layout, functions, and patterns used.
- [Bullet 2] Implementation quality: highlight what is done well (e.g. parameterised queries,
  context managers, type hints, docstrings).

### Risks Flagged
- 🔴 HIGH / 🟡 MEDIUM — one line each.
  Cover: missing input validation, no error handling on DB calls, resource leaks
  (connection not closed on exception paths), hardcoded DB path, no logging,
  lack of unit tests, missing __all__ / public API boundary."""


def create_developer_agent(model: ChatOpenAI):
    return create_react_agent(
        model=model,
        tools=[read_demo_file, suggest_code_improvement],
        name="developer_agent",
        prompt=DEVELOPER_SYSTEM_PROMPT,
    )
