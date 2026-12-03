<h1 align="center">langgraph-demo</h1>

<p align="center">
  <b>A LangGraph calculator agent with a human approval step before each tool call.</b><br>
  Same agent, two modes: one runs tools right away, one pauses and waits for a person to say yes.
</p>

<p align="center">
  <a href="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml"><img src="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776ab" alt="Python 3.11 or newer">
  <a href="https://github.com/kenecu1/botkit"><img src="https://img.shields.io/badge/built%20with-Botkit-2ea44f" alt="Built with Botkit"></a>
</p>

<p align="center">
  <img src="docs/assets/graph-approval-off.svg" width="49%" alt="Animated LangGraph diagram with approval off: the question goes start, llm, tools, llm, tools, llm, end without asking.">
  <img src="docs/assets/graph-approval-on.svg" width="49%" alt="Animated LangGraph diagram with approval on: the same question pauses at the approval node before each tool call until the human types yes.">
</p>

<p align="center"><sub>Same question, <code>divide 4 by 3 and add 7</code>. Left: tools run straight away. Right: the graph pauses at <code>approval</code> before every tool.</sub></p>

> **Built with [Botkit](https://github.com/kenecu1/botkit).** This repo was the first real test of Botkit on a project other than itself. I wrote every brief and explain card, approved every test before any code was written, and Claude Code built each ticket inside a throwaway clone while Botkit's guard watched git. See [how it was built](#how-it-was-built-with-botkit).

## What it does

You ask a math question in plain English. Gemini decides which calculator tool to use, and LangGraph runs the loop:

| Node | What it does |
|---|---|
| `llm` | Sends the conversation to Gemini with the four tools attached (`add`, `subtract`, `multiply`, `divide`). Gemini replies with an answer or asks for a tool. |
| `approval` | Only when approval is on. Pauses the graph with `interrupt()` and waits for `yes` or `no`. `yes` goes to `tools`. `no` tells the model the call was rejected and goes back to `llm`. |
| `tools` | Runs the requested calculator function on your machine and sends the result back to `llm`. Errors like divide by zero go back to the model as a message instead of crashing. |

Gemini never runs code itself. It only **asks** for a tool. That gap between asking and running is where the approval step fits.

## Why LangGraph

For a calculator, the loop is about ten lines of plain Python. What LangGraph adds is the **pause**. When `approval` calls `interrupt()`, the graph saves its state (which node, which tool call, every message) with a checkpointer and returns. Later, `Command(resume="yes")` loads that state and carries on from the same spot. Swap the in-memory saver for a database one and the same code could wait for an approval from a web page or a Slack button, even across restarts.

## Run it

Linux, or Windows through WSL2.

```bash
git clone https://github.com/kenecu1/langgraph-demo.git
cd langgraph-demo
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Make a `.env` file in the repo root:

```bash
GOOGLE_API_KEY=your-gemini-api-key
MODEL=gemini-3.5-flash-lite   # optional, this is the default
```

### In the terminal

```text
$ python -m calc_agent.agent
Approval on? yes/no: yes
> divide 4 by 3 and add 7
Run divide(a=4, b=3)? yes/no: yes
Run add(a=1.3333333333333333, b=7)? yes/no: yes
Dividing 4 by 3 gives approximately 1.333, and adding 7 to that gives **8.333**.
> quit
```

- Answer `no` at startup to run without approval.
- Anything other than `yes` or `no` gets `Please type yes or no.` and is asked again.
- Saying `no` to a tool means the tool does not run, and the model is told not to work the answer out itself.
- Gemini errors print one line, for example `Gemini error: model 'xyz' not found. Check MODEL in .env.`, and the chat keeps going.

### In LangGraph Studio, side by side

```bash
langgraph dev
```

Open the Studio link it prints (`https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`) in Chrome or Edge. On WSL the browser does not open by itself, so paste the link into your Windows browser. Studio may ask you to sign in with a free LangSmith account.

1. Switch to **Graph** view.
2. Open the same link in a second window and snap the two side by side (Win+← and Win+→).
3. Pick `calc_agent_no_approval` on the left and `calc_agent_approval` on the right.
4. Send the same message to both. The left one runs straight through. The right one stops at `approval`. Resume it with `"yes"` or `"no"` (with the quotes, because Studio sends JSON).

`langgraph.json` registers both graphs from `calc_agent/studio.py` and loads your `.env`.

## Tests

23 tests run in under 2 seconds. They never call Gemini or the network: a fake chat model replays scripted replies, and the CLI tests feed scripted typing in place of the keyboard.

| File | Covers |
|---|---|
| `tests/test_calc_tools.py` | The four calculator functions, true division, divide by zero |
| `tests/test_agent.py` | Approval off and on, yes, no, no tool call, the diagram, bad resume values |
| `tests/test_demo_fixes.py` | Tool errors reach the model, yes/no retry, startup choice, model setting, dependencies |
| `tests/test_final_touches.py` | Plain text output, rejection message and system prompt, Gemini errors, Studio graphs |

GitHub Actions runs them on Python 3.11 and 3.14.

## Repo map

| Path | What is in it |
|---|---|
| `calc_agent/calc_tools.py` | The four calculator functions |
| `calc_agent/agent.py` | `build_graph`, `draw_graph` and the terminal chat |
| `calc_agent/studio.py` | The two graphs LangGraph Studio loads |
| `langgraph.json` | Tells `langgraph dev` where the graphs and `.env` are |
| `graph.md` | Mermaid diagrams of both graphs, written by `draw_graph()` |
| `tickets/` | One folder per ticket: my brief, the spec, `ticket.toml` and my explain card |
| `docs/assets/` | The animated diagrams above |

## How it was built with Botkit

[Botkit](https://github.com/kenecu1/botkit) is my small safety harness for AI coding agents: Claude Code builds, my tests decide, Codex reviews, I explain it, then I commit. This repo was its first run on someone else's codebase.

Every ticket went through the same steps:

1. **Brief.** I answered the brief questions in my own words. They are saved word for word in `tickets/<id>/brief.md`.
2. **Tests.** Claude drafted the spec and one test per example. I read and approved them, and committed them before any code existed.
3. **Build.** `botkit run` cloned the repo, removed the remote and let Claude Code change only the files the ticket allowed.
4. **Guard and verify.** Botkit compared git state before and after, restored my tests and ran them.
5. **Review.** Codex read the spec, the patch and the test output. Advice only.
6. **Explain.** I explained each changed file in my own words in `tickets/<id>/explain.md`, then compared my card with the code and the agent's summary.
7. **Merge.** I applied the patch and made every commit myself.

| Ticket | What it built | Verdict |
|---|---|---|
| [T001-calc-tools](tickets/T001-calc-tools/) | The four calculator functions | `PASS`, 0 review findings |
| [T002-langgraph-agent](tickets/T002-langgraph-agent/) | The graph, the approval step, the diagram and the CLI | `PASS`, 0 review findings |
| [T003-demo-fixes](tickets/T003-demo-fixes/) | Tool errors to the model, yes/no retry, startup approval choice, `python-dotenv` | `VIOLATION`, then `PASS` |
| [T004-final-touches](tickets/T004-final-touches/) | Plain text output, Gemini error lines, no math after rejection, Studio graphs | `PASS`, 0 review findings |

### What I learned

1. **The guard cannot tell my commit from an agent's.** T003's first run ended in `VIOLATION` because I committed in the repo while the build was running. The guard saw HEAD move and stopped the run. The rerun with a quiet repo passed. Now I commit before a run, never during it.
2. **Green tests did not mean a working demo.** All tests passed with a fake model, but the first real run showed two things the fake could not: the default Gemini model had been retired, and newer models send replies as a list of parts, not plain text. Both became T004.
3. **Approval controls tools, not the model.** After I rejected `divide(2, 3)`, Gemini worked out 0.667 by itself. Approval stops my code from running, not the model from answering. T004 added a system prompt and a stricter rejection message, which helps, but an instruction is not a guarantee.
4. **Raise, catch, crash.** Divide by zero and a typed `y` both crashed the CLI the same way: an error was raised inside the graph, travelled back up, and nothing caught it. T003 fixed each one where it starts.
5. **A foreign repo needs its own test command.** Botkit's clone does not include `.venv`, so `test_cmd` in each `ticket.toml` points at this repo's own Python.

<details>
<summary><b>Known limits</b></summary>

1. The model can still ignore the system prompt and do the math after a rejection.
2. One yes/no covers all tool calls in a single model turn.
3. The CLI's checkpointer is in memory, so the conversation is gone when the program ends.
4. Ctrl+D or Ctrl+C at a prompt still ends with a traceback.
5. No test reaches the real Gemini or Studio. Those were checked by running them.

</details>

---

<p align="center">
  Built by Kenny Chow with <a href="https://github.com/kenecu1/botkit">Botkit</a> · follows the LangGraph Graph API quickstart
</p>
