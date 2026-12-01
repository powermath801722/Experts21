# Live check: model brains and personas

Each agent was run headless with `claude -p --agent <name>` and asked an administrative question (no domain work). The serving model is read from the result's `modelUsage`.

| Agent | Assigned brain | Model that served it | Reply (persona) | Cost |
|---|---|---|---|---|
| `evidence-librarian` | `haiku` | `claude-haiku-5-5` | Pip, Evidence Librarian: I look up exact facts in the corpus and quote them with their [S##] citations, and I hand judgment calls to the specialists. | $0.003 |
| `tml-biosignal-ml-architect` | `opus` | `claude-opus-5-5` | I'm Rafael, the TinyML & Edge Biosignal Architect, and I fit always-on-to-conditional ECG/PPG cascades into MAC, peak-SRAM and energy budgets, and every one has to beat a GBDT baseline. | $0.128 |

Both agents ran on their assigned brain and answered in persona. `scripts/team/validate.py` separately checks every agent's `model:` against `BRAINS` and its persona against `PERSONAS` (see `docs/agent-brains.md`).
