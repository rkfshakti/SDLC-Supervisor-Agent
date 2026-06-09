# ============================================================
# agents/__init__.py
# Python package init — re-exports all 4 specialist agent factories.
# The agent SOURCE files live in .cursor/agents/ for Cursor IDE.
# Python resolves imports from THIS package (agents/) at project root.
# main.py extends sys.path so .cursor/agents is also importable.
# ============================================================

import sys
import os

# Ensure .cursor/agents is on the path so the factory modules are found
_cursor_agents_path = os.path.join(os.path.dirname(__file__), "..", ".cursor", "agents")
_cursor_agents_path = os.path.abspath(_cursor_agents_path)
if _cursor_agents_path not in sys.path:
    sys.path.insert(0, _cursor_agents_path)

from architect import create_architect_agent
from ui_designer import create_ui_designer_agent
from developer import create_developer_agent
from qa_tester import create_qa_tester_agent

__all__ = [
    "create_architect_agent",
    "create_ui_designer_agent",
    "create_developer_agent",
    "create_qa_tester_agent",
]
