"""Generate docs/expert-roster.md from the team spec so the matrix and counts stay consistent.

Data lives in scripts/team/spec.py (shared with scripts/team/build.py, which renders
.claude/agents/). Usage (from the repo root):
    python3 scripts/gen_roster.py > docs/expert-roster.md
(scripts/team/build.py runs this for you.)
"""
import sys
from collections import OrderedDict

import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "team"))
import spec  # noqa: E402  (scripts/team/spec.py is the single source of truth)

DOMAINS = spec.DOMAINS
SKILLS = spec.SKILLS
# Roster tuples: (code, domain, title, one-liner, docs, skills)
ROLES = [(a["code"], a["domain"], f'{a["title"]} (`{a["slug"]}`)', a["line"], a["docs"], a["skills"])
         for a in spec.ALL_AGENTS]
N_SPECIALISTS = len([r for r in spec.ROLES if r["domain"] != "ORC"])
SUPPORT = [r["title"].lower() for r in spec.ROLES if r["domain"] == "ORC"]  # e.g. the evidence librarian

skill_ids = [s[0] for s in SKILLS]
skill_name = {s[0]: s[1] for s in SKILLS}
for r in ROLES:
    for sk in r[5]:
        assert sk in skill_name, (r[0], sk)
users = {sid: [r[0] for r in ROLES if sid in r[5]] for sid in skill_ids}
for sid, u in users.items():
    assert u, f"unused skill {sid}"

out = []
w = out.append
w("# Expert Agent Roster & Skill Matrix")
w("")
w("> **Author stance:** principal systems & clinical-AI architect.")
w("> **Basis:** the research in `docs/01`–`09`, with citations by ID from [`10-sources.md`](10-sources.md).")
w("> **Purpose:** the blueprint for the expert-agent team, covering who exists, what each one owns, and which reusable skills they share.")
w("")
w(f"**Summary:** {len(ROLES)} agents ({N_SPECIALISTS} specialists{"".join(" + " + s for s in SUPPORT)} + orchestrator + meta agent) across {len(DOMAINS)} domains share {len(SKILLS)} reusable skills. "
  f"{sum(1 for u in users.values() if len(u) > 1)} of the {len(SKILLS)} skills are used by more than one agent.")
w("")
w("---")
w("")
w("**Implementation:** each agent is a Claude Code project subagent at `.claude/agents/<slug>.md`. Each skill is a project skill at `.claude/skills/<skill-slug>/SKILL.md`. Agents preload exactly the skills listed here through the `skills:` frontmatter field, and specialists have no `Skill` or `Agent` tool. See `CLAUDE.md` for the architecture and workflows.")
w("")
w("## 1. Design principles for the team")
w("")
w("1. **Separation of builder and challenger.** Every artefact that supports a clinical or regulatory claim has a builder role and an independent challenger from the Red Team or Validation domain. Example: TML-2 quantizes and RED-1 attacks the quantized model; VAL-2 reports and RED-3 audits the report.")
w("2. **Shared skills, single source of truth.** A skill such as `bit-exact-parity` is defined once and reused by DSP, ML, firmware, verification and regulatory agents. That way the evidence an engineer generates is the evidence the PCCP cites.")
w("3. **Grounded in the non-negotiables** (`README.md` §4): patient-level splits, on-target quantized metrics, per-class and per-subgroup reporting, false alarms per day plus coverage, bit-exact parity, pinned SOUP and SBOM, a PCCP-mapped change for every model update, and waveforms treated as PHI.")
w("4. **Every agent cites.** All agents use `SK01 evidence-grading` and cite `[S##]` IDs, tagging claims H/M/V.")
w("")
w("## 2. Roster")
w("")
for dcode, dname in DOMAINS.items():
    w(f"### {dname} (`{dcode}`)")
    w("")
    w("| Code | Role | One-line job description | Primary docs | Skills |")
    w("|---|---|---|---|---|")
    for r in ROLES:
        if r[1] != dcode:
            continue
        sk = ", ".join(f"`{s}`" for s in sorted(r[5]))
        w(f"| **{r[0]}** | {r[2]} | {r[3]} | {r[4]} | {sk} |")
    w("")

