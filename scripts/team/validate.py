"""Validate the expert-agent team against Claude Code conventions and the team's wiring rules.

Usage (from the repo root):  python3 scripts/team/validate.py
Exit code 0 = all checks pass. Requires PyYAML.
"""
import os
import re
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import spec  # noqa: E402
import build  # noqa: E402

AGENTS_DIR = os.path.join(ROOT, ".claude", "agents")
SKILLS_DIR = os.path.join(ROOT, ".claude", "skills")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
errors, notes = [], []


def err(msg):
    errors.append(msg)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---\n"):
        err(f"{path}: frontmatter must start on line 1")
        return {}, text
    end = text.index("\n---\n", 4)
    try:
        return yaml.safe_load(text[4:end]) or {}, text[end + 5:]
    except yaml.YAMLError as e:
        err(f"{path}: YAML does not parse: {e}")
        return {}, text


def tool_list(tools):
    # split on commas not inside parentheses
    return [t.strip() for t in re.split(r",(?![^()]*\))", tools or "") if t.strip()]


skill_slugs = {s[1] for s in spec.SKILLS}
skill_by_id = {s[0]: s[1] for s in spec.SKILLS}
specialists = {a["slug"] for a in spec.ROLES}

# ---- counts ----
n = len(spec.ALL_AGENTS)
if not 25 <= n <= 75:
    err(f"agent count {n} outside 25–75")
ids = [s[0] for s in spec.SKILLS]
if len(ids) != len(set(ids)) or len(skill_slugs) != len(spec.SKILLS):
    err("duplicate skill id or slug in spec")

# ---- agents ----
files = sorted(f for f in os.listdir(AGENTS_DIR) if f.endswith(".md"))
names, desc_chars = set(), 0
for f in files:
    fmd, body = frontmatter(os.path.join(AGENTS_DIR, f))
    name, desc = fmd.get("name"), fmd.get("description")
    if not name or not desc:
        err(f"{f}: name and description are required")
        continue
    if not NAME_RE.match(name) or len(name) > 256:
        err(f"{f}: invalid name {name!r}")
    if name in names:
        err(f"duplicate agent name {name}")
    names.add(name)
    desc_chars += len(desc)
    tools = tool_list(fmd.get("tools"))
    bare = [re.sub(r"\(.*\)$", "", t) for t in tools]
    a = build.BY_SLUG.get(name)
    if a is None:
        err(f"{f}: agent {name} not in spec")
        continue
    want = [skill_by_id[s] for s in a["skills"]]
    got = fmd.get("skills") or []
    if sorted(got) != sorted(want):
        err(f"{name}: skills {got} != spec {want}")
    for s in got:
        if s not in skill_slugs:
            err(f"{name}: unknown skill {s}")
    if "Skill" in bare:
        err(f"{name}: must not have the Skill tool (strict wiring via preloaded skills only)")
    if name != spec.META["slug"] and fmd.get("omitClaudeMd") is not True:
        err(f"{name}: must set omitClaudeMd: true (takes context from its prompt + brief)")
    if name in specialists:
        if "Agent" in bare:
            err(f"{name}: specialists must not spawn agents")
        if a["domain"] == "RED" and ({"Edit", "Write"} & set(bare)):
            err(f"{name}: red-team agents must be read-only (no Edit/Write)")
        for d in a["deliverables"]:
            if "10-sources" in d:
                err(f"{name}: 10-sources.md listed as a deliverable")
    if name == spec.ORCHESTRATOR["slug"]:
        agent_entries = [t for t in tools if t.startswith("Agent(")]
        if len(agent_entries) != 1:
            err("orchestrator: needs exactly one Agent(...) allowlist entry")
        else:
            allowed = {x.strip() for x in agent_entries[0][6:-1].split(",")}
            expected = specialists | {spec.META["slug"]}
            if allowed != expected:
                err(f"orchestrator allowlist mismatch: missing {sorted(expected - allowed)}, extra {sorted(allowed - expected)}")
    # body must match what build.py renders (no hand edits)
    renderer = {spec.ORCHESTRATOR["slug"]: build.render_orchestrator, spec.META["slug"]: build.render_meta}.get(name, build.render_specialist)
    if open(os.path.join(AGENTS_DIR, f), encoding="utf-8").read() != renderer(a):
        err(f"{name}: file differs from build.py output; run scripts/team/build.py (don't hand-edit)")
missing = {a["slug"] for a in spec.ALL_AGENTS} - names
if missing:
    err(f"agents in spec but missing on disk: {sorted(missing)}")
if desc_chars / 4 > 15000:
    err(f"combined agent descriptions ≈{desc_chars // 4} tokens exceed 15k")
notes.append(f"agents: {len(names)} | combined description ≈{desc_chars // 4} tokens")

# ---- skills ----
used = {skill_by_id[s] for a in spec.ALL_AGENTS for s in a["skills"]}
for slug in sorted(skill_slugs):
    path = os.path.join(SKILLS_DIR, slug, "SKILL.md")
    if not os.path.exists(path):
        err(f"skill {slug}: missing {path}")
        continue
    fmd, body = frontmatter(path)
    if fmd.get("name") != slug:
        err(f"skill {slug}: frontmatter name {fmd.get('name')!r} != directory")
    d = fmd.get("description", "")
    if not d:
        err(f"skill {slug}: description required")
    if len(d) + len(fmd.get("when_to_use", "") or "") > 1536:
        err(f"skill {slug}: description + when_to_use exceed 1,536 chars")
    if str(fmd.get("disable-model-invocation", "false")).lower() in ("true", "yes", "on", "1"):
        err(f"skill {slug}: disable-model-invocation blocks preloading into subagents")
    sid = (fmd.get("metadata") or {}).get("id")
    if skill_by_id.get(sid) != slug:
        err(f"skill {slug}: metadata.id {sid!r} does not match spec")
    if len(open(path, encoding="utf-8").read().splitlines()) > 500:
        err(f"skill {slug}: SKILL.md over 500 lines")
    if slug not in used:
        err(f"skill {slug}: not wired to any agent")
    # 10-sources.md must never be an output
    out = re.search(r"^## Output\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    if out:
        for line in out.group(1).splitlines():
            if "10-sources" in line and not re.search(r"\b(never|not|no)\b", line, re.I):
                err(f"skill {slug}: Output section names 10-sources.md as an output")
    for line in body.splitlines():
        if re.search(r"(append|add|write|edit)\w*\s+(\w+\s+){0,3}(to|into)\s+`?docs/10-sources", line, re.I) \
                and not re.search(r"\b(never|not|don't|do not)\b", line, re.I):
            err(f"skill {slug}: instructs writing to docs/10-sources.md: {line.strip()[:80]}")
extra = set(os.listdir(SKILLS_DIR)) - skill_slugs
if extra:
    err(f"skill directories not in spec: {sorted(extra)}")
for s in spec.SKILLS:
    if "10-sources" in s[5] and "never" not in s[5]:
        err(f"spec skill {s[0]}: artefact names 10-sources.md")
notes.append(f"skills: {len(skill_slugs)} | all wired: {skill_slugs <= used}")

# ---- roster in sync ----
roster = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "gen_roster.py")],
                        capture_output=True, text=True, check=True).stdout
if roster != open(os.path.join(ROOT, "docs", "expert-roster.md"), encoding="utf-8").read():
    err("docs/expert-roster.md is out of date; run scripts/team/build.py")

for n_ in notes:
    print("·", n_)
if errors:
    print(f"\nFAIL: {len(errors)} problem(s)")
    for e in errors:
        print("  ✗", e)
    sys.exit(1)
print("\nPASS: all team checks")
