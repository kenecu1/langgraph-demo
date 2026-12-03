# T004-final-touches explain

Tier: B (bot built from tests I approved, interface level card)

## calc_agent/agent.py
- try except strops gemini from crashing ebcause it catches the error of not gfinding correct model before gemini tries to run

## calc_agent/studio.py
- it gets a graph one with approve one with none, this shows the ability for one to save where it is in memory, and also have human intervention or approvable before moving on compared to one where it solves it which is what normal processes would do

## langgraph.json
- laggrapg json is for the studio to read and create the grapgs

## pyproject.toml
- it gives the local visual

## Interface
- build_graph(model, require_approval: bool, use_checkpointer: bool = True)
- draw_graph() -> str
- describe_call(call: dict) -> str
- ask_yes_no(prompt: str) -> str
- run_turn(graph, text: str, config: dict) -> str
- main() -> None
- calc_agent_approval()
- calc_agent_no_approval()

## Compared with the bot's summary
- Missed: cli prints text now instead of json
- Wrong: we showcase two graphs one with checkoint and approval and one withouth which is laggraphs strengths
- Wrong: so the model catch is pretty much it runs the CLI, llm node tries to access that model receives an error
