# T003-demo-fixes explain

Tier: B (bot built from tests I approved, interface level card)

## calc_agent/agent.py
- Yes first we handled division zero error and y n error by having ToolNode catch it before it crashes the CLI, Then for now we defualt at 2.5 gemini unless parameter is anothe rmodel, also made sure that every input asks yes or no for tools

## pyproject.toml
- added dependency so it doesnt crash

## Interface
- build_graph(model, require_approval: bool)
- draw_graph() -> str
- describe_call(call: dict) -> str
- ask_yes_no(prompt: str) -> str
- main() -> None

## Compared with the bot's summary
- Wrong: divide by zero crashed when we called the tool or raised an error in whcih it crashed after going back to CLI, same with y it passed into graph and go passed back and crashed
