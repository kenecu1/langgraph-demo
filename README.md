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
  <img src="docs/assets/graph-approval-off.svg" width="300" alt="Animated LangGraph diagram with approval off: the question goes start, llm, tools, llm, tools, llm, end without asking.">
  <img src="docs/assets/graph-approval-on.svg" width="300" alt="Animated LangGraph diagram with approval on: the same question pauses at the approval node before each tool call until the human types yes.">
</p>
<p align="center"><sub>Same question, two modes. Left: tools run right away. Right: the graph pauses for a yes before every tool.</sub></p>

## Why I built it

Botkit already keeps a human in charge: I approve the tests, explain the code and make every commit. I built this to learn how LangGraph pauses for a person and resumes later (`interrupt()` plus a checkpointer), so I can use it to run Botkit's own pipeline as a graph that stops for my approval. It was also the first time I used Botkit on a repo other than itself.

## Highlights

- **Human in the loop.** The agent can only *ask* for a tool. With approval on, the graph saves its state and waits for a yes.
- **Built ticket by ticket with Botkit.** I wrote 4 briefs and approved the tests first. Claude Code built each ticket in a sandbox, Codex reviewed it, and I explained every file before merging.
- **Tested without the network.** 23 tests use a fake model and never call Gemini.

## Run it

```bash
pip install -e ".[dev]"
echo "GOOGLE_API_KEY=your-key" > .env
python -m calc_agent.agent   # terminal chat
langgraph dev                # both graphs in LangGraph Studio
```

## What I learned

- **Approval controls tools, not the model.** After I rejected a division, Gemini did the math in its head.
- **Green tests are not a working demo.** The fake model passed everything, and the first real run found a retired model.

<p align="center"><sub>Built by Kenny Chow · every brief, spec and explain card is in <a href="tickets/"><code>tickets/</code></a></sub></p>
