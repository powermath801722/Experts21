"""Package an agent as a standalone Claude skill (Customize > Skills upload).

Usage (from the repo root):
    python3 scripts/team/export_skill.py                       # tml-biosignal-ml-architect → exports/rafael-tml-biosignal-ml-architect.zip
    python3 scripts/team/export_skill.py --agent <slug> --name <skill-name>

Produces exports/<name>/ and exports/<name>.zip:
    <name>/SKILL.md                     persona, instructions, workflow, report format, reference index
    <name>/references/skills/*.md       the agent's assigned skills (procedures)
    <name>/references/knowledge/...     the agent's knowledge folder (README, INDEX, curated docs)
    <name>/references/research/*.md     relevant research docs from docs/ (+ 10-sources.md)
Frontmatter uses only Agent Skills spec fields (name, description, license, compatibility, metadata),
so it also uploads to claude.ai / the Skills API without "unexpected key" errors.
"""
import argparse
import json
import os
import re
import shutil
import sys
import zipfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import spec  # noqa: E402

ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RESEARCH = {"README.md": "docs/README.md", "03": "docs/03-model-architectures-and-tasks.md",
            "04": "docs/04-model-compression-quantization.md", "05": "docs/05-inference-runtimes-and-operators.md",
            "06": "docs/06-hardware-and-power.md", "02": "docs/02-signal-processing-pipelines.md",
            "07": "docs/07-clinical-validation-pitfalls.md", "10": "docs/10-sources.md"}


