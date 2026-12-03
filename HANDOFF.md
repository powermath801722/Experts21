# Handoff: continuing the Experts21 course project in a new chat

Last updated 2026-12-01 (after tasks 6 and 7). Use this file to start a fresh Claude Code chat with full context. **Start the new chat by pasting the prompt in §5.**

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
| 7 | **React web app** `web/` with a Netlify Function and root `netlify.toml`. **Don't deploy** | ✅ Done: tests, build and headless end-to-end test pass. **Not deployed** | `web/`, `netlify.toml` on `main` |
| 8 | **Step 12**: separate public repo `powermath801722/MicrogridTeam` (microgrid planning): research (12A), 25-agent software team (12B), v1 Microgrid Feasibility Studio (12C, release gate green) | ✅ v1 live at https://experts21microgrid.netlify.app; v1 → v2 round done (15 fixes, regression tests) and pushed to `main` 2026-12-03 | https://github.com/powermath801722/MicrogridTeam, see its `HANDOFF.md` |

Tasks 6 and 7 are both on `main` now, and `claude/epic-rubin-d5u0sd` is in step with it. The one Netlify deploy is still unused: ask the user what to include before it.

```bash
git checkout main && git pull
```

## 2. What's left for each pending task

### Tasks 6 and 7: done

- **Task 6:** `sdk/README.md` § "Verification status" lists what was checked.
- **Task 7:** `web/README.md` § "Verification status" lists what was checked, and § "Deploying to Netlify" has the deploy steps.
- **Before the one final Netlify deploy, ask the user what else to include.**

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

> Read `HANDOFF.md` and `CLAUDE.md` in powermath801722/Experts21 (branch `main`). Tasks 1–7 are done. Start **task 8 (Step 12)** as §2 describes: first propose a topic and ask me for the course site URL, before creating any repository. Don't deploy to Netlify without asking.
