from app.agent import run_agent
from app.tools import calculator, lookup_fact


def test_calculator_tool_basic_arithmetic():
    assert calculator.invoke({"expression": "2 + 2 * 3"}) == "8"


def test_calculator_tool_rejects_unsafe_input():
    result = calculator.invoke({"expression": "__import__('os')"})
    assert result.startswith("error:")


def test_lookup_fact_known_topic():
    result = lookup_fact.invoke({"topic": "FastAPI"})
    assert "API" in result


def test_lookup_fact_unknown_topic():
    result = lookup_fact.invoke({"topic": "nonexistent-topic"})
    assert "No local fact found" in result


def test_run_agent_returns_a_string_reply():
    # Runs in offline/fake-model mode when OPENAI_API_KEY is not set, so
    # this exercises the full graph wiring without any network access.
    reply = run_agent("hello")
    assert isinstance(reply, str)
    assert len(reply) > 0
