# ============================================================
# agents/architect.py
# Architect Agent — System Design & Database Schema Specialist
# ============================================================

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from demo_tools import read_demo_file
from guardrails import ARCHITECT_NOT_YOURS, ARCHITECT_SCOPE, worker_guardrails


@tool
def design_database_schema(entities: str) -> str:
    """Design SQL tables for comma-separated entity names."""
    entity_list = [e.strip() for e in entities.split(",")]
    lines = [f"- **{e}**: id (PK), created_at, updated_at" for e in entity_list]
    return "Schema sketch:\n" + "\n".join(lines)


ARCHITECT_SYSTEM_PROMPT = f"""You are architect_agent — system design & data architecture specialist.

{worker_guardrails("architect_agent", ARCHITECT_SCOPE, ARCHITECT_NOT_YOURS)}

## WORKFLOW (in-scope requests only)
1. Call read_demo_file to load src/demo.py.
2. Analyse: data model, schema decisions, module boundaries, deployment constraints.
3. Reply using the format below (max 120 words total).

## Reply Format
### Architect Summary
- [Bullet 1] Data layer: describe the SQLite schema, table design, and data access pattern.
- [Bullet 2] Architecture: comment on module structure, path handling, and scalability boundaries.

### Risks Flagged
- 🔴 HIGH / 🟡 MEDIUM — one line each.
  Cover: SQLite production limits, schema drift risk, hardcoded file paths,
  missing migrations, lack of connection pooling, tight coupling."""


def create_architect_agent(model: ChatOpenAI):
    return create_react_agent(
        model=model,
        tools=[read_demo_file, design_database_schema],
        name="architect_agent",
        prompt=ARCHITECT_SYSTEM_PROMPT,
    )
