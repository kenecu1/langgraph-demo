# T002-langgraph-agent explain

Tier: B (bot built from tests I approved, interface level card)

## calc_agent/agent.py
- llm node calls model, you input, model reads and asks for related tool, you either yes or no, then tool is used
- if no, tool isnt called, skips tool, outputs rejection
- intterupt allows the tool to pause on yes and no, it saves the current data so nothing is lost if something crashes
- draw_graph writes mermaid text for you to see the diagram

## Interface
- build_graph(model, require_approval: bool)
- draw_graph() -> str
- describe_call(call: dict) -> str
- main() -> None

## Compared with the bot's summary
- Wrong: saved state saves in current memory for the model to see what currently it has
- Missed: when rejection happens it keeps it in tool message so llm run when it repeats runs that
