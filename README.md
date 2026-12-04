# FastAPI + LangGraph Agent Backend

A minimal, production-shaped example of a ReAct-style agent built with
[LangGraph](https://github.com/langchain-ai/langgraph) and served over
[FastAPI](https://fastapi.tiangolo.com/).

## What's here

- **`app/agent.py`** — builds a LangGraph `create_react_agent` graph. Uses
  `ChatOpenAI` when `OPENAI_API_KEY` is set, otherwise falls back to a
  scripted fake model so the graph still runs end-to-end with no network
  access (handy for CI and local demos).
- **`app/tools.py`** — a small set of deterministic tools (calculator, time
  lookup, fact lookup) the agent can call.
- **`app/main.py`** — a FastAPI app exposing `/health` and `POST /chat`.
- **`tests/test_agent.py`** — unit tests for the tools and the end-to-end
  agent graph, all runnable offline.

## Running locally

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...   # optional — omit to run in offline demo mode
uvicorn app.main:app --reload
```

Then:

```bash
curl -X POST localhost:8000/chat -H 'Content-Type: application/json' \
  -d '{"message": "what is 12 * 7?"}'
```

## Running with Docker

```bash
docker build -t langgraph-agent-backend .
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-... langgraph-agent-backend
```

## Tests

```bash
pytest
```

## Why this exists

This is a scoped-down, standalone demo of the agent/backend patterns
(FastAPI, LangChain/LangGraph ReAct agents, tool calling, Docker) used in
production voice-AI and automation systems — built to be read end to end in
a few minutes rather than to be a full product.