w("## 3. Reusable skill catalog")
w("")
w("Each skill is a reusable capability: a prompt module, tool bundle or script library that any agent listed in **Used by** loads. **Reuse** is the number of agents sharing the skill.")
w("")
w("| ID | Skill | What it does | Research basis (docs · sources) | Output artefact | Used by | Reuse |")
w("|---|---|---|---|---|---|---|")
for s in SKILLS:
    u = users[s[0]]
    w(f"| `{s[0]}` | **{s[1]}** | {s[2]} | {s[3]} · {s[4]} | {s[5]} | {', '.join(u)} | {len(u)} |")
w("")

w("## 4. Skill matrix: agents × skills")
w("")
w("● marks a skill the agent uses. Columns are agent codes (see §2). The **Σ** column counts the agents sharing each skill, and the bottom row counts the skills each agent carries.")
w("")
codes = [r[0] for r in ROLES]
w("| Skill | " + " | ".join(codes) + " | Σ |")
w("|---|" + "|".join([":-:"] * len(codes)) + "|:-:|")
for s in SKILLS:
    cells = ["●" if s[0] in r[5] else "" for r in ROLES]
    w(f"| `{s[0]}` {s[1]} | " + " | ".join(cells) + f" | **{len(users[s[0]])}** |")
w("| **Skills per agent** | " + " | ".join(str(len(r[5])) for r in ROLES) + " | |")
w("")

w("## 5. Skill sharing across domains")
w("")
w("The same matrix rolled up by domain. A cell lists which agents in that domain use the skill. Skills that cross three or more domains are the integration seams, and their definitions must stay stable.")
w("")
w("| Skill | " + " | ".join(DOMAINS.keys()) + " | Domains |")
w("|---|" + "|".join(["---"] * len(DOMAINS)) + "|:-:|")
role_domain = {r[0]: r[1] for r in ROLES}
cross = []
for s in SKILLS:
    row = []
    nd = 0
    for d in DOMAINS:
        us = [c for c in users[s[0]] if role_domain[c] == d]
        if us:
            nd += 1
        row.append(", ".join(us))
    cross.append((nd, s))
    w(f"| `{s[0]}` {s[1]} | " + " | ".join(row) + f" | {nd} |")
w("")
cross.sort(key=lambda x: (-x[0], x[1][0]))
w("**Most-shared skills (integration seams):** " + "; ".join(
    f"`{s[1]}` ({n} domains, {len(users[s[0]])} agents)" for n, s in cross[:8]) + ".")
w("")

w("## 6. Handoff pipeline (who feeds whom)")
w("")
w("```")
w("CLN-1/2/3 ─(label taxonomy, clinical definitions)─▶ TML-4 ─(harmonized data + split manifests)─▶ SIG-1/2/3")
w("   SIG-* ─(causal DSP + SQI + golden vectors)─▶ TML-1/3 ─(FP32 teacher/student)─▶ TML-2 ─(INT8 model + delta report)─▶ EMB-1")
w("   EMB-1 ─(on-target model, arena, parity)─▶ EMB-2 / HWP-2 ─(firmware build, µJ/inference, lifetime)─▶ EMB-3 (62304 CI evidence)")
w("   EMB-3 + TML-2 ─▶ VAL-1/2/3 ─(metrics, CIs, subgroups)─▶ REG-2 (PCCP) / REG-3 (risk file) / REG-1 (submission strategy)")
w("   SEC-1/2 ─(threat model, SBOM, PIA)─▶ REG-1/3          PRD-1 arbitrates trade-offs; PRD-2 aligns claims ↔ evidence")
w("   RED-1 ◀── TML-2, EMB-1      RED-2 ◀── EMB-2, SEC-1      RED-3 ◀── VAL-2, TML-4      (findings ─▶ REG-3 risk file)")
w("   orchestrator ─(routing plan + self-contained briefs)─▶ any specialists in parallel ─(reports)─▶ orchestrator ─(conflict log + unified answer)─▶ user")
w("   meta-agent ─(spec.py edits → build → validate)─▶ .claude/agents, .claude/skills, docs/expert-roster.md")
w("```")
w("")

