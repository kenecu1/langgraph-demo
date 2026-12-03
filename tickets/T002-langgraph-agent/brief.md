# Brief: langgraph agent

## Goal
wrap the t001 calculator into a langgraph agent that follows graph API quickstart, but includes human approval step before tool calls, its pretty much testing basic langgraph with 1 addition for me to learn i dont have any experience with langgraph

## Inputs
- build_graph(model, require_approval: bool): model is the chat model (Gemini in the CLI, a fake in tests). require_approval turns the human approval step on or off.
- draw_graph(): no arguments.
- CLI: python -m calc_agent.agent, the only place that uses the Gemini key.
- Approval is answered by resuming with "yes" or "no".

## Outputs
- build_graph returns the compiled graph with an InMemorySaver checkpointer.
- draw_graph writes the Mermaid text for both modes (approval on and off) to graph.md and returns that text.
- On "no", the tool doesn't run and the model gets a message saying it was rejected, so it can answer without the tool.
- The resume answer is lowercased. Anything other than "yes" or "no" raises ValueError saying command not found.

## Examples
1. Normal: approval off. The model asks for add(2, 3), the tool runs, and the answer contains 5.
2. Approval on. The graph pauses before the tool, resume with yes, and the tool runs.
3. Approval on, resume with no. The tool doesn't run and the model gets the rejected message.
4. Approval on, but the model answers without calling a tool, so the graph never pauses.
5. The approval-on diagram has an approval step and the approval-off diagram doesn't.

## Out of scope
No gemini calls in tests, use fake. Dont change T001. No other tools.

## Touches
- calc_agent/agent.py
- graph.md
