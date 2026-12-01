# Handoff: continuing the Experts21 course project in a new chat

Last updated 2026-12-01. Use this file to start a fresh Claude Code chat with full context. **Start the new chat by pasting the prompt in §5.**

## 1. Status of the numbered tasks

Do the tasks **in order**, **one at a time**, and push each one fully before starting the next. Don't mix tasks into one prompt.

| # | Task | Status | Where |
|---|---|---|---|
| 1 | Automated sessions against single agents (s01–s12) and the whole team (t01–t07), with results in the how-to guide | ✅ Done | `reports/sessions/2026-11-30/`, `docs/how-to-talk-to-your-experts.md` §3 |
| 2 | Knowledge folder per agent, and agents read it before answering | ✅ Done | `knowledge/<agent>/`, Step 0 in every agent |
| 3 | Model brain plus persona per agent | ✅ Done | `docs/agent-brains.md`, `reports/brain-persona-check.md` |
| 4 | Test the TinyML architect (`@agent-tml-biosignal-ml-architect`, Rafael) with uploaded knowledge docs, unindexed vs indexed | ✅ Done | `reports/knowledge-test/` |
| 5 | Package Rafael as a claude.ai skill and plugin, test from a clean folder | ✅ Done. The user installed the plugin on claude.ai and confirmed it works | `exports/` |
| 6 | **Agent SDK script** `sdk/ask-biosignal-lead.mjs` plus `sdk/README.md` | ✅ Done. `--check` passes; live run skipped (no API key in the container) | `sdk/` on `main` |
| 7 | **React web app** `web/` with a Netlify Function and root `netlify.toml`. **Don't deploy** | 🟡 Draft written, **not on `main`** | Branch `claude/epic-rubin-d5u0sd`, folders `web/` and `netlify.toml` |
| 8 | **Step 12**: a separate new repository with a more ambitious topic, Steps 12A–12D, plus revised "Paste this into Claude Code" prompts for every step of the course site | ⬜ Not started | — |

Task 6 is now on `main`. The draft for task 7 is committed **only** on the dev branch `claude/epic-rubin-d5u0sd`, in a commit marked WIP. `main` doesn't have them yet. To get them in a new chat:

```bash
git fetch origin claude/epic-rubin-d5u0sd && git checkout claude/epic-rubin-d5u0sd
```

## 2. What's left for each pending task

### Task 6: Agent SDK script (`sdk/`)

The spec follows https://code.claude.com/docs/en/agent-sdk/overview and https://code.claude.com/docs/en/agent-sdk/subagents.

`sdk/ask-biosignal-lead.mjs` is written:
- It loads `.claude/agents/tml-biosignal-ml-architect.md`, parsing its frontmatter (model, skills, tools) and persona.
- It reads `knowledge/tml-biosignal-ml-architect/` (text files, capped at 400 kB).
- It builds an SDK `AgentDefinition` with the knowledge embedded and read-only tools.
- It calls `query()` with `agents: { [slug]: def }`, `settingSources: ["project"]`, `maxBudgetUsd` and the spawn depth set to 1. It prints the answer.
- Flags: `--check` (zero-spend loader check), `--agent <slug>`, `--budget <usd>`, `--verbose`.
- Dependencies: `@anthropic-ai/claude-agent-sdk` 0.3.325 and `yaml` 2.9.1.

Remaining steps:
1. Run `cd sdk && npm install && node ask-biosignal-lead.mjs --check`. An earlier run failed only on model, persona and knowledge, because those didn't exist yet. It should pass now; fix anything that still fails.
2. Run live only if `ANTHROPIC_API_KEY` is set. It wasn't set in the cloud container, so report the live run as skipped.
3. Polish `sdk/README.md`: setup, the key config, the `--check` command and examples.
4. Commit only `sdk/` (`node_modules` is gitignored) and push to `main` and to `claude/epic-rubin-d5u0sd`.

### Task 7: React web app (`web/`)

