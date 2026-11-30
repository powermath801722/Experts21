---
name: agent-skill-authoring
description: "Create and refine the team's Claude Code subagents and skills through the spec → build → validate pipeline. Use when adding, changing, splitting, merging or auditing an agent or skill."
metadata:
  id: SK35
  research: "docs CLAUDE.md, expert-roster"
  sources: "—"
  artefact: "Updated spec, agents, skills, roster"
---

# Agent Skill Authoring (SK35)

## Claude Code conventions (from the official docs)
- Subagents: `.claude/agents/<name>.md`, YAML frontmatter (`name` and `description` required; optional `tools`, `skills`, `model`, `color`, …) followed by the system prompt. Names: lowercase-hyphenated, no `:`, unique. Combined descriptions should stay under the 15,000-token warning.
- `skills:` preloads the **full** skill content at startup. Omitting `Skill` from `tools` prevents invoking other skills (strict wiring).
- Without `Agent` in `tools`, an agent can't spawn subagents. The `Agent(a, b)` allowlist is enforced only when an agent runs as the main thread (`claude --agent`).
- Skills: `.claude/skills/<slug>/SKILL.md` with `description` (key use first; description + when_to_use capped at 1,536 chars). Keep the body concise (<500 lines). Never set `disable-model-invocation: true` on a skill that must be preloaded.

## Procedure
1. Ground the change in `docs/` (cite [S##]). Check the roster for overlap; prefer extending a skill over creating a near-duplicate.
2. Edit `scripts/team/spec.py`:
   - New skill: append `("SK##", "<slug>", summary, docs, sources, artefact)`, the next free ID; never renumber.
   - New role: add a dict with code, slug, domain, title, line, docs, skills, tools, focus, guardrails, deliverables, upstream, downstream, challenger.
   - Red-team roles use `TOOLS_AUDITOR` (read-only).
3. New skill content: create `.claude/skills/<slug>/SKILL.md` with frontmatter (`name`, `description`, `metadata: {id, research, artefact}`) and the sections Purpose/Procedure/Checks/Output/References.
4. Run `python3 scripts/team/build.py` (renders agents + `docs/expert-roster.md`), then `python3 scripts/team/validate.py`. Fix all errors.
5. Update `CLAUDE.md` if counts, architecture or workflows changed.
6. Never edit generated agent files by hand. Never write to the read-only research inputs (`docs/01`–`10`, `docs/README.md`), except when a human explicitly asks.

## Output
A change summary (what, why, grounding), the diff list and the validator output.
