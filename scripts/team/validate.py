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
    # model brain + persona (task 3; checked once the spec defines them)
    if build.HAS_BRAINS:
        want_model = spec.BRAINS.get(name, (None,))[0]
        if fmd.get("model") not in ("opus", "sonnet", "haiku"):
            err(f"{name}: model must be opus, sonnet or haiku (got {fmd.get('model')!r})")
        elif fmd.get("model") != want_model:
            err(f"{name}: model {fmd.get('model')} != BRAINS {want_model}")
    if build.HAS_PERSONAS:
        pname = spec.PERSONAS.get(name, ("",))[0]
        if not pname or f"You are **{pname}**" not in body:
            err(f"{name}: persona {pname!r} missing from prompt")
    # knowledge-first instruction (task 2)
    if f"knowledge/{name}/README.md" not in body or "before answering" not in body:
        err(f"{name}: prompt must require reading knowledge/{name}/ before answering")
    kdir = os.path.join(ROOT, "knowledge", name)
    for fn in ("README.md", "INDEX.md"):
        if not os.path.exists(os.path.join(kdir, fn)):
            err(f"{name}: missing knowledge/{name}/{fn}")
    if os.path.exists(os.path.join(kdir, "README.md")) and \
            open(os.path.join(kdir, "README.md"), encoding="utf-8").read() != build.render_knowledge_readme(a):
        err(f"{name}: knowledge README out of date; run build.py")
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

# ---- knowledge coverage (task 2) ----
missing_k = {a["slug"] for a in spec.ALL_AGENTS} - set(spec.KNOWLEDGE)
if missing_k:
    err(f"KNOWLEDGE has no document types for: {sorted(missing_k)}")
for slug, rows in spec.KNOWLEDGE.items():
    if len(rows) < 3:
        err(f"{slug}: define at least 3 accepted document types")
    for row in rows:
        if len(row) != 4 or not all(row):
            err(f"{slug}: knowledge row must be (type, folder, format, naming): {row}")

# ---- personas distinct, brains doc in sync (task 3) ----
if build.HAS_PERSONAS:
    pn = [p[0] for p in spec.PERSONAS.values()]
    if len(pn) != len(set(pn)):
        err("persona first names must be distinct")
if build.HAS_BRAINS and build.HAS_PERSONAS:
    bp = os.path.join(ROOT, "docs", "agent-brains.md")
    if not os.path.exists(bp) or open(bp, encoding="utf-8").read() != build.render_brains_doc():
        err("docs/agent-brains.md is out of date; run build.py")
kroot = os.path.join(ROOT, "knowledge")
stray = set(os.listdir(kroot)) - {a["slug"] for a in spec.ALL_AGENTS} - {"README.md"} if os.path.isdir(kroot) else set()
if stray:
    err(f"knowledge/ has folders for unknown agents: {sorted(stray)}")
if build.HAS_BRAINS:
    notes.append("brains: " + ", ".join(f"{m}={sum(1 for b in spec.BRAINS.values() if b[0]==m)}" for m in ("opus", "sonnet", "haiku")))
notes.append(f"knowledge folders: {sum(os.path.isdir(os.path.join(kroot, a['slug'])) for a in spec.ALL_AGENTS)}/{len(spec.ALL_AGENTS)}")

# ---- agent directory (links to every agent) in sync ----
if hasattr(spec, "EXAMPLES"):
    missing_ex = {a["slug"] for a in spec.ALL_AGENTS} - set(spec.EXAMPLES)
    if missing_ex:
        err(f"EXAMPLES missing for: {sorted(missing_ex)}")
    dp = os.path.join(ROOT, "docs", "agent-directory.md")
    if not os.path.exists(dp) or open(dp, encoding="utf-8").read() != build.render_directory():
        err("docs/agent-directory.md is out of date; run build.py")
    else:
        d = open(dp, encoding="utf-8").read()
        for a in spec.ALL_AGENTS:
            if f"/blob/main/.claude/agents/{a['slug']}.md" not in d or f"/tree/main/knowledge/{a['slug']})" not in d:
                err(f"agent-directory.md lacks GitHub links for {a['slug']}")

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
