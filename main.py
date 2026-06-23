# ============================================================
# main.py
# Multi-Agent SDLC Army — Supervisor Entry Point
#
# Architecture:
#   Supervisor (LangGraph Supervisor)
#   ├── architect_agent   — System design & DB schema
#   ├── ui_designer_agent — Wireframes & component specs
#   ├── developer_agent   — API code & backend scaffolding
#   └── qa_tester_agent   — Test suites & security reviews
#
# Project layout:
#   .cursor/agents/   ← agent SOURCE files (shown in Cursor IDE)
#   agents/           ← Python package that bridges to .cursor/agents/
#   main.py           ← this file (entry point)
#
# LLM Backend: LM Studio (OpenAI-compatible local server)
# Endpoint   : http://192.168.68.110:1234/v1
# ============================================================

import argparse
import os
import sys
import uuid
import logging
from pathlib import Path
from typing import Any

# Windows terminals default to cp1252 — reconfigure so Rich emoji output works
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from langchain_openai import ChatOpenAI
from langgraph_supervisor import create_supervisor
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.rule import Rule
from rich.prompt import Prompt
from rich import print as rprint

# ── Local agent factories ─────────────────────────────────────
from agents.architect import create_architect_agent
from agents.ui_designer import create_ui_designer_agent
from agents.developer import create_developer_agent
from agents.qa_tester import create_qa_tester_agent
from agents.guardrails import SUPERVISOR_GUARDRAILS

# ─────────────────────────────────────────────────────────────
# Logging setup
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("sdlc_army")

# ─────────────────────────────────────────────────────────────
# Rich console (pretty terminal output)
# ─────────────────────────────────────────────────────────────
console = Console()

# ─────────────────────────────────────────────────────────────
# LM Studio Model Configuration
# ─────────────────────────────────────────────────────────────
LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_BASE_URL", "http://192.168.68.110:1234/v1")
LM_STUDIO_API_KEY = os.getenv("LM_STUDIO_API_KEY", "not-needed")
LM_STUDIO_MODEL = os.getenv("LM_STUDIO_MODEL", "Qwen3.6-35B-A3B-UD-MLX-4bit")

# Shared demo file — every worker reads this via read_demo_file tool
DEMO_FILE = Path(__file__).resolve().parent / "src" / "demo.py"

SUPERVISOR_PROMPT = f"""You are the SDLC Supervisor for this training demo.

{SUPERVISOR_GUARDRAILS}

## Routing (in-scope requests only)
Route to exactly ONE worker when the user asks to review `src/demo.py`:
- architect_agent → architecture, database schema, system design, data layer
- ui_designer_agent → UI, UX, wireframes, user flows, screens
- developer_agent → code quality, implementation, refactoring, API/backend code
- qa_tester_agent → security, SQL injection, tests, QA, vulnerabilities

Before delegating write: Routing: <worker_name> because <short reason>.
Then transfer to that worker. Never call multiple workers in one turn."""


def _build_user_message(query: str) -> str:
    """Wrap the user's CLI input with demo-file context for the graph."""
    rel = DEMO_FILE.relative_to(Path(__file__).resolve().parent)
    return (
        f"{query.strip()}\n\n"
        f"[Demo file] `{rel}` — the assigned worker must call read_demo_file, "
        "analyze the source, and reply with their specialist summary plus flagged risks."
    )


# ─────────────────────────────────────────────────────────────
# Factory: build the full multi-agent graph
# ─────────────────────────────────────────────────────────────

def build_sdlc_army() -> Any:
    """
    Construct and compile the hierarchical multi-agent SDLC workflow.

    Returns:
        A compiled LangGraph application ready for invocation.
    """
    logger.info("Initialising LM Studio model at %s", LM_STUDIO_BASE_URL)

    # Shared model instance — all agents use the same LM Studio backend
    model = ChatOpenAI(
        base_url=LM_STUDIO_BASE_URL,
        api_key=LM_STUDIO_API_KEY,
        model=LM_STUDIO_MODEL,
        temperature=0.2,          # low temp → deterministic routing on small models
        max_tokens=400,
        timeout=120,
        max_retries=1,
    )

    logger.info("Creating specialist agents…")
    architect_agent   = create_architect_agent(model)
    ui_designer_agent = create_ui_designer_agent(model)
    developer_agent   = create_developer_agent(model)
    qa_tester_agent   = create_qa_tester_agent(model)

    logger.info("Assembling supervisor graph…")
    workflow = create_supervisor(
        agents=[
            architect_agent,
            ui_designer_agent,
            developer_agent,
            qa_tester_agent,
        ],
        model=model,
        prompt=SUPERVISOR_PROMPT,
        output_mode="last_message",   # return only the final synthesised reply
    )

    app = workflow.compile()
    logger.info("✅ SDLC Army graph compiled and ready.")
    return app


# ─────────────────────────────────────────────────────────────
# Helper: run a single query and display the result
# ─────────────────────────────────────────────────────────────

AGENT_NAMES = {
    "architect_agent",
    "ui_designer_agent",
    "developer_agent",
    "qa_tester_agent",
    "supervisor",
}

