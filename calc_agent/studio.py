import os

from calc_agent.agent import DEFAULT_MODEL, build_graph


def calc_agent_approval():
    """Build the Studio graph that pauses for approval before each tool call."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    model = ChatGoogleGenerativeAI(model=os.environ.get("MODEL", DEFAULT_MODEL))
    return build_graph(model, require_approval=True, use_checkpointer=False)


def calc_agent_no_approval():
    """Build the Studio graph that runs tool calls without asking."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    model = ChatGoogleGenerativeAI(model=os.environ.get("MODEL", DEFAULT_MODEL))
    return build_graph(model, require_approval=False, use_checkpointer=False)
