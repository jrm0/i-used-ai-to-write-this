# Prompts

Page 2 of the handwritten notes asks what to do with page 1: "Feed it into AI, obviously. But what do I prompt it to do?" It lists three prompts. This folder holds what came back.

## Files

| File | What it is |
|---|---|
| `prompt-3-warm.md` | Claude's reply to prompt 3 on Dec 14, written inside Jonathan's project with its saved notes in reach. |
| `prompt-0.txt` | A prompt with no page: Jonathan's own example of asking with no context. |
| `prompt-1.txt`, `prompt-2.txt`, `prompt-3.txt` | The three prompts from page 2, typed from Claude's transcript. **Jonathan has not yet checked them against the page, and has not yet decided where prompt 3 ends** (its bracket never closes). As typed, `prompt-3.txt` runs to the end of the page. |
| `run_cold.py` | Sends each prompt to the API and saves the raw response in `cold/`. |
| `cold/` | The results, once the runs are made. |

## The runs

| Run | Sent | Tests |
|---|---|---|
| A | `prompt-0.txt` alone | The floor: no context at all |
| B | Photo of page 1 + `prompt-1.txt` | Whether the page gets pulled to the mean |
| C | Photo of page 1 + `prompt-2.txt` | What the prompt changes |
| D | Photo of page 1 + `prompt-3.txt` | The mirror, cold |
| E | Both photos, inside the project | The mirror, warm. Done: `prompt-3-warm.md` |

## Rules

- One request per run: no system prompt, no history, no memory.
- The first response is kept. The script never replaces a result. A repeat is saved beside the first with a number.
- Predictions go in `notes.md` before any run.
- A cold run through the API is the bare model. The Claude app adds instructions of its own, so a reader repeating these in the app may see something different.

## Predictions

- Claude, Dec 14: "Prompt 1 will probably show the mean."
- Jonathan: (to add before running)
