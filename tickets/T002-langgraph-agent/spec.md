# Spec: agent.py

## Goal
wrap the t001 calculator into a langgraph agent that follows graph API quickstart, but includes human approval step before tool calls, its pretty much testing basic langgraph with 1 addition for me to learn i dont have any experience with langgraph

## Signatures
File: `calc_agent/agent.py` (new)

```python
def build_graph(model, require_approval: bool): ...  # returns a compiled StateGraph
def draw_graph() -> str: ...
def main() -> None: ...                               # run by `python -m calc_agent.agent`
```

## Inputs and outputs
- State is `MessagesState`. Tools are exactly `add`, `subtract`, `multiply`, `divide` from `calc_agent.calc_tools`, unchanged.
- Nodes: `llm` (calls `model.bind_tools(tools)` on the messages), `tools` (a `ToolNode`), and `approval` only when `require_approval` is true.
- Approval off: START → llm. If the last AI message has tool calls, go to tools, otherwise END. tools → llm.
- Approval on: like off, but llm → approval instead of tools. `approval` calls `interrupt(...)` once per AI message, covering all its tool calls. The answer is lowercased:
  - `"yes"` → tools
  - `"no"` → one `ToolMessage` per tool call with content containing "rejected", then back to llm. The tools don't run.
  - anything else → `ValueError` whose message contains "command not found"
- `build_graph` compiles with `InMemorySaver()`. It must not call or bind the model while building, only inside the `llm` node, so `build_graph(None, ...)` works for drawing.
- `draw_graph()` builds both graphs with `model=None`, and writes this to `graph.md` in the current folder and returns the same text:
  ````
  # Calculator agent graph

  ## Approval on

  ```mermaid
  <draw_mermaid() of the approval-on graph>
  ```

  ## Approval off

  ```mermaid
  <draw_mermaid() of the approval-off graph>
  ```
  ````
- `main()`: load `.env` with `python-dotenv`, build `ChatGoogleGenerativeAI(model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"))` with approval on, then loop: read a line after `> `, stop on `quit`. Run the graph on one thread. At each interrupt, print `Run add(a=2, b=3)? yes/no: ` for each tool call and resume with the typed answer. Print the final AI message.

## Examples
1. Normal: approval off. The model asks for add(2, 3), the tool runs, and the answer contains 5.
2. Approval on. The graph pauses before the tool, resume with yes, and the tool runs.
3. Approval on, resume with no. The tool doesn't run and the model gets the rejected message.
4. Approval on, but the model answers without calling a tool, so the graph never pauses.
5. The approval-on diagram has an approval step and the approval-off diagram doesn't.

## Edge cases
- Resume with "YES": lowercased, so the tool runs.
- Resume with "maybe": ValueError "command not found".

## Out of scope
No gemini calls in tests, use fake. Dont change T001. No other tools.

## Proposed (not covered by tests)
- `main()` is untested: it needs a real key and keyboard input. Check it by running it yourself.
- One approval per AI message, not per tool call. If Gemini asks for two tools in one turn, one yes/no covers both.
- If `approval` routes with `Command(goto=...)`, it should declare its destinations so the diagram draws its arrows.
- Leading and trailing spaces in the answer are not stripped. The brief says lowercase only.
