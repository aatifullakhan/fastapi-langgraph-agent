"""Sample tools exposed to the ReAct agent.

Each tool is a small, deterministic function so the agent's behaviour is easy
to reason about and to unit test without hitting any external network calls.
"""
from __future__ import annotations

import datetime as _dt

from langchain_core.tools import tool


@tool
def get_current_time() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return _dt.datetime.utcnow().isoformat() + "Z"


@tool
def calculator(expression: str) -> str:
    """Evaluate a simple arithmetic expression, e.g. '2 + 2 * 3'.

    Only digits, parentheses and + - * / . are allowed, so this cannot be
    used to execute arbitrary code.
    """
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "error: expression contains unsupported characters"
    try:
        # Safe because `allowed` has already stripped out anything but
        # arithmetic characters.
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as exc:  # noqa: BLE001 - surface the error to the agent
        return f"error: {exc}"


@tool
def lookup_fact(topic: str) -> str:
    """Look up a short fact about one of a small set of known topics.

    This stands in for a real knowledge-base or search tool call so the
    agent's tool-calling loop can be exercised offline.
    """
    facts = {
        "langgraph": "LangGraph is a library for building stateful, "
        "multi-step agents as graphs of nodes and edges on top of LangChain.",
        "fastapi": "FastAPI is a Python web framework for building APIs, "
        "built on Starlette and Pydantic, with automatic OpenAPI docs.",
        "whisper": "Whisper is OpenAI's speech-to-text model family, "
        "available in several sizes trading off speed for accuracy.",
    }
    return facts.get(topic.lower(), f"No local fact found for '{topic}'.")


ALL_TOOLS = [get_current_time, calculator, lookup_fact]
