import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from calc_agent.agent import build_graph, draw_graph


class FakeToolModel(FakeMessagesListChatModel):
    """A fake chat model that replays scripted replies and accepts bind_tools."""

    def bind_tools(self, tools, **kwargs):
        return self


def add_then_answer():
    return FakeToolModel(responses=[
        AIMessage(content="", tool_calls=[{"name": "add", "args": {"a": 2, "b": 3}, "id": "call_1"}]),
        AIMessage(content="2 + 3 = 5"),
    ])


def config(thread):
    return {"configurable": {"thread_id": thread}}


def tool_messages(result):
    return [m for m in result["messages"] if isinstance(m, ToolMessage)]


QUESTION = {"messages": [HumanMessage(content="what is 2 + 3")]}


def test_approval_off_runs_add_and_answer_contains_5():
    graph = build_graph(add_then_answer(), require_approval=False)
    result = graph.invoke(QUESTION, config("off"))
    assert [m.content for m in tool_messages(result)] == ["5"]
    assert "5" in result["messages"][-1].content


def test_approval_on_pauses_before_tool_then_yes_runs_it():
    graph = build_graph(add_then_answer(), require_approval=True)
    paused = graph.invoke(QUESTION, config("yes"))
    assert "__interrupt__" in paused
    assert tool_messages(paused) == []
    result = graph.invoke(Command(resume="yes"), config("yes"))
    assert [m.content for m in tool_messages(result)] == ["5"]


def test_approval_on_no_skips_tool_and_model_gets_rejected_message():
    graph = build_graph(add_then_answer(), require_approval=True)
    graph.invoke(QUESTION, config("no"))
    result = graph.invoke(Command(resume="no"), config("no"))
    contents = [m.content for m in tool_messages(result)]
    assert "5" not in contents
    assert any("rejected" in c.lower() for c in contents)
    assert isinstance(result["messages"][-1], AIMessage)


def test_approval_on_without_tool_call_never_pauses():
    model = FakeToolModel(responses=[AIMessage(content="Hello, ask me some math.")])
    graph = build_graph(model, require_approval=True)
    result = graph.invoke({"messages": [HumanMessage(content="hi")]}, config("none"))
    assert "__interrupt__" not in result
    assert graph.get_state(config("none")).next == ()


def test_diagram_has_approval_step_only_when_approval_on(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    text = draw_graph()
    assert (tmp_path / "graph.md").read_text() == text
    on_part, off_part = text.split("## Approval off")
    assert "approval(" in on_part
    assert "approval(" not in off_part


def test_resume_with_uppercase_yes_runs_tool():
    graph = build_graph(add_then_answer(), require_approval=True)
    graph.invoke(QUESTION, config("upper"))
    result = graph.invoke(Command(resume="YES"), config("upper"))
    assert [m.content for m in tool_messages(result)] == ["5"]


def test_resume_with_other_answer_raises_value_error_command_not_found():
    graph = build_graph(add_then_answer(), require_approval=True)
    graph.invoke(QUESTION, config("bad"))
    with pytest.raises(ValueError, match="command not found"):
        graph.invoke(Command(resume="maybe"), config("bad"))
