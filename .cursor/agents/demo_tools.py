# ============================================================
# demo_tools.py — shared tool: loads src/demo.py for all workers
# ============================================================
#
# File layout (relative to project root  "Day 7/"):
#   Day 7/
#     src/demo.py          ← the demo file we read
#     .cursor/agents/      ← THIS file lives here
#
# Path resolution from .cursor/agents/demo_tools.py:
#   __file__             = Day 7/.cursor/agents/demo_tools.py
#   .parent              = Day 7/.cursor/agents/
#   .parent.parent       = Day 7/.cursor/
#   .parent.parent.parent = Day 7/             ← project root ✅
#   / "src" / "demo.py"  = Day 7/src/demo.py  ✅
# ============================================================

from pathlib import Path

from langchain_core.tools import tool

# Resolve from .cursor/agents/ → up two levels → project root → src/demo.py
DEMO_FILE = Path(__file__).resolve().parent.parent.parent / "src" / "demo.py"


@tool
def read_demo_file() -> str:
    """
    Load the training demo source file (src/demo.py) for review.
    Call this FIRST before analyzing architecture, code, security, or UX.
    Returns the full file contents with path header.
    """
    if not DEMO_FILE.is_file():
        return (
            f"ERROR: demo file not found at {DEMO_FILE}\n"
            "Check that src/demo.py exists in the project root."
        )

    source = DEMO_FILE.read_text(encoding="utf-8")
    lines = source.splitlines()
    return (
        f"# File: {DEMO_FILE.name}  ({len(lines)} lines)\n"
        f"# Full path: {DEMO_FILE}\n\n"
        f"{source}"
    )