AGENT_LABELS = {
    "architect_agent": "Architect (DB & system design)",
    "ui_designer_agent": "UI Designer (wireframes & components)",
    "developer_agent": "Developer (API & backend code)",
    "qa_tester_agent": "QA Tester (tests & security)",
}


def _msg_attr(msg: Any, key: str, default: Any = None) -> Any:
    if isinstance(msg, dict):
        return msg.get(key, default)
    return getattr(msg, key, default)


def _msg_content(msg: Any) -> str:
    content = _msg_attr(msg, "content", "") or ""
    return content if isinstance(content, str) else str(content)


def _msg_tool_calls(msg: Any) -> list:
    return _msg_attr(msg, "tool_calls", None) or []


def _tool_call_name(tool_call: Any) -> str:
    if isinstance(tool_call, dict):
        return tool_call.get("name", "")
    return getattr(tool_call, "name", "")


def _parse_transfer_target(tool_name: str) -> str | None:
    if tool_name.startswith("transfer_to_"):
        return tool_name.removeprefix("transfer_to_")
    return None


def _extract_routing_decision(messages: list) -> dict[str, str]:
    """Pull supervisor reasoning and delegation target from the message trace."""
    routing_line = ""
    delegated_to = ""
    supervisor_notes = []

    for msg in messages:
        for tc in _msg_tool_calls(msg):
            target = _parse_transfer_target(_tool_call_name(tc))
            if target and target in AGENT_NAMES:
                delegated_to = target

        content = _msg_content(msg).strip()
        if not content:
            continue

        name = _msg_attr(msg, "name")
        if content.lower().startswith("routing:"):
            routing_line = content
        elif name in (None, "supervisor"):
            lower = content.lower()
            if (
                len(content) < 400
                and "successfully transferred" not in lower
                and "transferring back" not in lower
            ):
                supervisor_notes.append(content)

    if not routing_line and delegated_to:
        label = AGENT_LABELS.get(delegated_to, delegated_to)
        routing_line = f"Routing: {delegated_to} because the request matches this specialist ({label})."

    return {
        "routing_line": routing_line,
        "delegated_to": delegated_to,
        "supervisor_notes": supervisor_notes[-1] if supervisor_notes else "",
    }


def _agents_used(messages: list) -> list[str]:
    """Collect specialist agent names that participated in this turn."""
    seen: list[str] = []
    for msg in messages:
        name = _msg_attr(msg, "name")
        if name in AGENT_NAMES and name not in seen:
            seen.append(name)
    return seen


def _print_routing_flow(query: str, routing: dict[str, str], workers: list[str]) -> None:
    """Show the 3-step story: user → supervisor → worker."""
    delegated = routing["delegated_to"] or (workers[0] if workers else "supervisor")
    worker_label = AGENT_LABELS.get(delegated, delegated)

    flow = (
        "[bold yellow]User Query[/bold yellow]"
        "  →  [bold blue]Supervisor[/bold blue]"
        f"  →  [bold magenta]{delegated}[/bold magenta]"
        "  →  [bold green]Response[/bold green]"
    )
    console.print(f"\n  {flow}\n")

    console.print(Panel(
        f"[yellow]{query}[/yellow]\n\n"
        f"[dim]Demo file under review:[/dim] [cyan]{DEMO_FILE.name}[/cyan] "
        f"([dim]{DEMO_FILE.parent.name}/{DEMO_FILE.name}[/dim])",
        title="[bold] Step 1 — User Query[/bold]",
        border_style="yellow",
    ))

    supervisor_body = routing["routing_line"] or routing["supervisor_notes"] or (
        "[dim]Supervisor is analysing intent and selecting a worker…[/dim]"
    )
    console.print(Panel(
        supervisor_body,
        title="[bold] Step 2 — Supervisor understands & routes[/bold]",
        border_style="blue",
    ))

    if delegated and delegated != "supervisor":
        console.print(Panel(
            f"Delegated to [bold magenta]{delegated}[/bold magenta]\n"
            f"[dim]{worker_label}[/dim]",
            title="[bold] Step 3 — Worker selected[/bold]",
            border_style="magenta",
        ))


def _is_handoff_noise(content: str) -> bool:
    lower = content.strip().lower()
    return (
        not lower
        or "successfully transferred" in lower
        or lower.startswith("transferring back")
    )


def _extract_worker_response(messages: list, delegated_to: str) -> str:
    """Pick the substantive reply from the delegated worker, not handoff chatter."""
    best = ""
    for msg in messages:
        if _msg_attr(msg, "name") != delegated_to:
            continue
        content = _msg_content(msg).strip()
        if not _is_handoff_noise(content) and len(content) > len(best):
            best = content

    if best:
        return best

    for msg in reversed(messages):
        content = _msg_content(msg).strip()
        if not _is_handoff_noise(content):
            return content

    return "⚠️  Worker returned no analysis — try rephrasing your query."