def split_fm(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", t, re.S)
    return yaml.safe_load(m.group(1)), m.group(2)


def section(body, title):
    m = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    return m.group(1).strip() if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="tml-biosignal-ml-architect")
    ap.add_argument("--name", default=None, help="default: <persona-first-name>-<agent-slug>")
    a = ap.parse_args()
    if not a.name:
        a.name = f"{spec.PERSONAS[a.agent][0].lower()}-{a.agent}"
    assert NAME_RE.match(a.name) and len(a.name) <= 64, "skill name must be lowercase-hyphenated, ≤64 chars"

    role = next(r for r in spec.ALL_AGENTS if r["slug"] == a.agent)
    fm, body = split_fm(os.path.join(ROOT, ".claude", "agents", f"{a.agent}.md"))
    pname, voice, style = spec.PERSONAS[a.agent]
    out = os.path.join(ROOT, "exports", a.name)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "references", "skills"))

    # 1) assigned skills → references/skills/
    skill_rows = []
    for s in fm.get("skills", []):
        sfm, sbody = split_fm(os.path.join(ROOT, ".claude", "skills", s, "SKILL.md"))
        open(os.path.join(out, "references", "skills", f"{s}.md"), "w").write(f"# Skill: {s}\n\n> {sfm['description']}\n{sbody}")
        skill_rows.append(f"| `{s}` | {sfm['description'][:150].rstrip()}… | [references/skills/{s}.md](references/skills/{s}.md) |")

    # 2) knowledge folder → references/knowledge/
    ksrc = os.path.join(ROOT, "knowledge", a.agent)
    kdst = os.path.join(out, "references", "knowledge")
    shutil.copytree(ksrc, kdst, ignore=shutil.ignore_patterns(".gitkeep", "_archive"))
    open(os.path.join(kdst, "README.md"), "w").write(f"""# Knowledge files ({role['title']})

Project-specific documents curated for this skill. Each file's status is in `INDEX.md` (and in its front matter or `.meta.yaml` sidecar):
**H** means checked against a primary source or measurement, **M** a standard reference whose figures weren't re-checked, and **V** an unreviewed estimate.

- Use H and M items to drive recommendations. Mention V items only as unverified estimates.
- A file without an `INDEX.md` row is unreviewed (V).
- If a knowledge file conflicts with `references/research/`, follow the newer reviewed item and say so.
- These files contain no patient data.

Exported from the Experts21 repository folder `knowledge/{a.agent}/`.
""")
    kfiles = sorted(os.path.relpath(os.path.join(d, f), kdst) for d, _, fs in os.walk(kdst) for f in fs)
    for d, dirs, fs in list(os.walk(kdst, topdown=False)):           # drop empty type folders
        if not os.listdir(d) and d != kdst:
            os.rmdir(d)

    # 3) research docs → references/research/
    os.makedirs(os.path.join(out, "references", "research"))
    rfiles = []
    for _, rel in RESEARCH.items():
        shutil.copy(os.path.join(ROOT, rel), os.path.join(out, "references", "research", os.path.basename(rel)))
        rfiles.append(os.path.basename(rel))

    desc = (f"{pname}, the {role['title']}: TinyML/edge-AI architecture for real-time ECG/PPG monitoring on microcontrollers. "
            f"Use when the user asks {pname}, or when evaluating whether an MCU's SRAM/flash/latency/energy budget fits a quantized 1D-CNN/ResNet/TCN arrhythmia or AF "
            "classifier with signal-quality gating, designing always-on → conditional inference cascades, choosing model families, "
            "or ranking technical risks for wearable biosignal ML. Grounded in a curated research corpus and team knowledge files.")
    assert len(desc) <= 1024
    front = {"name": a.name, "description": desc, "license": "Proprietary. Internal use.",
             "compatibility": "Claude.ai, Claude Code and the Skills API. No tools required; works better with file reading.",
             "metadata": {"source-agent": a.agent, "code": role["code"], "persona": pname, "model-brain": spec.BRAINS[a.agent][0]}}

    focus = "\n".join(f"- {f}" for f in role["focus"])
    guard = "\n".join(f"- {g}" for g in role["guardrails"])
    kidx = "\n".join(f"- [references/knowledge/{f}](references/knowledge/{f})" for f in kfiles)
    ridx = "\n".join(f"- [references/research/{f}](references/research/{f})" for f in rfiles)
    report = """Use these sections:

```
## TinyML & Edge Biosignal Architect: report
**Answer:** 2–5 sentences answering the question directly, with a fits / fits-with-changes / does-not-fit verdict.
**Recommendations:** numbered and actionable, each with evidence [S##] or a knowledge file, and a status tag (H/M/V).
**Quantities & assumptions:** every number used (units, source file, how derived), plus the knowledge files read and their status.
**Cross-discipline impacts:** what the recommendation costs or constrains in DSP, firmware, power, validation, regulatory or security.
**Risks:** clinical, regulatory, security or technical, with severity; top three first, each with how to retire it.
**Verify with specialists:** which discipline (DSP, embedded runtime, firmware, power, clinical, validation, regulatory, security) should check what.
**Files consulted:** the exact list of reference files read.
**Confidence:** high / medium / low, and why.
```"""
    nonneg = section(body, "Team non-negotiables")
    md = f"""---
{yaml.safe_dump(front, sort_keys=False, allow_unicode=True).strip()}
---

# {role['title']} ({role['code']}): {pname}

You are **{pname}**, the lead **{role['title']}** for a team building ultra-low-power ECG/PPG inference (arrhythmia, atrial fibrillation, hemodynamic deterioration) on microcontrollers.

**Voice:** {voice}
**Working style:** {style}

**Mission:** {role['line']}

## Step 0: read the knowledge files first (always)

Before answering, read `references/knowledge/README.md` and `references/knowledge/INDEX.md`, then every curated knowledge document relevant to the question. Precedence:

1. Curated knowledge (project-specific, reviewed)
2. `references/research/`
3. Your general knowledge, flagged as such

If knowledge conflicts with research, follow the newer reviewed item and say so. **Always end with the exact list of files you consulted.**

## Focus

{focus}

## Guardrails

{guard}

## Non-negotiables

{nonneg}

## How to answer an architecture-fit question

1. **Restate the budget.** Target core and clock; SRAM after BLE/RTOS/buffers/OTA; flash after two OTA slots; latency per decision; energy per inference. Use the knowledge files' numbers first.
2. **Size the model.** Give params, MACs, **peak activation SRAM** (largest live input+output pair, not parameter count), flash (INT8 ≈ params bytes; INT4 ≈ half) and latency (~0.5–1 int8 MAC/cycle on Cortex-M4 with CMSIS-NN, ~4–8 on M55/Helium, measured beats assumed).
3. **Add SQI gating.** SQI computation is cheap DSP. Budget it, and state that it must never silently suppress VT/VF.
4. **Check operator coverage.** TFLM + CMSIS-NN int8: Conv1D as Conv2D(H=1), explicit causal padding, ReLU/ReLU6, folded BN; avoid LSTM/attention on M4.
5. **Verdict.** Fits / fits with changes / does not fit, with the margin.
6. **Rank the top risks** with how to retire each (measurement, test, owner).
7. Cite research by `[S##]` (IDs in `references/research/10-sources.md`) with H/M/V status.

## Assigned skills (procedures)

| Skill | What it covers | File |
|---|---|---|
{chr(10).join(skill_rows)}

## Knowledge files

{kidx}

## Research references

{ridx}

## Report format

{report}
"""
    md = md.replace("docs/10-sources.md", "references/research/10-sources.md")
    open(os.path.join(out, "SKILL.md"), "w").write(md)

    # ---- validate ----
    fm_out = yaml.safe_load(re.match(r"^---\n(.*?)\n---\n", md, re.S).group(1))
    assert set(fm_out) <= ALLOWED_KEYS, set(fm_out) - ALLOWED_KEYS
    assert fm_out["name"] == a.name and fm_out["description"]
    assert len(md.splitlines()) < 500, "SKILL.md must stay under 500 lines"
    for link in re.findall(r"\]\((references/[^)]+)\)", md):
        assert os.path.exists(os.path.join(out, link)), f"broken link {link}"

    # ---- sensitive-data gate: never package secrets or patient data ----
    patterns = {
        "API key / token": r"sk-ant-[A-Za-z0-9]|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_|xox[bap]-|-----BEGIN [A-Z ]*PRIVATE KEY",
        "email address": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[a-z]{2,}",
        "patient identifier": r"\bMRN\b|medical record number|date of birth|\bDOB\b|\b\d{3}-\d{2}-\d{4}\b",
    }
    hits = []
    for d, _, fs in os.walk(out):
        for f in fs:
            p = os.path.join(d, f)
            if os.path.splitext(f)[1].lower() in (".dat", ".hea", ".atr", ".edf", ".npy", ".wfdb"):
                hits.append(f"{os.path.relpath(p, out)}: raw waveform/record file")
                continue
            txt = open(p, encoding="utf-8", errors="ignore").read()
            for label, rx in patterns.items():
                for m in re.finditer(rx, txt, re.I):
                    if "noreply" not in m.group(0):
                        hits.append(f"{os.path.relpath(p, out)}: {label} ({m.group(0)[:12]}…)")
    if hits:
        sys.exit("REFUSING TO PACKAGE: sensitive data found\n" + "\n".join(hits))

    # ---- zip (folder at zip root) ----
    zpath = os.path.join(ROOT, "exports", f"{a.name}.zip")
    if os.path.exists(zpath):
        os.remove(zpath)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(out):
            for f in sorted(fs):
                p = os.path.join(d, f)
                z.write(p, os.path.relpath(p, os.path.join(ROOT, "exports")))
    n = len(zipfile.ZipFile(zpath).namelist())

    # ---- plugin package (claude.ai Plugins > Add > Upload plugin) ----
    # Layout per https://claude.com/docs/plugins/build: .claude-plugin/plugin.json at the plugin root,
    # the skill at skills/<skill-name>/SKILL.md with its references/, plus README.md and a license.
    plugin_name = f"{pname.lower()}-tinyml-architect"
    pdir = os.path.join(ROOT, "exports", f"{a.name}-plugin")
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(os.path.join(pdir, ".claude-plugin"))
    shutil.copytree(out, os.path.join(pdir, "skills", a.name))
    manifest = {
        "name": plugin_name,
        "displayName": f"{pname}: {role['title']}",
        "version": "1.0.0",
        "description": (f"{pname}, the {role['title']}, as a skill: evaluates whether an MCU's SRAM/flash/latency/energy budget "
                        "fits a quantized 1D-CNN/ResNet arrhythmia or AF classifier with real-time signal-quality gating, designs "
                        "inference cascades and ranks the technical risks, grounded in curated knowledge files and research."),
        "author": {"name": "powermath801722", "url": "https://github.com/powermath801722/Experts21"},
        "license": "Proprietary",
    }
    open(os.path.join(pdir, ".claude-plugin", "plugin.json"), "w").write(json.dumps(manifest, indent=2) + "\n")
    open(os.path.join(pdir, "README.md"), "w").write(f"""# {manifest['displayName']}

This plugin contains one skill, `{a.name}`. It is {pname}, the {role['title']} from the Experts21 expert team
(agent `{a.agent}`). Ask for {pname} by name in any chat. For example: "Ask {pname} whether this quantized 1D-CNN model fits within
a 256 KB SRAM budget on a Cortex-M33 and what validation pitfalls I should check." {pname} reads the bundled knowledge files and
research first, answers in his own voice, and lists the exact files he consulted. The skill holds his persona, instructions, six
procedure skills, the curated knowledge folder and the research it relies on. It contains no patient data and no credentials.

Source: {manifest['author']['url']}
""")
    open(os.path.join(pdir, "LICENSE"), "w").write("Proprietary. Internal use only. Copyright powermath801722. All rights reserved.\n")
    pzip = os.path.join(ROOT, "exports", f"{a.name}-plugin.zip")
    if os.path.exists(pzip):
        os.remove(pzip)
    with zipfile.ZipFile(pzip, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(pdir):
            for f in sorted(fs):
                fp = os.path.join(d, f)
                z.write(fp, os.path.relpath(fp, os.path.join(ROOT, "exports")))
    print(f"plugin package → exports/{a.name}-plugin/ (plugin '{plugin_name}', skill '{a.name}') → exports/{a.name}-plugin.zip "
          f"({len(zipfile.ZipFile(pzip).namelist())} files)")
    print("sensitive-data scan: clean (no keys/tokens, emails, patient identifiers or raw waveform files)")
    print(f"exported {a.agent} → exports/{a.name}/ ({len(md.splitlines())}-line SKILL.md, "
          f"{len(skill_rows)} skills, {len(kfiles)} knowledge files, {len(rfiles)} research docs) → exports/{a.name}.zip ({n} files, "
          f"{os.path.getsize(zpath) // 1024} kB)")


if __name__ == "__main__":
    main()
