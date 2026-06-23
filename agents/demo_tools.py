"""Shared tool for loading src/demo.py during specialist analysis."""

from pathlib import Path

from langchain_core.tools import tool


DEMO_FILE = Path(__file__).resolve().parent.parent / "src" / "demo.py"


@tool
def read_demo_file() -> str:
    """Load src/demo.py so workers can inspect source before responding."""
    if not DEMO_FILE.is_file():
        return (
            f"ERROR: demo file not found at {DEMO_FILE}\n"
            "Check that src/demo.py exists in the project root."
        )

    source = DEMO_FILE.read_text(encoding="utf-8")
    lines = source.splitlines()
    return (
        f"# File: {DEMO_FILE.name} ({len(lines)} lines)\n"
        f"# Full path: {DEMO_FILE}\n\n"
        f"{source}"
    )
