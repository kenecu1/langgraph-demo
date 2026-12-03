# Brief: final touches

## Goal
gemini currently sends its output in dict, i just want part of the dict to show in plain text. We need to change default model to 3.5 because the current is non existent, a gemini error should print a message meaning that if i dont approve a tool it should reset not solve the math, gemini error meaning if we get wrong model give an error like bad model. Then i want to showcause a visual of my langgraph so i need to install langgraph studio

## Inputs
- Studio: langgraph.json registers two graphs, calc_agent_approval and calc_agent_no_approval. Type a message in Studio; at the pause resume with yes or no.
- Model: MODEL from .env, default gemini-3.5-flash-lite, for both the CLI and Studio.
- CLI: no change in how you start it or what you type.

## Outputs
1. Answers: the CLI prints only the text, no list, no 'type', no 'signature'.
2. Rejection: the model is told "The user rejected this tool call. Do not calculate the answer yourself. Tell the user it was not approved." and says it wasn't approved, then back to >. A system prompt tells the model to always use the tools for arithmetic.
3. Gemini error: the CLI prints one line and goes back to >. Bad model: "Gemini error: model 'xyz' not found. Check MODEL in .env." Any other: "Gemini error: <what Google said>".
4. Studio: both graphs in the dropdown, the approval graph pauses at approval with the pending tool call. For the demo, open both in two browser windows side by side.

## Examples
1. Plain text: the model replies with a list of parts (text plus signature), and the CLI prints only the text.
2. Rejection: you answer no. The model receives the "do not calculate, tell the user it was not approved" message, and the system prompt is the first message the model sees.
3. Bad model: Gemini raises model not found, the CLI prints "Gemini error: model 'xyz' not found. Check MODEL in .env." and keeps going to the next >.
4. Default model: with MODEL unset, the CLI uses gemini-3.5-flash-lite.
5. Studio: langgraph.json lists calc_agent_approval and calc_agent_no_approval, and each loads a graph with the matching approval setting.

## Out of scope
- No new tools.
- Studio is the main visual.
- Local only.

## Touches
- calc_agent/agent.py
- calc_agent/studio.py
- langgraph.json
- pyproject.toml
