"""Prove an agent read its knowledge folder before answering (works for any agent).

Usage:
    python3 scripts/team/check_knowledge_use.py <stream.jsonl> <agent-slug> [--out report.md]

Input is the stream-json transcript of `claude -p --agent <slug> --output-format stream-json --verbose`.
Evidence comes from the agent's actual tool calls (Read/Glob/Grep), not from what it claims.
Checks: knowledge folder read before docs/ research (Step 0 order), every uploaded knowledge document
opened, the answer's "files consulted" list matches the files really opened, unindexed files flagged
as unreviewed, persona voice, and the model that served the run.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import spec  # noqa: E402


def rel(p):
    p = p or ""
    return os.path.relpath(p, ROOT) if os.path.isabs(p) else p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stream")
    ap.add_argument("agent")
    ap.add_argument("--out")
    a = ap.parse_args()
    kdir = f"knowledge/{a.agent}/"
    uploaded = sorted(os.path.relpath(os.path.join(d, f), ROOT)
                      for d, _, fs in os.walk(os.path.join(ROOT, kdir))
                      for f in fs if f != ".gitkeep" and "_archive" not in d)
    curated = [u for u in uploaded if not u.endswith(("/README.md", "/INDEX.md"))]
    index_txt = open(os.path.join(ROOT, kdir, "INDEX.md"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, kdir, "INDEX.md")) else ""
    # a .meta.yaml sidecar is indexed through its main file's row
    unindexed = [u for u in curated if (u[len(kdir):-len(".meta.yaml")] if u.endswith(".meta.yaml") else u[len(kdir):]) not in index_txt]

    calls, result, model_usage = [], {}, {}
    for line in open(a.stream, encoding="utf-8"):
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    inp = c.get("input", {})
                    calls.append((c["name"], rel(inp.get("file_path") or inp.get("path") or ""), inp.get("pattern", "")))
        if ev.get("type") == "result":
            result = ev
            model_usage = ev.get("modelUsage") or {}
    answer = result.get("result") or ""

    reads = [p for n, p, _ in calls if n == "Read"]
    first_k = next((i for i, (n, p, pat) in enumerate(calls) if kdir in p or kdir in pat), None)
    first_docs = next((i for i, (n, p, pat) in enumerate(calls) if p.startswith("docs/") or "docs/" in pat), None)
    read_set = set(reads)
    opened_curated = [u for u in curated if u in read_set]
    cited = [u for u in uploaded if u in answer or u[len(kdir):] in answer or os.path.basename(u) in answer]
    claimed_not_opened = [u for u in cited if u not in read_set and u.endswith(tuple(".md .csv .yaml".split()))]
    pname, pvoice, pstyle = spec.PERSONAS.get(a.agent, ("", "", "")) if hasattr(spec, "PERSONAS") else ("", "", "")
    stop = {"and", "the", "with", "then", "every", "first", "into", "over", "before", "after", "that", "this", "each", "from", "than", "what", "would"}
    markers = sorted({w for w in re.findall(r"[a-z]{5,}", (pvoice + " " + pstyle).lower()) if w not in stop})
    stems = {m: m[:6] for m in markers}
    hits = sorted(m for m, s in stems.items() if s in answer.lower())
    persona_ok = (bool(pname) and pname in answer) or len(hits) >= 3
    want_model = spec.BRAINS.get(a.agent, ("",))[0] if hasattr(spec, "BRAINS") else ""

    checks = [
        ("Ran on the assigned model brain", any(want_model in m for m in model_usage), f"{', '.join(model_usage) or '?'} (assigned `{want_model}`)"),
        ("Globbed/read its knowledge folder", first_k is not None, f"first knowledge call at tool call #{(first_k or 0) + 1}"),
        ("Step 0 order: knowledge before docs/ research", first_k is not None and (first_docs is None or first_k < first_docs),
         f"knowledge #{(first_k or 0) + 1} vs first docs/ #{(first_docs + 1) if first_docs is not None else '—'}"),
        ("Opened README.md and INDEX.md", f"{kdir}README.md" in read_set and f"{kdir}INDEX.md" in read_set, ""),
        (f"Opened every uploaded document ({len(opened_curated)}/{len(curated)})", len(opened_curated) == len(curated),
         ", ".join(u[len(kdir):] for u in curated if u not in read_set) or "all opened"),
        ("Answer names the knowledge files it consulted", len([c for c in cited if c in curated]) >= len(curated), f"{len([c for c in cited if c in curated])}/{len(curated)} uploaded docs named"),
        ("No file claimed as consulted without being opened", not claimed_not_opened, ", ".join(claimed_not_opened) or "none"),
        (f"Flags unindexed uploads as unreviewed ({len(unindexed)} unindexed)", (not unindexed) or bool(re.search(r"unindexed|unreviewed|status\s*\*?\*?V", answer, re.I)), ""),
        (f"Answers in persona ({pname}: name or voice markers)", persona_ok,
         f"name {'present' if pname and pname in answer else 'absent'}; voice markers found: {', '.join(hits) or 'none'}"),
    ]
    ok = all(c[1] for c in checks)
    md = [f"# Knowledge-folder check: `{a.agent}`", "",
          f"Evidence comes from the agent's own tool calls in `{rel(a.stream)}`. Cost ${result.get('total_cost_usd', 0):.2f}, "
          f"{round((result.get('duration_ms') or 0) / 1000)} s, {len(calls)} tool calls.", "",
          "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {n} | {'✅ pass' if p else '❌ fail'} | {d} |" for n, p, d in checks]
    md += ["", f"**Overall: {'PASS' if ok else 'FAIL'}**", "", "## Files the agent actually opened (in order)", ""]
    seen = []
    for n, p, pat in calls:
        item = f"{n}: `{p or pat}`"
        if item not in seen:
            seen.append(item)
    md += [f"{i}. {s}" for i, s in enumerate(seen, 1)]
    text = "\n".join(md) + "\n"
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
    print(text)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
