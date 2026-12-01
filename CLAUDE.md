# Experts21: TinyML Clinical-Biosignal Expert Team

This repository holds (1) a research corpus on ultra-low-power TinyML/edge inference for real-time ECG/PPG monitoring (arrhythmia, atrial fibrillation, hemodynamic deterioration) and (2) a team of **33 Claude Code subagents** wired to **35 project skills** that apply that research. Every agent has an explicit **model brain** (opus/sonnet/haiku), a distinct **persona** and a curated **knowledge folder** (`knowledge/<agent>/`) that it reads before answering.

## Routing rule for the main session

**For any substantive question about the biosignal program, delegate to the `orchestrator` subagent and relay its unified answer. Don't answer from general knowledge.** This covers datasets, DSP, models, quantization, runtimes, firmware, hardware/power, validation, regulatory, security/privacy, product and red-teaming.

**If the orchestrator replies `## DISPATCH-REQUIRED`**, nesting is disabled in this environment (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`), so the orchestrator has no `Agent` tool. Run its plan exactly:

1. Dispatch every `### BRIEF → <agent> (wave 1)` **verbatim and in parallel** (one message, several Agent calls).
2. Dispatch the wave-2 briefs with `{{WAVE1_REPORTS}}` replaced by the full wave-1 reports.
3. Call `orchestrator` again with `SYNTHESIZE:` + the original question + every report, labelled by agent.
4. Relay that unified answer. Don't synthesize, add domain content or skip briefs yourself.

`claude --agent orchestrator` avoids this round-trip entirely, because the orchestrator is then the main thread and dispatches directly.

- Requests to create, change or audit agents or skills go to `meta-agent`. Alternatively, follow `.claude/skills/agent-skill-authoring/SKILL.md` directly.
- Ordinary repository chores (git, editing scripts, fixing a typo) are handled directly by the main session.
- If the user names a specialist (e.g., `@agent-tml-quantization-engineer`), call it directly. Single-specialist answers still follow that agent's report format.

## Repository map

| Path | What | Edit policy |
|---|---|---|
| `docs/01-…09-*.md` | Topic research: datasets, DSP, models, compression, runtimes, hardware/power, validation, regulatory, security/privacy | **Read-only input** for agents |
| `docs/10-sources.md` | Master bibliography S01–S133 with H/M/V verification status | **Read-only input, never an output.** Agents cite `[S##]` and report new sources in their output; humans curate the file |
| `docs/README.md` | Index, synthesis matrix, the 8 non-negotiables (§4) | Read-only input |
| `docs/expert-roster.md` | Roster, skill catalog, agent × skill matrix, handoffs, RACI | **Generated** by `scripts/gen_roster.py` |
| `scripts/team/spec.py` | **Single source of truth**: domains, skills, agents, tools, wiring, handoffs | Edit by hand |
| `scripts/team/build.py` | Renders `.claude/agents/*.md` and the roster from the spec | Run after spec edits |
| `scripts/team/validate.py` | Enforces wiring and Claude Code conventions | Must pass before commit |
| `scripts/team/check_delegation.py` | Live headless test that the orchestrator delegates | Run after routing changes |
| `scripts/gen_roster.py` | Roster/matrix renderer (reads the spec) | Run by `build.py` |
| `.claude/agents/*.md` | 33 subagents | **Generated. Never hand-edit** |
| `docs/agent-directory.md` | Links to every agent: Ask in Claude Code (prefilled session), GitHub definition, knowledge folder and upload links, commands and an example question | **Generated** from the spec (`EXAMPLES`) |
| `docs/agent-brains.md` | Model brain + persona (first name, voice, working style) for every agent, with the reason for each choice | **Generated** from `BRAINS` / `PERSONAS` in the spec |
| `.claude/skills/<slug>/SKILL.md` | 35 skills | Edit by hand |
| `exports/rafael-tml-biosignal-ml-architect.zip` | Rafael (`tml-biosignal-ml-architect`) as a standalone Claude skill (Customize → Skills upload), with its persona, instructions, skills, knowledge and research | **Generated** by `scripts/team/export_skill.py`; test with `scripts/team/test_skill_export.py --live` |
| `knowledge/<agent>/` | Per-agent curated knowledge (33 folders). Each agent reads its folder **before answering** | `README.md` is generated (document types, formats, curation rules, upload steps). `INDEX.md` and documents are human-curated. **Read-only for agents** |

## Architecture

```
user ─▶ main session ──(routing rule above)──▶ orchestrator (ORC-0)
                                                  │  query-routing: classify → minimal agent set + challenger → self-contained briefs
                                                  ├─ wave 1 (parallel builders) ─▶ cln-* sig-* tml-* emb-* hwp-* val-* reg-* sec-* prd-*
                                                  ├─ wave 2 (dependents + challengers) ─▶ red-evidence-leakage-auditor / red-adversarial-ml-tester / red-device-pentester
                                                  └─ cross-domain-synthesis: conflict log → precedence → unified answer ─▶ user
meta-agent (META-0) ── spec.py → build.py → validate.py ──▶ .claude/agents, .claude/skills, docs/expert-roster.md
```

**Depth:** main → orchestrator → specialist is 2 layers, within Claude Code's default limit of 3. Specialists have no `Agent` tool, so they can't nest further. All coordination flows through the orchestrator.

**Depth-limited environments:** some environments, including this repo's cloud container, set `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`. That disables nesting, so the orchestrator-as-subagent has no `Agent` tool and uses the DISPATCH-REQUIRED → SYNTHESIZE round-trip above. Two alternatives:

- Run `claude --agent orchestrator`, where depth 0 means direct dispatch.
- Raise the limit yourself in your own settings, for example `"env": {"CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "2"}`. This is a deliberate human decision about agent oversight, so the repository doesn't ship that setting.

### Agents (33 = 30 specialists + evidence librarian + orchestrator + meta agent; 11 domains)

| Domain | Agents |
|---|---|
| Clinical Physiology (CLN) | `cln-cardiac-electrophysiologist`, `cln-hemodynamics-physiologist`, `cln-optical-physiology-specialist`, `cln-alarm-safety-specialist` |
| Signal Processing (SIG) | `sig-ecg-dsp-engineer`, `sig-ppg-motion-engineer`, `sig-sqi-fusion-engineer` |
| TinyML (TML) | `tml-biosignal-ml-architect`, `tml-quantization-engineer`, `tml-distillation-scientist`, `tml-biosignal-data-engineer` |
| Embedded (EMB) | `emb-ml-runtime-engineer`, `emb-firmware-architect`, `emb-verification-engineer` |
| Hardware & Power (HWP) | `hwp-low-power-hardware-engineer`, `hwp-power-characterization-engineer`, `hwp-safety-emc-engineer` |
| Validation (VAL) | `val-biostatistician`, `val-clinical-validation-scientist`, `val-fairness-shift-analyst` |
| Regulatory (REG) | `reg-regulatory-strategist`, `reg-pccp-specialist`, `reg-quality-risk-engineer` |
| Security & Privacy (SEC) | `sec-device-security-architect`, `sec-privacy-governance-officer` |
| Product (PRD) | `prd-systems-architect`, `prd-clinical-product-strategist` |
| Red Team (RED) | `red-adversarial-ml-tester`, `red-device-pentester`, `red-evidence-leakage-auditor` |
| Orchestration & Meta (ORC) | `orchestrator`, `meta-agent`, `evidence-librarian` (fast factual lookups) |

One-line job descriptions, skills per agent, the full matrix and handoffs are in `docs/expert-roster.md`.

### Model brains and personas

Every agent sets `model:` in its frontmatter. Each choice and its reason is documented in `docs/agent-brains.md`:

| Brain | Used for | Agents |
|---|---|---|
| `opus` | Deep clinical/statistical judgment, architecture trade-offs, regulatory/safety analysis, red-teaming | 18: all CLN, TML-1 architect, all VAL, all REG, both SEC, PRD-1, all RED, HWP-3 safety/EMC |
| `sonnet` | Domain implementation, signal/ML engineering, synthesis | 13: all SIG, TML-2/3/4, EMB-1/2, HWP-1/2, PRD-2, `orchestrator`, `meta-agent` |
| `haiku` | Fast lookups, schema checks, routing | 2: `evidence-librarian`, `emb-verification-engineer` |

- The orchestrator **never passes a per-call `model`** on Agent calls, which would override the frontmatter brain.
- Every agent has a **persona**: a first name, voice and working style. For example, Rafael is the TinyML & Edge Biosignal Architect and Ada is the orchestrator. Persona never overrides evidence, the non-negotiables or the report format.

### Knowledge-first rule

- Every agent's prompt starts with **Step 0: read your knowledge folder before answering**:
  1. Glob `knowledge/<agent>/**`.
  2. Read `README.md` and `INDEX.md`.
  3. Read every relevant indexed document.
  4. Read any unindexed upload, treated as unreviewed (status V).
  5. List the exact files read in the answer.
- Precedence: curated knowledge (newer, reviewed) → `docs/` research → web. Conflicts are flagged, not silently resolved.
- Each agent's `knowledge/<agent>/README.md` defines the **exact document types, formats, file naming and required metadata** it accepts (from `KNOWLEDGE` in `scripts/team/spec.py`), plus the curation rules:
  - No PHI; no credentialed or licensed full texts.
  - H/M/V status and review dates on every file.
  - Supersede rather than overwrite.
  - Agents never write to `knowledge/`.

### Skill wiring model (strict)

Based on the Claude Code subagent and skills docs:

- Each agent lists its skills in the `skills:` frontmatter. Claude Code **preloads the full content** of each one at startup.
- **No agent has the `Skill` tool**, so none can invoke a skill it wasn't assigned. Wiring is exactly the matrix in `docs/expert-roster.md`.
- No skill sets `disable-model-invocation: true`, because that would block preloading.
- Specialists and the orchestrator set `omitClaudeMd: true`. They work from their own prompt plus the orchestrator's brief, and this file's main-session routing rule isn't for them. The meta agent keeps `CLAUDE.md`.
- Red-team agents are **read-only** (no Edit/Write) so they stay independent challengers.

Most-shared skills (integration seams): `evidence-grading`, `clinical-metrics-reporting`, `bit-exact-parity`, `patient-split-manifest`, `ml-risk-analysis`, `tradeoff-modeling`, `energy-budgeting`, `sqi-engine`.

### Orchestrator mechanics

- **Allowlist:** `tools: Agent(<30 specialists>, meta-agent), Read, Grep, Glob, Bash, Write, Edit`. Claude Code enforces the `Agent(...)` type list only when the orchestrator runs as the **main thread** (`claude --agent orchestrator`). As a subagent the list is ignored, so the same routing rules are also stated in its prompt.
- **Procedure:** `query-routing` → parallel wave 1 → wave 2 (dependents + challengers) → `cross-domain-synthesis` → unified response with a conflict log and an "Agents consulted" section.
- **Conflict precedence:** patient safety & essential performance → regulatory/legal → clinical validity of evidence → security/privacy → technical feasibility → product value. A lower tier overrides a higher one only by explicit human risk acceptance, which the orchestrator flags.
- **Limits:** at most 20 concurrent subagents per session (Claude Code default). The orchestrator normally uses 2–6.

## How to use

The full guide, with exact syntax and five ready-made cross-disciplinary prompts, is [`docs/how-to-talk-to-your-experts.md`](docs/how-to-talk-to-your-experts.md). One-click links to every agent (Claude Code and GitHub) are in [`docs/agent-directory.md`](docs/agent-directory.md).

```bash
claude --agent orchestrator          # whole session runs as the orchestrator; Agent allowlist enforced
```

- In a normal session, just ask. The routing rule sends biosignal questions to `orchestrator`.
- Target one expert with `@agent-<name>`, e.g. `@agent-reg-pccp-specialist draft a PCCP for threshold changes`.
- Run a skill directly in the main session with `/<skill-slug>`, e.g. `/leakage-audit`.

## Workflows

1. **Cross-domain question.** The orchestrator routes to 2–6 specialists plus a challenger, synthesizes, and returns one answer with attributed recommendations, conflict resolutions, budgets, dissent, next actions and agents consulted.
2. **Design review / claim check.** Builders produce artefacts. `red-evidence-leakage-auditor` checks every metric against the non-negotiables. `red-adversarial-ml-tester` and `red-device-pentester` attack models and firmware. Findings feed `reg-quality-risk-engineer`.
3. **Model change.**
   - `tml-quantization-engineer` → `emb-ml-runtime-engineer` (bit-exact on target).
   - `hwp-power-characterization-engineer` (energy envelope).
   - `val-*` (per-class and subgroup non-inferiority).
   - `reg-pccp-specialist` checks the change against the PCCP acceptance criteria.
4. **Teach an agent.**
   1. Upload a document to `knowledge/<agent>/<type-folder>/` on GitHub (*Add file → Upload files*) and commit to `main`.
   2. Add its `INDEX.md` row.
   3. Pull `main`.
   4. Ask the agent. It names the files it read.
5. **New dataset.** `tml-biosignal-data-engineer` harmonizes and writes split manifests. `cln-cardiac-electrophysiologist` maps labels. `sec-privacy-governance-officer` reviews DUA/de-identification. `red-evidence-leakage-auditor` audits.
6. **Change the team.** `meta-agent` (or a human):
   1. Edit `scripts/team/spec.py`, and add or edit `SKILL.md` content.
   2. Run `python3 scripts/team/build.py`.
   3. Run `python3 scripts/team/validate.py`.
   4. Update this file if counts or architecture changed.

## Team rules (all agents)

1. The 8 non-negotiables in `docs/README.md` §4: patient-level splits, on-target quantized metrics, per-class/subgroup CIs, false alarms/day plus coverage, bit-exact parity, pinned SOUP/SBOM, PCCP-mapped changes, waveforms as PHI.
2. Cite `[S##]` from `docs/10-sources.md` with H/M/V status. Never present V-status claims as settled.
3. `docs/` research files are inputs. `docs/10-sources.md` is **never an output**: agents don't edit it or list it as a deliverable.
4. Regulatory content is not legal advice. Flag items for qualified counsel and re-verify guidance versions.

## Verification

```bash
python3 scripts/team/validate.py
```

```bash
claude plugin validate .claude/agents
```

```bash
python3 scripts/team/check_delegation.py
```

```bash
python3 scripts/team/check_delegation.py --mode main
```

- `validate.py` checks: counts (25–75), names, each agent's `model` matches its documented brain, a distinct persona in every prompt, `docs/agent-brains.md` and `docs/agent-directory.md` in sync (with links for every agent), the knowledge-first Step 0 in every prompt, a knowledge folder with generated README and INDEX for every agent (with ≥3 document types each), strict skill wiring, no `Skill`/`Agent` tools on specialists, read-only red team, orchestrator allowlist = all specialists + meta, files in sync with the spec, roster in sync, skill frontmatter rules, and that `10-sources.md` is never an output.
- `claude plugin validate .claude/agents` is the official frontmatter parse check.
- `check_delegation.py` is a live test that the orchestrator delegates in parallel, includes a challenger and returns the unified format. `--mode main` checks that the main session routes to the orchestrator.
- Headless `init` events confirm that Claude Code loads all 33 agents and 35 skills.
