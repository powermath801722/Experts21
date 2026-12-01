"""Insert the live team sessions (t01–t07) into docs/how-to-talk-to-your-experts.md.

Writes everything between the markers <!-- LIVE-SESSIONS:START --> and <!-- LIVE-SESSIONS:END -->
(appending them on first run), so re-running replaces the section instead of duplicating it.
For each team session: the exact prompt, how to run it, the agents the orchestrator consulted
(code, persona, role), run statistics, and the full unified answer, verbatim.
Usage: python3 scripts/team/publish_examples.py reports/sessions/2026-11-30
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import spec  # noqa: E402

DOC = os.path.join(ROOT, "docs", "how-to-talk-to-your-experts.md")
START, END = "<!-- LIVE-SESSIONS:START -->", "<!-- LIVE-SESSIONS:END -->"
INFO = {a["slug"]: a for a in spec.ALL_AGENTS}
TITLES = {
    "t01": "Quantization accuracy vs SRAM vs false alarms",
    "t02": "Inter-patient validation protocol under latency and battery targets",
    "t03": "HIPAA / FDA SaMD exposure audit across firmware, BLE/cloud sync and model updates",
    "t04": "Wrist-PPG AF screening, with fairness vs coverage vs battery vs claims",
    "t05": "Hemodynamic-deterioration early warning, and where to compute",
    "t06": "12-lead teacher → single-lead student, and CPU vs NPU",
    "t07": "Post-market drift investigation",
}


def gh_slug(heading):
    """GitHub heading anchor: lowercase, drop punctuation (keep letters, digits, spaces, hyphens), spaces → hyphens."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def demote(md, by=2):
    """Push answer headings down so they nest under the session heading."""
    return re.sub(r"^(#{1,4}) ", lambda m: "#" * min(len(m.group(1)) + by, 6) + " ", md, flags=re.M)


def main(run_dir):
    rows = {r["id"]: r for r in json.load(open(os.path.join(run_dir, "summary.json")))}
    rel_run = os.path.relpath(run_dir, os.path.join(ROOT, "docs"))
    files = sorted(f for f in os.listdir(os.path.join(run_dir, "team")) if f.endswith(".md") and "partial" not in f)
    total = sum((rows.get(f[:-3], {}).get("cost") or 0) for f in files)
    out = [START, "", "## 3. Live team sessions (Step 6 results, t01–t07)", "",
           "These are the **actual unified answers** the team produced for seven cross-disciplinary prompts. Each was run headless as",
           "`claude -p --agent orchestrator \"<prompt>\"` by `scripts/team/run_sessions.py` (read-only tools, so nothing in the repo was edited).",
           "Each prompt pulls on conflicting constraints, so the orchestrator had to dispatch specialists in parallel, add a red-team challenger,",
           "resolve conflicts by precedence and return one answer.",
           "",
           f"- **Totals:** {len(files)} team sessions · ${total:.2f} for the successful runs (re-runs after usage-limit failures are not included).",
           f"- **Raw files:** full transcripts in [`{rel_run}/team/`]({rel_run}/team/), with a run index and the 12 single-specialist sessions in [`{rel_run}/README.md`]({rel_run}/README.md).",
           "- **Caveat:** these are **unreviewed agent outputs**. Every number is a pre-measurement estimate unless the answer says otherwise, and the challengers' caveats inside each answer apply. Treat them as worked examples of how the team reasons, not as validated engineering results.",
           "",
           "| # | Prompt | Specialists consulted | Time | Cost |", "|---|---|---|---|---|"]
    for f in files:
        sid = f[:-3]
        r = rows.get(sid, {})
        n = len(dict.fromkeys(r.get("consulted", [])))
        out.append(f"| [{sid[:3]}](#{gh_slug(sid[:3] + ': ' + TITLES.get(sid[:3], ''))}) | {TITLES.get(sid[:3], sid)} | {n} | {r.get('seconds')} s | ${(r.get('cost') or 0):.2f} |")
    out.append("")
    for f in files:
        sid = f[:-3]
        r = rows.get(sid, {})
        raw = open(os.path.join(run_dir, "team", f), encoding="utf-8").read()
        prompt = raw.split("## Prompt", 1)[1].split("## Answer", 1)[0].strip()
        prompt_text = re.sub(r"^> ?", "", prompt, flags=re.M)
        answer = raw.split("## Answer", 1)[1].strip()
        consulted = list(dict.fromkeys(r.get("consulted", [])))
        out += [f"### {sid[:3]}: {TITLES.get(sid[:3], sid)}", "",
                "**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):", "",
                "```text", prompt_text, "```", "",
                f"**Run:** {r.get('seconds')} s · ${(r.get('cost') or 0):.2f} · full transcript: [`{sid}.md`]({rel_run}/team/{f})", "",
                "**Specialists the orchestrator consulted:**", "",
                "| Code | Agent | Persona | Role |", "|---|---|---|---|"]
        for s in consulted:
            a = INFO.get(s, {})
            persona = spec.PERSONAS.get(s, ("",))[0]
            out.append(f"| {a.get('code', '')} | `{s}` | {persona} | {a.get('title', '')} |")
        out += ["", f"<details><summary><strong>Full unified answer for {sid[:3]}</strong> (click to expand)</summary>", "",
                demote(answer), "", "</details>", ""]
    out.append(END)
    block = "\n".join(out)
    doc = open(DOC, encoding="utf-8").read()
    if START in doc:
        doc = doc[:doc.index(START)] + block + doc[doc.index(END) + len(END):]
    else:
        anchor = "## 3. Writing your own cross-disciplinary prompt"
        doc = doc.replace(anchor, block + "\n\n" + anchor.replace("## 3.", "## 4."), 1) if anchor in doc else doc.rstrip() + "\n\n" + block + "\n"
    open(DOC, "w", encoding="utf-8").write(doc)
    print(f"published {len(files)} team sessions into {os.path.relpath(DOC, ROOT)} ({len(block.split())} words)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "reports", "sessions", "2026-11-30"))
