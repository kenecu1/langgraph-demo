import json
import tomllib
from pathlib import Path

import dotenv
import langchain_google_genai
from langchain_core.exceptions import ModelNotFoundError, ModelRateLimitError
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.types import Command

from calc_agent import agent, studio
from calc_agent.agent import build_graph

ROOT = Path(__file__).resolve().parent.parent
REJECTED = ("The user rejected this tool call. Do not calculate the answer yourself. "
            "Tell the user it was not approved.")


class RecordingModel(FakeMessagesListChatModel):
    """A fake chat model that replays scripted replies, raises scripted errors, and records what it was sent."""

    seen: list = []

    def bind_tools(self, tools, **kwargs):
        return self

    def invoke(self, messages, *args, **kwargs):
        self.seen.append(list(messages))
        reply = super().invoke(messages, *args, **kwargs)
        return reply


class RaisingThenAnswering(RecordingModel):
    """Raise the scripted error on the first call, then reply normally."""

    error: Exception | None = None

    def invoke(self, messages, *args, **kwargs):
        if self.error is not None:
            error, self.error = self.error, None
            raise error
        return super().invoke(messages, *args, **kwargs)


def add_call():
    return AIMessage(content="", tool_calls=[{"name": "add", "args": {"a": 2, "b": 3}, "id": "call_1"}])


def run_cli(monkeypatch, answers, model):
    """Run main() with scripted typing and a fake Gemini; return the models created."""
    typed = iter(answers)
    created = []

    def fake_chat(**kwargs):
        created.append(kwargs)
        return model

    monkeypatch.setattr("builtins.input", lambda prompt="": next(typed))
    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", fake_chat)
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: None)
    agent.main()
    return created


def test_cli_prints_only_text_from_a_list_of_parts(monkeypatch, capsys):
    parts = [{"type": "text", "text": "2 + 3 is 5.", "extras": {"signature": "abc123"}}]
    model = RecordingModel(responses=[AIMessage(content=parts)], seen=[])
    run_cli(monkeypatch, ["no", "what is 2 + 3", "quit"], model)
    out = capsys.readouterr().out
    assert "2 + 3 is 5." in out
    assert "signature" not in out
    assert "'type'" not in out


def test_rejection_tells_model_not_to_calculate_and_system_prompt_comes_first():
    model = RecordingModel(responses=[add_call(), AIMessage(content="That was not approved.")], seen=[])
    graph = build_graph(model, require_approval=True)
    config = {"configurable": {"thread_id": "reject"}}
    graph.invoke({"messages": [HumanMessage(content="what is 2 + 3")]}, config)
    result = graph.invoke(Command(resume="no"), config)
    tool_contents = [m.content for m in result["messages"] if isinstance(m, ToolMessage)]
    assert tool_contents == [REJECTED]
    assert len(model.seen) == 2
    for sent in model.seen:
        assert isinstance(sent[0], SystemMessage)
        assert "tools" in sent[0].content.lower()
    assert not any(isinstance(m, SystemMessage) for m in result["messages"])


def test_bad_model_prints_gemini_error_and_keeps_going(monkeypatch, capsys):
    monkeypatch.setenv("MODEL", "xyz")
    model = RaisingThenAnswering(responses=[AIMessage(content="Hello again.")], seen=[],
                                 error=ModelNotFoundError("404 NOT_FOUND"))
    run_cli(monkeypatch, ["no", "hi", "hi again", "quit"], model)
    out = capsys.readouterr().out
    assert "Gemini error: model 'xyz' not found. Check MODEL in .env." in out
    assert "Hello again." in out


def test_other_gemini_error_prints_what_google_said_and_keeps_going(monkeypatch, capsys):
    model = RaisingThenAnswering(responses=[AIMessage(content="Hello again.")], seen=[],
                                 error=ModelRateLimitError("quota exceeded"))
    run_cli(monkeypatch, ["no", "hi", "hi again", "quit"], model)
    out = capsys.readouterr().out
    assert "Gemini error: quota exceeded" in out
    assert "Hello again." in out


def test_default_model_is_gemini_3_5_flash_lite(monkeypatch):
    monkeypatch.delenv("MODEL", raising=False)
    created = run_cli(monkeypatch, ["no", "quit"], RecordingModel(responses=[AIMessage(content="x")], seen=[]))
    assert created == [{"model": "gemini-3.5-flash-lite"}]


def test_studio_registers_both_graphs_with_matching_approval(monkeypatch):
    config = json.loads((ROOT / "langgraph.json").read_text())
    assert config["graphs"] == {
        "calc_agent_approval": "./calc_agent/studio.py:calc_agent_approval",
        "calc_agent_no_approval": "./calc_agent/studio.py:calc_agent_no_approval",
    }
    assert config["env"] == ".env"
    model = RecordingModel(responses=[AIMessage(content="x")], seen=[])
    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", lambda **kwargs: model)
    with_approval = studio.calc_agent_approval()
    without_approval = studio.calc_agent_no_approval()
    assert "approval" in with_approval.get_graph().nodes
    assert "approval" not in without_approval.get_graph().nodes
    assert with_approval.checkpointer is None
    assert without_approval.checkpointer is None


def test_pyproject_dev_dependencies_include_langgraph_cli():
    with open(ROOT / "pyproject.toml", "rb") as f:
        dev = tomllib.load(f)["project"]["optional-dependencies"]["dev"]
    assert any(d.startswith("langgraph-cli") for d in dev)
