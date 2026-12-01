# Ask the TinyML & Edge Biosignal Architect (Claude Agent SDK)

`ask-biosignal-lead.mjs` loads **`tml-biosignal-ml-architect`** (TML-1, persona "Rafael", the lead TinyML & Edge Biosignal Architect) from `.claude/agents/` together with its knowledge folder `knowledge/tml-biosignal-ml-architect/`. It takes a technical question on the command line and prints the agent's report.

## How it works

1. The script parses the agent's frontmatter (`model`, `tools`, `skills`) and body with `yaml`.
2. It reads every text file in the knowledge folder: README, INDEX and curated docs. Binary files are skipped, and the total is capped at 400 kB.
3. It builds a programmatic **`AgentDefinition`**: the body plus the embedded knowledge, the agent's own `model` brain and its `skills`, and **read-only** tools (Read/Grep/Glob/WebFetch/WebSearch). Per the Agent SDK docs, a programmatic definition overrides the filesystem agent with the same name.
4. It calls `query()` with a thin haiku relay that invokes the agent once through the `Agent` tool and prints its report verbatim. Options:
   - `settingSources: ["project"]` loads `.claude/skills/`, so the agent's skills preload.
   - `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` prevents nesting.
   - `maxBudgetUsd` caps spend.
5. It detects delegation the way the SDK docs describe (`tool_use` blocks named `Agent` or `Task`) and reports whether the agent was really consulted.

## Setup

Requirements: Node.js ≥ 18 (tested on 22).

```bash
cd sdk
```

```bash
npm install
```

The dependencies are pinned: `@anthropic-ai/claude-agent-sdk@0.3.325` and `yaml@2.9.1`. The SDK bundles the Claude Code runtime.

### ANTHROPIC_API_KEY

Live runs authenticate with an Anthropic API key from the Claude Console. The Agent SDK terms call for API-key auth, not claude.ai login, for programs you build. Set it as an environment variable and **never commit it**:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

To keep it out of your shell history, put it in a file that's already git-ignored and load that file instead:

```bash
set -a; source .env.local; set +a
```

## Zero-spend loader check (no API call, no key needed)

```bash
node ask-biosignal-lead.mjs --check
```

This verifies:

- The agent file parses, with name, model brain and persona present.
- All of its skills exist in `.claude/skills/`.
- The knowledge folder loads; every file is listed with its size.
- The prompt size.
- The read-only tool set.
- `@anthropic-ai/claude-agent-sdk` resolves.
- Whether `ANTHROPIC_API_KEY` is set. The value is never printed.

It exits 0 on pass and 1 on any failure. You can also run it with `npm run check`.

## Examples

```bash
node ask-biosignal-lead.mjs "Does a 30k-parameter INT8 DS-CNN for 30-s AF detection fit an nRF52832 (64 kB SRAM) next to the BLE stack? Give the SRAM/flash budget."
```

```bash
node ask-biosignal-lead.mjs --verbose --budget 1 "Rank the top three risks of running real-time SQI gating plus a 1D-ResNet beat classifier on a Cortex-M4F at 64 MHz, and list the knowledge files you consulted."
```

Ask a different specialist with the same loader:

```bash
node ask-biosignal-lead.mjs --agent tml-quantization-engineer "PTQ or QAT for a 12k-param beat classifier?"
```

| Flag | Default | Meaning |
|---|---|---|
| `--check` / `--dry-run` | off | Loader check only, $0 |
| `--agent <slug>` | `tml-biosignal-ml-architect` | Any agent in `.claude/agents/` |
| `--budget <usd>` | `2` | `maxBudgetUsd` hard cap for the whole query |
| `--verbose` | off | Log delegation events to stderr |

Output: the agent's report on stdout. Cost, result subtype and whether the agent was consulted go to stderr.

## Key configuration (in `query()` options)

| Option | Value | Why |
|---|---|---|
| `agents` | `{ "<slug>": AgentDefinition }` | Programmatic agent: persona body + embedded knowledge, frontmatter `model` and `skills`, read-only `tools` |
| `settingSources` | `["project"]` | Loads `.claude/skills/` so the agent's skills preload |
| `model` | `haiku` | Only the thin relay; the agent itself runs on its own brain (`opus` for Rafael) |
| `allowedTools` / `disallowedTools` | `Agent, Read, Grep, Glob` / `Write, Edit, Bash` | Read-only run; the relay can only delegate |
| `env.CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` | `1` | The specialist can't spawn further agents |
| `maxBudgetUsd` | `--budget` (default 2) | Hard spend cap per question |

Exit codes: `0` success / check passed, `1` failure, `2` usage error or missing `ANTHROPIC_API_KEY`.

## Verification status (2026-12-01)

- `npm install && node ask-biosignal-lead.mjs --check`: **PASSED**. Rafael / opus, 6/6 skills, 8 knowledge files (6 curated, 11.4 kB), SDK 0.3.325 resolves. Also passes with `--agent tml-quantization-engineer`.
- Every option and `AgentDefinition` field used was checked against the installed SDK's `sdk.d.ts`.
- Error paths checked: no key → exit 2, no question → usage, unknown agent → exit 1.
- **Live run: skipped.** The cloud container this was built in has no `ANTHROPIC_API_KEY`. Run one of the examples above locally to confirm.

## Notes

- **Knowledge comes from your repo checkout.** After you add documents to `knowledge/tml-biosignal-ml-architect/` on GitHub, run `git pull` before asking, or the script won't see them.
- **Read-only.** The agent can read `docs/` and `knowledge/` but can't write files or run shell commands in this script.
- **Agent brain.** The agent runs on its frontmatter `model` (see `docs/agent-brains.md`); only the relay uses haiku.
