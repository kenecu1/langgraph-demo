import os
from typing import Literal

from langchain_core.exceptions import ModelError, ModelNotFoundError
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt

from calc_agent.calc_tools import add, divide, multiply, subtract

TOOLS = [add, subtract, multiply, divide]
SYSTEM_PROMPT = "You are a calculator assistant. Always use the tools for arithmetic. Never calculate answers yourself."
REJECTED = "The user rejected this tool call. Do not calculate the answer yourself. Tell the user it was not approved."
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def build_graph(model, require_approval: bool, use_checkpointer: bool = True):
    """Build and compile the calculator agent graph, with or without a human approval step."""

    def llm(state: MessagesState):
        """Ask the model for the next message, letting it call the calculator tools."""
        reply = model.bind_tools(TOOLS).invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
        return {"messages": [reply]}

    def route_after_llm(state: MessagesState) -> str:
        """Pick the next step: the tool step if the model asked for tools, otherwise the end."""
        if state["messages"][-1].tool_calls:
            return tool_step
        return END

    def approval(state: MessagesState) -> Command[Literal["tools", "llm"]]:
        """Pause for a human yes/no, then run the tools or tell the model they were rejected."""
        tool_calls = state["messages"][-1].tool_calls
        answer = str(interrupt(tool_calls)).lower()
        if answer == "yes":
            return Command(goto="tools")
        if answer == "no":
            rejections = [
                ToolMessage(content=REJECTED, tool_call_id=call["id"])
                for call in tool_calls
            ]
            return Command(goto="llm", update={"messages": rejections})
        raise ValueError(f"command not found: {answer}")

    tool_step = "approval" if require_approval else "tools"

    builder = StateGraph(MessagesState)
    builder.add_node("llm", llm)
    builder.add_node("tools", ToolNode(TOOLS, handle_tool_errors=True))
    if require_approval:
        builder.add_node("approval", approval)
    builder.add_edge(START, "llm")
    builder.add_conditional_edges("llm", route_after_llm, [tool_step, END])
    builder.add_edge("tools", "llm")
    if use_checkpointer:
        return builder.compile(checkpointer=InMemorySaver())
    return builder.compile()


def draw_graph() -> str:
    """Write Mermaid diagrams of both graph versions to graph.md and return the text."""
    approval_on = build_graph(None, require_approval=True).get_graph().draw_mermaid()
    approval_off = build_graph(None, require_approval=False).get_graph().draw_mermaid()
    text = (
        "# Calculator agent graph\n\n"
        "## Approval on\n\n"
        f"```mermaid\n{approval_on}\n```\n\n"
        "## Approval off\n\n"
        f"```mermaid\n{approval_off}\n```\n"
    )
    with open("graph.md", "w", encoding="utf-8") as file:
        file.write(text)
    return text


def describe_call(call: dict) -> str:
    """Turn a tool call into text like 'add(a=2, b=3)'."""
    args = ", ".join(f"{name}={value}" for name, value in call["args"].items())
    return f"{call['name']}({args})"


def ask_yes_no(prompt: str) -> str:
    """Keep asking the prompt until the user types yes or no, and return that answer."""
    while True:
        answer = input(prompt).lower()
        if answer in ("yes", "no"):
            return answer
        print("Please type yes or no.")


def run_turn(graph, text: str, config: dict) -> str:
    """Send one user message, ask yes/no for each approval pause, and return the final reply text."""
    result = graph.invoke({"messages": [HumanMessage(content=text)]}, config)
    while "__interrupt__" in result:
        tool_calls = result["__interrupt__"][0].value
        question = "\n".join(f"Run {describe_call(call)}? yes/no: " for call in tool_calls)
        answer = ask_yes_no(question)
        result = graph.invoke(Command(resume=answer), config)
    return result["messages"][-1].text


def main() -> None:
    """Chat with the Gemini calculator agent in the terminal, optionally asking before each tool call."""
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI

    load_dotenv()
    require_approval = ask_yes_no("Approval on? yes/no: ") == "yes"
    model_name = os.environ.get("MODEL", DEFAULT_MODEL)
    model = ChatGoogleGenerativeAI(model=model_name)
    graph = build_graph(model, require_approval=require_approval)
    config = {"configurable": {"thread_id": "cli"}}
    while True:
        text = input("> ")
        if text == "quit":
            break
        try:
            print(run_turn(graph, text, config))
        except ModelNotFoundError:
            print(f"Gemini error: model '{model_name}' not found. Check MODEL in .env.")
        except ModelError as error:
            print(f"Gemini error: {error}")


if __name__ == "__main__":
    main()
