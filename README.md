<h1 align="center">langgraph-demo</h1>

<p align="center">
  <b>A LangGraph calculator agent that asks a human before it runs any tool.</b><br>
  Built with <a href="https://github.com/kenecu1/botkit">Botkit</a>, my safety harness for AI coding agents.
</p>

<p align="center">
  <a href="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml"><img src="https://github.com/kenecu1/langgraph-demo/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <a href="https://github.com/kenecu1/botkit"><img src="https://img.shields.io/badge/built%20with-Botkit-2ea44f" alt="Built with Botkit"></a>
</p>

<p align="center">
  <img src="docs/assets/graph-approval-off.svg" width="49%" alt="Animated LangGraph diagram with approval off: the question goes start, llm, tools, llm, tools, llm, end without asking.">
  <img src="docs/assets/graph-approval-on.svg" width="49%" alt="Animated LangGraph diagram with approval on: the same question pauses at the approval node before each tool call until the human types yes.">
</p>
<p align="center"><sub>Same question, two modes. Left: tools run right away. Right: the graph pauses for a yes before every tool.</sub></p>

## What I learned about LangGraph

- **An agent is a loop you can draw.** The model, an approval step and the tools are nodes in a graph, and the arrows decide what runs next.
- **Pausing for a person is the hard part, and LangGraph does it.** The graph stops before a tool, saves where it was, and picks up from that exact spot after someone says yes.
- **Approval controls tools, not the model.** After I rejected a division, Gemini did the math in its head. A safety step has to sit where the action happens.
- **Green tests are not a working demo.** 23 tests with a fake model all passed, and the first real run still found a retired model.

## Why it matters for Botkit

[Botkit](https://github.com/kenecu1/botkit) is already a graph: it runs steps in order, pauses where I have to decide, and has to survive restarts. This demo was my test run for moving it onto LangGraph later, and the first time I used Botkit on another repo. Claude Code built all 4 tickets while I wrote the briefs, approved the tests and explained every file.

```text
brief → spec → [I approve tests] → build → test ─fail→ retry or stop
                                              └pass→ review → [I explain the code] → ready to merge
```

| LangGraph feature | In Botkit |
|---|---|
| Pause and resume | Every human checkpoint. A run can wait overnight for my approval. |
| Saved state | Runs survive crashes and restart from the failed step. |
| Branching arrows | Failing tests retry or stop. |
| Subgraphs | Several bots working on separate tickets at once. |

## Run it

```bash
pip install -e ".[dev]"
echo "GOOGLE_API_KEY=your-key" > .env
python -m calc_agent.agent   # terminal chat
langgraph dev                # both graphs in LangGraph Studio
```

<p align="center"><sub>Built by Kenny Chow · every brief, spec and explain card is in <a href="tickets/"><code>tickets/</code></a></sub></p>
