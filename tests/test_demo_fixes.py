import tomllib
from pathlib import Path

import dotenv
import langchain_google_genai
import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from calc_agent import agent
from calc_agent.agent import build_graph

STARTUP = "Approval on? yes/no: "
APPROVE_ADD = "Run add(a=2, b=3)? yes/no: "
RETRY = "Please type yes or no."


class FakeToolModel(FakeMessagesListChatModel):
    """A fake chat model that replays scripted replies and accepts bind_tools."""

    def bind_tools(self, tools, **kwargs):
        return self


def add_then(answer):
    return FakeToolModel(responses=[
        AIMessage(content="", tool_calls=[{"name": "add", "args": {"a": 2, "b": 3}, "id": "call_1"}]),
        AIMessage(content=answer),
    ])


def run_cli(monkeypatch, answers, model):
    """Run main() with scripted typing and a fake Gemini; return (prompts, models created)."""
    typed = iter(answers)
    prompts = []
    created = []

    def fake_input(prompt=""):
        prompts.append(prompt)
        return next(typed)

    def fake_chat(**kwargs):
        created.append(kwargs)
        return model

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", fake_chat)
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: None)
    agent.main()
    return prompts, created


def test_divide_by_zero_does_not_crash_and_model_gets_error_message():
    model = FakeToolModel(responses=[
        AIMessage(content="", tool_calls=[{"name": "divide", "args": {"a": 1, "b": 0}, "id": "call_1"}]),
        AIMessage(content="You can't divide by zero."),
    ])
    graph = build_graph(model, require_approval=False)
    result = graph.invoke({"messages": [HumanMessage(content="what is 1 / 0")]},
                          {"configurable": {"thread_id": "zero"}})
    tool_contents = [m.content for m in result["messages"] if isinstance(m, ToolMessage)]
    assert len(tool_contents) == 1
    assert "division by zero" in tool_contents[0]
    assert isinstance(result["messages"][-1], AIMessage)
    assert result["messages"][-1].content == "You can't divide by zero."


def test_bad_startup_answer_asks_again_then_no_runs_tools_without_asking(monkeypatch, capsys):
    prompts, _ = run_cli(monkeypatch, ["y", "no", "what is 2 + 3", "quit"], add_then("2 + 3 = 5"))
    out = capsys.readouterr().out
    assert prompts[:2] == [STARTUP, STARTUP]
    assert RETRY in out
    assert APPROVE_ADD not in prompts
    assert "2 + 3 = 5" in out


def test_bad_approval_answer_asks_again_then_no_rejects_tool(monkeypatch, capsys):
    model = add_then("I was not allowed to add.")
    prompts, _ = run_cli(monkeypatch, ["yes", "what is 2 + 3", "n", "no", "quit"], model)
    out = capsys.readouterr().out
    assert prompts.count(APPROVE_ADD) == 2
    assert RETRY in out
    assert "I was not allowed to add." in out


@pytest.mark.parametrize("env_value, expected", [(None, "gemini-3.5-flash-lite"), ("my-model", "my-model")])
def test_model_name_comes_from_model_env_var_with_default(monkeypatch, env_value, expected):
    if env_value is None:
        monkeypatch.delenv("MODEL", raising=False)
    else:
        monkeypatch.setenv("MODEL", env_value)
    _, created = run_cli(monkeypatch, ["no", "quit"], add_then("unused"))
    assert created == [{"model": expected}]


def test_pyproject_lists_python_dotenv_dependency():
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    with open(pyproject, "rb") as f:
        deps = tomllib.load(f)["project"]["dependencies"]
    assert any(d.split(">")[0].split("=")[0].split("<")[0].strip() == "python-dotenv" for d in deps)