Already written:
- **UI:** a sidebar of agents (name, role, persona summary, model tier), chat with one agent, and an "Ask the whole team" mode. Team mode shows the pipeline (route → consult specialists → synthesize), plan cards and a structured findings view (trade-offs, risks, next steps, open questions).
- **Build-time data:** `web/scripts/build-team-data.mjs` generates two files from `.claude/agents/` and `knowledge/`:
  - `src/generated/team.json` (public)
  - `server-data/agents.json` (server only)
- **Netlify Function:** `web/netlify/functions/ask.mjs` sends every Anthropic call with `ANTHROPIC_API_KEY`.
  - Models: opus, sonnet and haiku map to `claude-opus-5-5`, `claude-sonnet-5-5` and `claude-haiku-5-5`, with env overrides.
  - It calls forced tools `submit_plan` and `submit_findings`, and times out at 55 s, under Netlify's 60 s sync limit. The browser drives the route → consult → synthesize steps.
  - Optional `ACCESS_CODE` gate and rate limit; `config.path` is `/api/ask`.
- **Root `netlify.toml`:** base `web`, build command `npm run build`, publish `dist`, functions `netlify/functions`, Node 22, SPA redirect and security headers.
- **Zero-spend tests:** `web/scripts/test-function.mjs` runs mocked-fetch tests.

Remaining steps:
1. Run `cd web && npm install && npm run gen && npm run test:function && npm run build`. An earlier test run failed only on the persona regex, before personas existed. It should pass now.
2. Review `web/README.md`: local dev, `netlify dev`, env vars (`ANTHROPIC_API_KEY`, optional `ACCESS_CODE` and model overrides) and deploy steps.
3. Commit `web/` and `netlify.toml`. Push to `main` and the dev branch.
4. **Do NOT deploy to Netlify.** The user has a single deploy left before the course ends on Dec 4. Once everything is done, **ask the user what else to include** before that one final deploy.

### Task 8: Step 12, a new separate repository

1. Pick an all-out, comprehensive topic of your own, deeper than this TinyML biosignal team.
2. Ask the user for the **course site URL**. Its "Paste this into Claude Code" prompts in every step must be revised for the new topic.
3. Create the repo. Only private creation works from the cloud container:
   ```bash
   gh api user/repos -f name=<name> -F private=true
   ```
   Then attach it with the `add_repo` tool. The user can make it public afterwards.
4. Run the four steps:
   - 12A: deep research
   - 12B: an autonomous software-engineering agent team
   - 12C: the team builds the v1 app
   - 12D: refine v1 into v2

   The course deliverable is a Netlify link plus a GitHub link, but **ask before any Netlify deploy**.
5. Step 12 will probably need its own chat. Write a handoff like this one inside the new repo.

## 3. The user's standing rules

- Do tasks **individually and in order**. Finish and push each one before starting the next.
- `docs/10-sources.md` is a **read-only input, never an output**, and must keep that exact name.
- **Never deploy to Netlify without asking.** There's exactly one final deploy, and the user decides what goes into it first.
- After a usage-limit pause, continue from where you left off.
- Push to `main`, and keep `claude/epic-rubin-d5u0sd` in step with it.
- Agents in `.claude/agents/` are **generated**. Edit `scripts/team/spec.py`, then run:
  ```bash
  python3 scripts/team/build.py
  ```
  ```bash
  python3 scripts/team/validate.py
  ```
  Validation must print PASS.

## 4. Environment facts

- The repo is `powermath801722/Experts21` (public), default branch `main`.
- The cloud container sets `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`. That's why the orchestrator uses the DISPATCH-REQUIRED → SYNTHESIZE round-trip described in `CLAUDE.md`.
- There's no `ANTHROPIC_API_KEY` in the cloud container. SDK and Netlify live calls can't run there, so use the zero-spend checks.
- On the user's claude.ai account (Pro, newer layout), skills are uploaded as plugins: **Plugins → Add ▾ → Upload plugin**.

## 5. Prompt to paste into the new chat

> Read `HANDOFF.md` and `CLAUDE.md` in powermath801722/Experts21. Check out branch `claude/epic-rubin-d5u0sd` to get the WIP drafts for tasks 6 and 7. Then do **task 6 only** (the Agent SDK script) exactly as §2 describes, and push it to main. Stop and report before starting task 7.
