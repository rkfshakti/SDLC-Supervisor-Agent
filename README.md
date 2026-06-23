# SDLC Supervisor Agent Demo

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

A practical multi-agent demo where one Supervisor delegates each request to exactly one specialist:

- Architect Agent: system design and data layer
- UI Designer Agent: UX and interface flow
- Developer Agent: code quality and implementation
- QA Tester Agent: security and test coverage

This project helps users quickly understand how supervisor-agent orchestration works in real code.

## Why This Repo Is Useful

- Clear delegation flow that users can observe live
- Prompt guardrails for scope control
- Specialist outputs with focused risk flags
- Simple local demo using LM Studio (OpenAI-compatible endpoint)

## Architecture

```mermaid
flowchart LR
  U[User Query] --> S[Supervisor Agent]
  S -->|Architecture or DB| A[architect_agent]
  S -->|UI or UX| UI[ui_designer_agent]
  S -->|Code or Backend| D[developer_agent]
  S -->|Security or Tests| Q[qa_tester_agent]
  A --> R[Specialist Response]
  UI --> R
  D --> R
  Q --> R
```

## Prerequisites

- Python 3.10+
- LM Studio running with one loaded model
- OpenAI-compatible endpoint reachable, for example http://127.0.0.1:1234/v1

## Quick Start

1. Install dependencies
2. Run interactive mode

```bash
pip install -r requirements.txt
python main.py
```

## One-Shot Mode

```bash
python main.py "Review SQL injection exposure and test gaps in src/demo.py"
```

## Docker

Build and run:

```bash
docker build -t langgraph-sdlc-supervisor-demo .
docker run --rm -it \
  -e LM_STUDIO_BASE_URL=http://192.168.68.110:1234/v1 \
  -e LM_STUDIO_API_KEY= \
  -e LM_STUDIO_MODEL=qwen3.5-4b \
  langgraph-sdlc-supervisor-demo
```

Or with compose:

```bash
docker compose up --build
```

## Pip Install Option

Install from local source:

```bash
pip install .
sdlc-supervisor
```

Install from GitHub:

```bash
pip install git+https://github.com/<your-username>/<your-repo-name>.git
sdlc-supervisor
```

## Demo Prompts

- Review database schema and architecture tradeoffs in src/demo.py
- Propose UI flow and screens this CLI demo implies
- Review code quality, structure, and backend improvements in src/demo.py
- Run security and test coverage audit for src/demo.py
- Tell me a cricket joke

## Troubleshooting

### Cannot connect to LM Studio

- Ensure LM Studio server is running
- Ensure endpoint contains /v1
- Ensure a model is loaded in LM Studio

### Docker cannot reach LM Studio

Use the network endpoint in the container environment variable:

- LM_STUDIO_BASE_URL=http://192.168.68.110:1234/v1

## Project Structure

```
.
├── main.py                  # Supervisor entry point — compiles the LangGraph and runs the REPL
├── agents/                  # Python package imported at runtime
│   ├── architect.py         # System design & DB schema specialist
│   ├── ui_designer.py       # UX / wireframe specialist
│   ├── developer.py         # Code quality & backend specialist
│   ├── qa_tester.py         # Security & test coverage specialist
│   ├── demo_tools.py        # Shared read_demo_file tool
│   └── guardrails.py        # Shared prompt guardrails for all agents
├── src/demo.py              # Target file all specialists review
└── .cursor/agents/          # IDE-facing copies (Cursor) — not imported at runtime
```

---

## Using This Pattern in Your IDE

This project ships **IDE agent definitions** (`.cursor/agents/`) alongside the runtime
Python package (`agents/`). They mirror each other — run the full supervisor via
`python main.py`, or invoke any specialist directly from your editor.

### How routing works

When you send a message, the Supervisor reads your intent and routes to exactly one worker:

```
User message
      │
      ▼
 Supervisor   ← guardrails.py decides which agent owns the topic
      │
  ┌───┴────────────────────────────────────────────┐
  ▼                ▼                ▼               ▼
architect      ui_designer      developer       qa_tester
DB / schema    screens / UX     code quality    security / tests
```

Each worker has an explicit **scope** string and a **"not yours"** rejection block in
`guardrails.py`, so the wrong specialist never answers.

---

### Cursor IDE

`.cursor/agents/` is detected automatically. Each `.py` file becomes an agent invokable
via `@agent_name` in chat. Files use bare imports (`from demo_tools import ...`) because
Cursor resolves them from the same folder — they are **not** part of the runtime package.

| Intent | Cursor chat prompt |
|---|---|
| Database / architecture review | `@architect_agent review the schema in src/demo.py` |
| UI / UX analysis | `@ui_designer_agent what screens does this CLI imply?` |
| Code quality | `@developer_agent review code quality and backend risks` |
| Security / tests | `@qa_tester_agent run a security and test coverage audit` |
| Supervisor intro | `who are you` (supervisor answers directly, no `@`) |

---

### VS Code (GitHub Copilot)

Create `.vscode/<agent>.instructions.md` files, paste each agent's system prompt, and
scope with an `applyTo` front-matter pattern:

```markdown
---
applyTo: "src/**"
---
You are architect_agent — system design & database specialist.
Only answer questions about DB schema, system boundaries, and deployment constraints.
For anything else reply: "I don't have this knowledge in my role."
```

Copilot Chat applies the right instruction file based on the active file context, achieving
the same intent-based routing without any code changes.

---

### Any OpenAI-compatible IDE or tool

The agents are plain `create_react_agent` instances. Expose any specialist as a REST
endpoint using `langserve`:

```python
from fastapi import FastAPI
from langserve import add_routes
from agents.architect import create_architect_agent
from langchain_openai import ChatOpenAI

app = FastAPI()
model = ChatOpenAI(
    base_url="http://192.168.68.110:1234/v1",
    api_key="not-needed",
    model="Qwen3.6-35B-A3B-UD-MLX-4bit",
)
add_routes(app, create_architect_agent(model), path="/architect")
```

Point your IDE's agent/tool config at `http://localhost:8000/architect/invoke`.

---

### Adding a new specialist

1. Copy any existing file in `agents/` as a template.
2. Add scope constants (`MY_SCOPE`, `NOT_MINE`) to `guardrails.py`.
3. Export the factory from `agents/__init__.py`.
4. Pass the new agent to `create_supervisor(...)` in `main.py`.
5. Mirror the file in `.cursor/agents/` (bare imports) for IDE use.

---

## License

This project is licensed under the [Apache License 2.0](LICENSE).

Copyright 2026 rkfshakti
