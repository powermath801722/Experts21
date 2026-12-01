"""Test an exported skill zip by loading it from a clean directory.

Usage (from the repo root):
    python3 scripts/team/test_skill_export.py exports/rafael-tml-biosignal-ml-architect.zip [--live] [--out report.md]

1. Package check (no cost): unzip into an empty directory; verify one top-level folder named like the
   skill, SKILL.md frontmatter limited to the Agent Skills spec fields (claude.ai / Skills API upload),
   name rules, description length/characters, SKILL.md < 500 lines, every relative link resolves.
2. Discovery check (no model output needed): place it at <clean>/.claude/skills/<name>/ in a directory
   outside any repository and confirm Claude Code's init event lists the skill.
3. Use check (--live, one real call): run /<name> with an architecture question there and confirm from
   the tool calls that it reads its bundled references/knowledge files and lists them.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import yaml

ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
QUESTION = ("Does a quantized INT8 1D-CNN beat classifier with real-time signal-quality gating fit our target MCU's "
            "memory and latency budget? Give the verdict, the top three risks and the exact files you consulted.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--prompt", help="live prompt sent verbatim (no slash command), to test that the description triggers the skill")
    a = ap.parse_args()
    rows, ok = [], True

    def check(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        rows.append((name, bool(passed), detail))

    clean = tempfile.mkdtemp(prefix="skill-clean-")
    with zipfile.ZipFile(a.zip) as z:
        names = z.namelist()
        tops = {n.split("/")[0] for n in names}
        check("Zip has exactly one top-level folder", len(tops) == 1, ", ".join(sorted(tops)))
        skill = next(iter(tops))
        bad = [n for n in names if n.startswith("/") or ".." in n.split("/")]
        check("No absolute or parent-relative paths in zip", not bad, ", ".join(bad) or "none")
        z.extractall(os.path.join(clean, "unzipped"))
    root = os.path.join(clean, "unzipped", skill)
    text = open(os.path.join(root, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    check("SKILL.md starts with YAML frontmatter", bool(m))
    fm = yaml.safe_load(m.group(1)) if m else {}
    check("Frontmatter uses only Agent Skills spec fields", set(fm) <= ALLOWED, ", ".join(sorted(set(fm) - ALLOWED)) or ", ".join(sorted(fm)))
    nm = fm.get("name", "")
    check("name: lowercase-hyphenated, ≤64 chars, matches folder", bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nm)) and len(nm) <= 64 and nm == skill, nm)
    check("name avoids reserved words (anthropic, claude)", not re.search(r"anthropic|claude", nm), "")
    d = fm.get("description", "")
    check("description present, ≤1,024 chars, no angle brackets", 0 < len(d) <= 1024 and "<" not in d and ">" not in d, f"{len(d)} chars")
    if "compatibility" in fm:
        check("compatibility ≤500 chars", len(str(fm["compatibility"])) <= 500, f"{len(str(fm['compatibility']))} chars")
    check("SKILL.md under 500 lines", len(text.splitlines()) < 500, f"{len(text.splitlines())} lines")
    links = re.findall(r"\]\(((?!https?:)[^)#]+)\)", text)
    broken = [l for l in links if not os.path.exists(os.path.join(root, l))]
    check(f"All {len(links)} relative links in SKILL.md resolve", not broken, ", ".join(broken) or "all resolve")
    size_kb = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(root) for f in fs) // 1024
    check("Package size reasonable (<8 MB)", size_kb < 8192, f"{size_kb} kB unzipped, {os.path.getsize(a.zip) // 1024} kB zipped")

    # discovery in a clean directory (outside any repo)
    work = os.path.join(clean, "workspace")
    os.makedirs(os.path.join(work, ".claude", "skills"))
    shutil.copytree(root, os.path.join(work, ".claude", "skills", skill))
    p = subprocess.run(["claude", "-p", "Reply with exactly: ok", "--max-turns", "1", "--output-format", "stream-json", "--verbose"],
                       cwd=work, capture_output=True, text=True, timeout=300)
    init = next((json.loads(l) for l in p.stdout.splitlines() if '"subtype":"init"' in l.replace(" ", "")), {})
    listed = skill in (init.get("skills") or []) or skill in (init.get("slash_commands") or [])
    check("Claude Code discovers the skill in a clean directory", listed, f"cwd={work} (no repo, no CLAUDE.md)")
    in_repo = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=work, capture_output=True, text=True).returncode == 0
    check("Clean directory is outside any git repository", not in_repo, "")

    live = {}
    if a.live:
        live_prompt = a.prompt or f"/{skill} {QUESTION}"
        p = subprocess.run(["claude", "-p", live_prompt, "--output-format", "stream-json", "--verbose",
                            "--permission-mode", "dontAsk", "--allowedTools", "Read,Grep,Glob", "--max-turns", "40"],
                           cwd=work, capture_output=True, text=True, timeout=1500)
        reads, result, invoked = [], {}, False
        for line in p.stdout.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "assistant":
                for c in ev.get("message", {}).get("content", []):
                    if c.get("type") == "tool_use" and c["name"] == "Skill" and skill in json.dumps(c.get("input", {})):
                        invoked = True
                    if c.get("type") == "tool_use" and c["name"] in ("Read", "Glob", "Grep"):
                        reads.append(c["input"].get("file_path") or c["input"].get("pattern") or "")
            if ev.get("type") == "result":
                result = ev
        ans = result.get("result") or ""
        kreads = [r for r in reads if "references/knowledge/" in r]
        live = dict(answer=ans, reads=reads, cost=result.get("total_cost_usd"), models=list((result.get("modelUsage") or {}).keys()))
        check("Live: run succeeded", bool(result) and not result.get("is_error"), f"${result.get('total_cost_usd', 0):.2f}, models {', '.join(live['models'])}")
        if a.prompt:
            check("Live: plain-language prompt triggered the skill (Skill tool call)", invoked, "auto-invoked from its description")
        check("Live: read its bundled knowledge files", len(kreads) >= 3, f"{len(kreads)} reads under references/knowledge/")
        check("Live: answer lists files consulted", "references/knowledge/" in ans or "budget-nrf52840" in ans, "")
        persona = (fm.get("metadata") or {}).get("persona", "")
        check(f"Live: answers as the persona ({persona}) or in its voice", persona in ans or sum(w in ans.lower() for w in ("cascade", "budget", "baseline")) >= 2, "")

    md = [f"# Skill export test: `{os.path.basename(a.zip)}`", "",
          f"Unzipped into a fresh temporary directory, outside any repository: `{clean}`.", "",
          "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {n} | {'✅ pass' if p_ else '❌ fail'} | {d_} |" for n, p_, d_ in rows]
    md += ["", f"**Overall: {'PASS' if ok else 'FAIL'}**", ""]
    if live:
        md += ["## Live invocation", "", f"Prompt (sent verbatim): `{live_prompt}`", "", "Files it read:", ""]
        md += [f"- `{os.path.relpath(r, work) if os.path.isabs(r) else r}`" for r in dict.fromkeys(live["reads"])]
        md += ["", "### Answer", "", live["answer"], ""]
    out = "\n".join(md) + "\n"
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out)
    print(out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
