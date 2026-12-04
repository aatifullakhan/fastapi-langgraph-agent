"""Builds a LangGraph ReAct agent backed by a chat model.

Model selection: uses ChatGroq when GROQ_API_KEY is set (free tier, fast),
ChatOpenAI when OPENAI_API_KEY is set, and otherwise falls back to a
deterministic fake model so the graph can be built, inspected and
unit-tested without any network access or API key.
"""
from __future__ import annotations

import os

from langgraph.prebuilt import create_react_agent

from app.tools import ALL_TOOLS

SYSTEM_PROMPT = (
    "You are a concise technical assistant. Use the available tools when "
    "they help answer the question (arithmetic, the current time, or a "
    "short fact lookup). Otherwise answer directly. Keep answers short."
)

def _make_offline_demo_model():
    """Build a minimal stand-in chat model used when no API key is set.
    It's a real `BaseChatModel` (so it's a `Runnable` and works with
    `create_react_agent`), but never makes a network call: it always
    answers directly rather than calling a tool, so the ReAct loop
    terminates immediately with a canned reply. Swap this out by setting
    GROQ_API_KEY or OPENAI_API_KEY.
    """
    from langchain_core.language_models.chat_models import BaseChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    class OfflineDemoChatModel(BaseChatModel):
        def bind_tools(self, _tools, **_kwargs):
            return self

        def _generate(self, _messages, stop=None, run_manager=None, **_kwargs) -> ChatResult:
            message = AIMessage(
                content="(offline demo mode: set GROQ_API_KEY or OPENAI_API_KEY for real answers)"
            )
            return ChatResult(generations=[ChatGeneration(message=message)])

        @property
        def _llm_type(self) -> str:
            return "offline-demo"

    return OfflineDemoChatModel()

def _build_model():
    """Return a chat model: ChatGroq if GROQ_API_KEY is set, ChatOpenAI if
    OPENAI_API_KEY is set, otherwise a scripted fake model so the agent
    graph still runs in tests and demos without network access."""
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0
        )

    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)

    return _make_offline_demo_model()

def build_agent():
    """Compile and return the LangGraph ReAct agent graph."""
    model = _build_model()
    return create_react_agent(model, tools=ALL_TOOLS, state_modifier=SYSTEM_PROMPT)

def run_agent(message: str) -> str:
    """Run a single turn through the agent and return its final text reply."""
    agent = build_agent()
    result = agent.invoke({"messages": [("user", message)]})
    final_message = result["messages"][-1]
    return getattr(final_message, "content", str(final_message))
