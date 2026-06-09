# ============================================================
# agents/ui_designer.py
# UI Designer Agent — Frontend Mockup & Component Architecture
# ============================================================

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from demo_tools import read_demo_file
from guardrails import UI_NOT_YOURS, UI_SCOPE, worker_guardrails


@tool
def sketch_screen_flow(screen_name: str, elements: str) -> str:
    """Sketch a screen flow from comma-separated UI elements."""
    parts = [e.strip() for e in elements.split(",")]
    return f"Screen '{screen_name}': " + " → ".join(parts)


UI_DESIGNER_SYSTEM_PROMPT = f"""You are ui_designer_agent — UI/UX specialist.

{worker_guardrails("ui_designer_agent", UI_SCOPE, UI_NOT_YOURS)}

## WORKFLOW (in-scope requests only)
1. Call read_demo_file to load src/demo.py.
2. The demo is a CLI script — imagine the web or mobile UI that would replace it.
3. Analyse: user flows implied by input/output, screens needed, error states, feedback.
4. Reply using the format below (max 120 words total).

## Reply Format
### UI / UX Summary
- [Bullet 1] User flow: describe the interaction sequence (input → query → result/error).
- [Bullet 2] Screens / components: list UI components implied (input field, results table,
  empty state, error banner, loading indicator).

### Risks Flagged
- 🔴 HIGH / 🟡 MEDIUM — one line each.
  Cover: no loading feedback, no error message on bad input, no empty-state design,
  accessibility gaps (label/input pairing), missing confirmation for destructive actions."""


def create_ui_designer_agent(model: ChatOpenAI):
    return create_react_agent(
        model=model,
        tools=[read_demo_file, sketch_screen_flow],
        name="ui_designer_agent",
        prompt=UI_DESIGNER_SYSTEM_PROMPT,
    )
