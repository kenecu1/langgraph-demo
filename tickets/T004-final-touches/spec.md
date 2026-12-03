# Spec: final touches

## Goal
gemini currently sends its output in dict, i just want part of the dict to show in plain text. We need to change default model to 3.5 because the current is non existent, a gemini error should print a message meaning that if i dont approve a tool it should reset not solve the math, gemini error meaning if we get wrong model give an error like bad model. Then i want to showcause a visual of my langgraph so i need to install langgraph studio

## Signatures
Files: `calc_agent/agent.py` (change), `calc_agent/studio.py` (new), `langgraph.json` (new), `pyproject.toml` (change)

```python
# calc_agent/agent.py
SYSTEM_PROMPT = "You are a calculator assistant. Always use the tools for arithmetic. Never calculate answers yourself."
REJECTED = "The user rejected this tool call. Do not calculate the answer yourself. Tell the user it was not approved."
DEFAULT_MODEL = "gemini-3.5-flash-lite"
def build_graph(model, require_approval: bool, use_checkpointer: bool = True): ...

# calc_agent/studio.py
def calc_agent_approval(): ...      # zero arguments, returns a compiled graph
def calc_agent_no_approval(): ...   # zero arguments, returns a compiled graph
```

## Inputs and outputs
- `build_graph`: with `use_checkpointer=True` (default) compiles with `InMemorySaver()` as before; with `False` compiles with no checkpointer (`graph.checkpointer is None`), because `langgraph dev` refuses graphs that bring their own.
- `llm` node: sends `[SystemMessage(SYSTEM_PROMPT)] + state["messages"]` to the model on every call. The system message is not stored in the graph state.
- `approval` on "no": one `ToolMessage` per tool call with content exactly `REJECTED`. The yes/no rule is otherwise unchanged.
- `main()`:
  - Still imports `dotenv.load_dotenv` and `langchain_google_genai.ChatGoogleGenerativeAI` inside `main()`.
  - Model: `ChatGoogleGenerativeAI(model=os.environ.get("MODEL", DEFAULT_MODEL))`, keyword argument only.
  - Wraps both `graph.invoke` calls of a turn. `langchain_core.exceptions.ModelNotFoundError` prints `Gemini error: model '<model name>' not found. Check MODEL in .env.`; any other `langchain_core.exceptions.ModelError` prints `Gemini error: <str(error)>`. Then it goes back to `> `.
  - Prints the final AI message's `.text`, not `.content`.
- `calc_agent/studio.py`: each function imports `ChatGoogleGenerativeAI` inside the function, creates the model the same way as `main()`, and returns `build_graph(model, require_approval=<True|False>, use_checkpointer=False)`.
- `langgraph.json`:
  ```json
  {
    "dependencies": ["."],
    "graphs": {
      "calc_agent_approval": "./calc_agent/studio.py:calc_agent_approval",
      "calc_agent_no_approval": "./calc_agent/studio.py:calc_agent_no_approval"
    },
    "env": ".env"
  }
  ```
- `pyproject.toml`: add `"langgraph-cli[inmem]"` to `[project.optional-dependencies] dev`.

## Examples
1. Plain text: the model replies with a list of parts (text plus signature), and the CLI prints only the text.
2. Rejection: you answer no. The model receives the "do not calculate, tell the user it was not approved" message, and the system prompt is the first message the model sees.
3. Bad model: Gemini raises model not found, the CLI prints "Gemini error: model 'xyz' not found. Check MODEL in .env." and keeps going to the next >.
4. Default model: with MODEL unset, the CLI uses gemini-3.5-flash-lite.
5. Studio: langgraph.json lists calc_agent_approval and calc_agent_no_approval, and each loads a graph with the matching approval setting.

## Edge cases
- Any other Gemini error, e.g. quota: `Gemini error: quota exceeded`, then back to `> `.
- The T003 test for the default model now expects `gemini-3.5-flash-lite` (approved test change).

## Out of scope
- No new tools.
- Studio is the main visual.
- Local only.

## Proposed (not covered by tests)
- Studio in a real browser and real Gemini replies: check by running `langgraph dev` and the CLI yourself.
- The model may still ignore the system prompt and do the math; instructions are followed most of the time, not always.
- A Gemini error during a resume leaves that turn unfinished; the next question starts a new turn on the same thread.
