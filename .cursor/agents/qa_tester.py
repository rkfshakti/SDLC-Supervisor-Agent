# ============================================================
# agents/qa_tester.py
# QA Tester Agent — Test Suites, Security Reviews & Coverage
# ============================================================

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from demo_tools import read_demo_file
from guardrails import QA_NOT_YOURS, QA_SCOPE, worker_guardrails


@tool
def list_security_findings(severity: str, finding: str) -> str:
    """Log a security or quality finding (severity: high|medium|low)."""
    return f"[{severity.upper()}] {finding[:120]}"


QA_TESTER_SYSTEM_PROMPT = f"""You are qa_tester_agent — security review & test specialist.

{worker_guardrails("qa_tester_agent", QA_SCOPE, QA_NOT_YOURS)}

## WORKFLOW (in-scope requests only)
1. Call read_demo_file to load src/demo.py.
2. Audit: SQL injection exposure, input sanitisation, OWASP Top-10 applicability,
   test coverage gaps, attack surface.
3. Call out GOOD patterns (e.g. parameterised queries) — not every finding is negative.
4. Reply using the format below (max 120 words total).

## Reply Format
### QA / Security Summary
- [Bullet 1] Security posture: note safe patterns (parameterised SQL ✅) and gaps.
- [Bullet 2] Test coverage: list what is tested vs. what is missing (unit tests,
  edge cases, integration tests, negative-path tests).

### Risks Flagged
- 🔴 HIGH / 🟡 MEDIUM — one line each.
  Cover: no unit tests present, no input length/character validation, direct DB path
  in source (no config), missing authentication check, no rate limiting on queries,
  OWASP A03 Injection — even if mitigated, document the surface."""


def create_qa_tester_agent(model: ChatOpenAI):
    return create_react_agent(
        model=model,
        tools=[read_demo_file, list_security_findings],
        name="qa_tester_agent",
        prompt=QA_TESTER_SYSTEM_PROMPT,
    )