w("## 7. Ownership of key deliverables (RACI-lite)")
w("")
w("| Deliverable | Responsible | Accountable | Consulted | Challenger |")
w("|---|---|---|---|---|")
for row in [
    ("Patient-level split manifests", "TML-4", "VAL-2", "CLN-1, VAL-1", "RED-3"),
    ("Causal DSP + SQI spec with golden vectors", "SIG-1, SIG-2, SIG-3", "PRD-1", "EMB-1, EMB-3", "RED-1"),
    ("Quantized on-target model package", "TML-2, EMB-1", "TML-1", "HWP-2, VAL-1", "RED-1"),
    ("Energy budget and battery-life claim", "HWP-2", "HWP-1", "EMB-2, PRD-2", "RED-3"),
    ("Alarm specification", "CLN-4", "CLN-1", "SIG-3, EMB-2, VAL-1", "RED-3"),
    ("Clinical validation protocol and report", "VAL-2", "VAL-1", "CLN-1, CLN-3, VAL-3", "RED-3"),
    ("Subgroup / skin-tone performance report", "VAL-3", "VAL-1", "CLN-3, REG-2", "RED-3"),
    ("PCCP", "REG-2", "REG-1", "TML-2, EMB-1, VAL-1, SEC-1", "RED-3"),
    ("Risk management file (14971 + TIR34971)", "REG-3", "REG-1", "all domains", "RED-1, RED-2"),
    ("Threat model + SBOM (524B)", "SEC-1", "REG-3", "EMB-2, EMB-1", "RED-2"),
    ("Privacy impact assessment / de-identification", "SEC-2", "REG-1", "TML-4, PRD-2", "RED-2"),
    ("Intended use, claims and labeling", "PRD-2", "REG-1", "CLN-1, VAL-2", "RED-3"),
    ("Architecture decision records", "PRD-1", "PRD-1", "all leads", "RED-3"),
    ("Unified cross-domain answer + conflict log", "ORC-0", "ORC-0", "routed specialists", "RED-3"),
    ("Agent / skill definitions", "META-0", "PRD-1", "ORC-0", "validate.py"),
]:
    w("| " + " | ".join(row) + " |")
w("")

w("## 8. Agent instantiation template")
w("")
w("This skeleton shows the fields each agent definition carries. `scripts/team/build.py` renders the real files in `.claude/agents/` from `scripts/team/spec.py`:")
w("")
w("```yaml")
w("name: <code>-<slug>            # e.g. TML-2-quantization-engineer")
w("role: <one-line job description from §2>")
w("context:")
w("  - docs/README.md            # non-negotiables + synthesis matrix")
w("  - docs/<primary docs>")
w("  - docs/10-sources.md           # cite [S##]; tag H/M/V")
w("skills: [<SK ids from §2>]")
w("inputs:  <artefacts from upstream agents (§6)>")
w("outputs: <artefacts in §3 'Output artefact' for owned skills>")
w("acceptance:")
w("  - cites sources by ID; flags V-status claims")
w("  - respects non-negotiables (patient splits, on-target metrics, per-class/subgroup, coverage, parity, SBOM, PCCP mapping, PHI)")
w("challenger: <RED-x / VAL-x from §7>")
w("```")
w("")
w("## 9. Gaps & scaling notes")
w("")
w("- **Pediatric / special populations.** No dedicated role yet. If the intended use expands, add a pediatric cardiologist and extend `SK18`.")
w("- **Reimbursement / market access** is outside the current research corpus. Research it before adding a role.")
w("- **Cuffless BP** (ISO 81060-2 / IEEE 1708) would need a vascular physiologist and new PulseDB-based skills if it enters scope.")
top8 = {s[0] for _, s in cross[:8]}
n_dep = sum(1 for r in ROLES if top8 & set(r[5]))
w(f"- **Scaling:** the 8 most-shared skills listed in §5 should be implemented and version-controlled first, because {n_dep} of the {len(ROLES)} agents use at least one of them.")
w("")
sys.stdout.write("\n".join(out) + "\n")
