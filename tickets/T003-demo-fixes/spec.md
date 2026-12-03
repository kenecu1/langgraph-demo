# Spec: demo fixes

## Goal
covers divide by zero, currently python raises an error but we have nothing to test it or flag it in the actual langgraph. bot made choices brief didnt ask for, change spec drift (MODEL with gemini-2.5-flash). fix y and n crashing: CLI catches the bad answer before resuming, prints "Please type yes or no.", and asks again. add python-dotenv to dependencies.

## Signatures
Files: `calc_agent/agent.py` (change), `pyproject.toml` (change)
No new public functions are required. A helper such as `ask_yes_no(prompt) -> str` is allowed.

## Inputs and outputs
- `build_graph`: `ToolNode(TOOLS, handle_tool_errors=True)`. Nothing else in the graph changes.
- `main()`:
  - Keeps importing `dotenv.load_dotenv` and `langchain_google_genai.ChatGoogleGenerativeAI` **inside** `main()`, and calls `load_dotenv()`.
  - Its first `input` is `"Approval on? yes/no: "`. The answer is lowercased. Anything other than `yes` or `no` prints `Please type yes or no.` and asks again.
  - Creates the model with `ChatGoogleGenerativeAI(model=os.environ.get("MODEL", "gemini-2.5-flash"))`, using a keyword argument only.
  - Builds the graph with `require_approval` set by the startup answer.
  - The chat loop is unchanged (`> `, `quit`), except the approval answer goes through the same check as the startup answer **before** `Command(resume=...)`. The approval prompt stays `Run add(a=2, b=3)? yes/no: `.
- `pyproject.toml`: add `"python-dotenv"` to `[project] dependencies`.

## Examples
1. Divide by zero: the model asks for divide(1, 0). No crash, the model gets a tool message containing "division by zero", and it gives a final answer.
2. Bad startup answer: at "Approval on? yes/no:" you type y. The CLI prints "Please type yes or no." and asks again. Then no starts the chat with approval off, so tools run without asking.
3. Bad approval answer: during a tool call you type n. The CLI prints "Please type yes or no." and asks again. Then no rejects the tool.
4. Model default: with MODEL not set, the CLI uses gemini-2.5-flash. With MODEL=something, it uses that.
5. Dependency: pyproject.toml lists python-dotenv in dependencies.

## Out of scope
- Don't change the graph's yes/no rule in approval or any T002 test.
- Don't change calc_tools.py or its tests.
- No real Gemini calls in tests.
- No new tools or command-line flags.

## Proposed (not covered by tests)
- Ctrl+D or Ctrl+C at a prompt still ends the program with a traceback.
- The approval answer is lowercased in the CLI, so "YES" works there too, matching T002.