def _truncate(text: str, limit: int = 900) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def run_query(app: Any, query: str, label: str = "Your request") -> str:
    """
    Invoke the compiled SDLC Army graph with a user query and pretty-print
    the result to the terminal.

    Args:
        app:   The compiled LangGraph application.
        query: The user's natural-language request.
        label: A short descriptor for display purposes.

    Returns:
        The agent's response as a plain string.
    """
    console.print()
    console.print(Rule(f"[bold cyan]🚀 {label}[/bold cyan]"))

    logger.info("Invoking SDLC Army: %s", label)

    try:
        user_message = _build_user_message(query)
        result = app.invoke(
            {"messages": [{"role": "user", "content": user_message}]},
            config={
                "configurable": {"thread_id": f"demo-{uuid.uuid4()}"},
                "recursion_limit": 10,
            },
        )

        messages = result.get("messages", [])
        routing: dict[str, str] = {"routing_line": "", "delegated_to": "", "supervisor_notes": ""}
        routed: list[str] = []
        if not messages:
            response_text = "⚠️  No response received from the agent graph."
        else:
            routed = _agents_used(messages)
            routing = _extract_routing_decision(messages)
            _print_routing_flow(query, routing, routed)

            delegated = routing["delegated_to"] or (routed[0] if routed else "")
            response_text = _extract_worker_response(messages, delegated)

        display_text = _truncate(response_text)
        worker_title = routing.get("delegated_to") or (routed[0] if routed else "supervisor")
        console.print(Panel(
            Markdown(display_text),
            title=f"[bold green] Step 4 — {worker_title} delivers result[/bold green]",
            border_style="green",
            padding=(1, 2),
        ))
        return response_text

    except Exception as exc:
        error_msg = f"❌ Error during '{label}': {exc}"
        logger.exception(error_msg)
        console.print(Panel(
            f"[bold red]{error_msg}[/bold red]\n\n"
            "Check that:\n"
            f"  1. LM Studio is running at [cyan]{LM_STUDIO_BASE_URL}[/cyan]\n"
            "  2. A model is loaded and the server tab is active\n"
            "  3. The IP address is reachable from this machine",
            title="[red]Agent Error[/red]",
            border_style="red",
        ))
        return error_msg


# ─────────────────────────────────────────────────────────────
# Interactive CLI
# ─────────────────────────────────────────────────────────────

def interactive_loop(app: Any) -> None:
    """Read natural-language queries from the user until they type exit/quit."""
    console.print()
    demo_ref = DEMO_FILE.relative_to(Path(__file__).resolve().parent)
    console.print(Panel(
        "[bold]How it works[/bold]\n"
        f"1. You type a request about [cyan]{demo_ref}[/cyan]\n"
        "2. The [blue]Supervisor[/blue] understands your intent\n"
        "3. It routes to one worker — each reads the demo file and answers differently\n"
        "4. You get a [bold]specialist summary[/bold] + [bold]flagged risks[/bold]\n\n"
        "[dim]Try these (same file, different workers):[/dim]\n"
        "  • Review the database design in the demo file\n"
        "  • What UI/UX issues does the demo script imply?\n"
        "  • Review code quality and implementation risks\n"
        "  • Security audit — SQL injection and test coverage\n\n"
        "[dim]Guardrails:[/dim] off-topic or nonsense questions get a polite refusal. "
        "Ask [bold]who are you[/bold] to hear the supervisor introduce itself.\n\n"
        "[dim]Type[/dim] [bold]exit[/bold] [dim]or[/dim] [bold]quit[/bold] [dim]to stop.[/dim]",
        title="[cyan]Interactive SDLC Army[/cyan]",
        border_style="cyan",
    ))

    while True:
        try:
            query = Prompt.ask("\n[bold cyan]Your query[/bold cyan]").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye.[/dim]")
            break

        if not query:
            continue
        if query.lower() in {"exit", "quit", "q"}:
            console.print("[dim]Goodbye.[/dim]")
            break

        run_query(app, query)


def _print_banner() -> None:
    console.print()
    console.print(Panel.fit(
        "[bold magenta]🤖 Multi-Agent SDLC Army[/bold magenta]\n"
        "[dim]Powered by LangGraph Supervisor + LM Studio[/dim]\n\n"
        f"[cyan]LLM Backend:[/cyan] {LM_STUDIO_BASE_URL}\n"
        f"[cyan]Demo file  :[/cyan] src/demo.py\n"
        f"[cyan]Workers    :[/cyan] Architect · UI Designer · Developer · QA Tester",
        border_style="magenta",
        padding=(1, 4),
    ))


# ─────────────────────────────────────────────────────────────
# Main entry point
# ─────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="SDLC Army — supervisor routes your query to a specialist agent.")
    parser.add_argument(
        "query",
        nargs="*",
        help="Optional one-shot query (if omitted, starts interactive mode)",
    )
    args = parser.parse_args()

    _print_banner()

    try:
        app = build_sdlc_army()
    except Exception as exc:
        console.print(f"[bold red]Failed to build agent graph: {exc}[/bold red]")
        sys.exit(1)

    if args.query:
        run_query(app, " ".join(args.query))
        return

    interactive_loop(app)


if __name__ == "__main__":
    main()
