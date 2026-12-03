<h1 align="center">langgraph-demo</h1>

<p align="center">
  <b>A LangGraph calculator agent that asks a human before it runs any tool.</b><br>
  Built as the first real test of <a href="https://github.com/kenecu1/botkit">Botkit</a>, my safety harness for AI coding agents.
</p>

<p align="center">
  <a href="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml"><img src="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776ab" alt="Python 3.11 or newer">
  <a href="https://github.com/kenecu1/botkit"><img src="https://img.shields.io/badge/built%20with-Botkit-2ea44f" alt="Built with Botkit"></a>
</p>

<p align="center">
  <img src="docs/assets/graph-approval-off.svg" width="300" alt="Animated LangGraph diagram with approval off: the question goes start, llm, tools, llm, tools, llm, end without asking.">
  <img src="docs/assets/graph-approval-on.svg" width="300" alt="Animated LangGraph diagram with approval on: the same question pauses at the approval node before each tool call until the human types yes.">
</p>
<p align="center"><sub>Same question, two modes. Left: tools run right away. Right: the graph pauses for a yes before every tool.</sub></p>

## Highlights

- **Human in the loop.** The agent can only *ask* for a tool. With approval on, LangGraph pauses the graph, saves its state and resumes only after a person says yes.
- **Built with Botkit.** 4 tickets. I wrote each brief and approved the tests first, Claude Code built the code in a sandbox, Codex reviewed it, and I explained every file before merging.
- **Tested without the network.** 23 tests use a fake model and scripted input. They never call Gemini, and they run in CI on Python 3.11 and 3.14.
- **Visual demo.** Both graphs run side by side in LangGraph Studio.

## How it works

| Node | Job |
|---|---|
| `llm` | Gemini reads the conversation and answers, or asks for `add`, `subtract`, `multiply` or `divide` |
| `approval` | Pauses with `interrupt()` until you type `yes` or `no` (approval mode only) |
| `tools` | Runs the calculator function and sends the result back to `llm` |

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
echo "GOOGLE_API_KEY=your-key" > .env
python -m calc_agent.agent   # chat in the terminal
langgraph dev                # open both graphs in LangGraph Studio
```

## What I learned

1. **Approval controls tools, not the model.** After I rejected a division, Gemini did the math in its head. A system prompt helps, but it is not a guarantee.
2. **Green tests are not a working demo.** The fake model passed everything. The first real run found a retired model and a new reply format.
3. **A safety guard needs a quiet repo.** Botkit flagged *my own* commit made during a run. That was correct, because it cannot tell me apart from an agent.

<p align="center"><sub>Built by Kenny Chow · briefs, specs and explain cards for every ticket are in <a href="tickets/"><code>tickets/</code></a></sub></p>
