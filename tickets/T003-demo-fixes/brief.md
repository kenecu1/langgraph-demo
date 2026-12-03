# Brief: demo fixes

## Goal
covers divide by zero, currently python raises an error but we have nothing to test it or flag it in the actual langgraph. bot made choices brief didnt ask for, change spec drift (MODEL with gemini-2.5-flash). fix y and n crashing: CLI catches the bad answer before resuming, prints "Please type yes or no.", and asks again. add python-dotenv to dependencies.

## Inputs
- The CLI asks "Approval on? yes/no:" at startup, then builds the graph with that setting. No flags. A bad answer gets "Please type yes or no." and is asked again.
- The model name comes from MODEL in .env, default gemini-2.5-flash.

## Outputs
- Divide by zero: ToolNode(TOOLS, handle_tool_errors=True). The model gets the error as a tool message (Error: ZeroDivisionError('division by zero') Please fix your mistakes.) and answers, no crash.
- At the approval prompt, anything other than yes or no prints "Please type yes or no." and asks again, before resuming. The graph still raises for anything other than yes or no.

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

## Touches
- calc_agent/agent.py
- pyproject.toml
