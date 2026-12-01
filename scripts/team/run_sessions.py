"""Run automated headless sessions against the expert team and save every answer.

Usage (from the repo root):
    python3 scripts/team/run_sessions.py                    # all single + team questions
    python3 scripts/team/run_sessions.py --only s03 t01     # subset by id prefix
    python3 scripts/team/run_sessions.py --parallel 4 --out reports/sessions/2026-11-30

Single questions run as `claude -p --agent <specialist>`; team questions run as
`claude -p --agent orchestrator` (the orchestrator is the main thread, so it dispatches
directly even where nested subagents are disabled). Read-only: Read/Grep/Glob/Agent/WebSearch/
WebFetch are allowed and --permission-mode dontAsk denies everything else.
"""
import argparse
import concurrent.futures as cf
import datetime
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import questions  # noqa: E402
import spec  # noqa: E402

TITLES = {a["slug"]: f'{a["code"]} {a["title"]}' for a in spec.ALL_AGENTS}


def run_one(qid, agent, prompt, outdir, max_turns, timeout):
    cmd = ["claude", "-p", prompt, "--agent", agent, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "dontAsk", "--allowedTools", "Read,Grep,Glob,Agent,WebSearch,WebFetch",
           "--max-turns", str(max_turns)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        out = p.stdout
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    consulted, result = [], {}
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant" and ev.get("parent_tool_use_id") is None:
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use" and c.get("name") in ("Agent", "Task"):
                    consulted.append(c.get("input", {}).get("subagent_type"))
        if ev.get("type") == "result":
            result = ev
    secs = round(time.time() - t0)
    answer = result.get("result") or "_No final answer (timed out or failed)._"
    ok = bool(result) and not result.get("is_error", False)
    kind = "team" if agent == spec.ORCHESTRATOR["slug"] else "single"
    md = [f"# {qid}", "",
          f"- **Asked:** `{agent}` ({TITLES.get(agent, agent)})",
          f"- **Mode:** {kind} · `claude -p --agent {agent}`",
          f"- **Status:** {'ok' if ok else 'FAILED'} · {secs}s · turns {result.get('num_turns')} · cost ${result.get('total_cost_usd')}",
          f"- **Specialists consulted:** {', '.join(f'`{c}`' for c in consulted) if consulted else '—'}",
          "", "## Prompt", "", "> " + prompt.replace("\n", "\n> "), "", "## Answer", "", answer, ""]
    path = os.path.join(outdir, kind, f"{qid}.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("\n".join(md))
    return dict(id=qid, agent=agent, kind=kind, ok=ok, seconds=secs, cost=result.get("total_cost_usd"),
                consulted=consulted, path=os.path.relpath(path, ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="id prefixes to run")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--out", default=os.path.join("reports", "sessions", datetime.date.today().isoformat()))
    ap.add_argument("--max-turns", type=int, default=80)
    ap.add_argument("--timeout", type=int, default=2400)
    a = ap.parse_args()
    jobs = [(q, ag, p) for q, ag, p in questions.SINGLE] + [(q, spec.ORCHESTRATOR["slug"], p) for q, p in questions.TEAM]
    if a.only:
        jobs = [j for j in jobs if any(j[0].startswith(o) for o in a.only)]
    outdir = os.path.join(ROOT, a.out)
    rows = []
    with cf.ThreadPoolExecutor(max_workers=a.parallel) as ex:
        futs = {ex.submit(run_one, q, ag, p, outdir, a.max_turns, a.timeout): q for q, ag, p in jobs}
        for f in cf.as_completed(futs):
            r = f.result()
            rows.append(r)
            print(f"{'✓' if r['ok'] else '✗'} {r['id']:<32} {r['seconds']:>5}s  ${r['cost']}  consulted={len(r['consulted'])}", flush=True)
    # merge with an earlier run in the same folder (reruns replace rows by id)
    prev_path = os.path.join(outdir, "summary.json")
    if os.path.exists(prev_path):
        new_ids = {r["id"] for r in rows}
        rows += [r for r in json.load(open(prev_path)) if r["id"] not in new_ids]
    rows.sort(key=lambda r: r["id"])
    total = sum(r["cost"] or 0 for r in rows)
    idx = ["# Automated expert sessions", "",
           f"Run {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} with `scripts/team/run_sessions.py`. Each file holds the prompt and the full answer.",
           "These are **unreviewed agent outputs**: they are not knowledge until a human curates them into `knowledge/<agent>/` per its README.", "",
           f"**Total:** {len(rows)} sessions · {sum(r['ok'] for r in rows)} ok · ${total:.2f}", "",
           "| ID | Asked | Status | Time | Cost | Specialists consulted |", "|---|---|---|---|---|---|"]
    for r in rows:
        rel = os.path.relpath(os.path.join(ROOT, r["path"]), outdir)
        idx.append(f"| [{r['id']}]({rel}) | `{r['agent']}` | {'ok' if r['ok'] else 'FAILED'} | {r['seconds']}s | ${r['cost']} | "
                   f"{', '.join(r['consulted']) if r['consulted'] else '—'} |")
    open(os.path.join(outdir, "README.md"), "w").write("\n".join(idx) + "\n")
    json.dump(rows, open(os.path.join(outdir, "summary.json"), "w"), indent=2)
    print(f"\n{len(rows)} sessions, ${total:.2f} → {os.path.relpath(outdir, ROOT)}/README.md")
    sys.exit(0 if all(r["ok"] for r in rows) else 1)


if __name__ == "__main__":
    main()
