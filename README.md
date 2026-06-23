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

- main.py: supervisor entry point and routing display
- agents/: specialist agent implementations and guardrails
- src/demo.py: target source file for all specialist reviews

## License

This project is licensed under the [Apache License 2.0](LICENSE).

Copyright 2026 rkfshakti
