"""Live check that the orchestrator really delegates (runs a headless Claude Code session).

Usage (from the repo root):
    python3 scripts/team/check_delegation.py                 # claude --agent orchestrator (allowlist enforced)
    python3 scripts/team/check_delegation.py --mode main     # plain session: main must route to the orchestrator
    python3 scripts/team/check_delegation.py --query "..." --out reports/delegation.json

Read-only run: tools are limited to Read/Grep/Glob/Agent and --permission-mode dontAsk denies anything else,
so the check never edits the repo. It costs real tokens (one orchestrator + several specialists).
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import spec  # noqa: E402

DEFAULT_QUERY = (
    "We plan a 7-day single-lead ECG patch on an nRF52840 (Cortex-M4F, 256 kB RAM, 1 MB flash) that detects AF and VT on-device. "
    "The ML team proposes INT4 weights so a 400k-parameter CNN fits in flash; the firmware team wants to stream raw ECG over BLE "
    "continuously so the cloud can retrain the model. Recommend the on-device architecture and resolve the conflicts between "
    "accuracy, battery life, privacy and the regulatory update path. Keep each specialist brief focused; answers can be concise."
)
SPECIALISTS = {a["slug"] for a in spec.ROLES}
ALLOWED = SPECIALISTS | {spec.META["slug"]}
CHALLENGERS = {a["slug"] for a in spec.ROLES if a["domain"] == "RED"}


def run(mode, query, max_turns, timeout):
    cmd = ["claude", "-p", query, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "dontAsk", "--allowedTools", "Read,Grep,Glob,Agent",
           "--max-turns", str(max_turns)]
    if mode == "agent":
        cmd += ["--agent", spec.ORCHESTRATOR["slug"]]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    events = []
    for line in p.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return events, time.time() - t0, p.returncode, p.stderr[-2000:]


def analyse(events, mode):
    calls = []  # (tool_use_id, parent_tool_use_id, subagent_type, message_id)
    result = None
    for e in events:
        if e.get("type") == "assistant":
            msg = e.get("message", {})
            for c in msg.get("content", []):
                if c.get("type") == "tool_use" and c.get("name") in ("Agent", "Task"):
                    calls.append(dict(id=c["id"], parent=e.get("parent_tool_use_id"),
                                      type=c.get("input", {}).get("subagent_type"),
                                      msg=msg.get("id"), desc=c.get("input", {}).get("description"),
                                      prompt=c.get("input", {}).get("prompt", "")))
        if e.get("type") == "result":
            result = e
    path = "direct"
    tops = [c for c in calls if c["parent"] is None]
    orch_top = [c for c in tops if c["type"] == spec.ORCHESTRATOR["slug"]]
    if mode == "agent":
        orch_calls = tops
    else:
        orch_ids = {c["id"] for c in orch_top}
        orch_calls = [c for c in calls if c["parent"] in orch_ids]
        if orch_calls:
            path = "nested"
        else:
            # depth-limited fallback: orchestrator returned DISPATCH-REQUIRED briefs, main dispatched them,
            # then called the orchestrator again in SYNTHESIZE mode
            path = "dispatch-required round-trip"
            first, last = (orch_top[0], orch_top[-1]) if orch_top else (None, None)
            idx = {c["id"]: i for i, c in enumerate(tops)}
            orch_calls = [c for c in tops if c["type"] != spec.ORCHESTRATOR["slug"]
                          and first and idx[first["id"]] < idx[c["id"]] < idx[last["id"]]]
            prompts = {c["id"]: c.get("prompt", "") for c in calls}
            synth_ok = len(orch_top) >= 2 and prompts.get(last["id"], "").lstrip().startswith("SYNTHESIZE")
    if mode == "agent" or path == "nested":
        synth_ok = True
    types = [c["type"] for c in orch_calls]
    per_msg = {}
    for c in orch_calls:
        per_msg.setdefault(c["msg"], []).append(c["type"])
    text = (result or {}).get("result", "") or ""
    checks = {
        "delegated_to_>=2_distinct_specialists": len(set(types) & SPECIALISTS) >= 2,
        "all_spawned_types_in_allowlist": all(t in ALLOWED for t in types) and bool(types),
        "challenger_included": bool(set(types) & CHALLENGERS),
        "parallel_dispatch_(>=2_in_one_turn)": any(len(v) >= 2 for v in per_msg.values()),
        "unified_format_(Agents consulted)": "agents consulted" in text.lower(),
        "unified_format_(conflict/trade-off section)": "trade-off" in text.lower() or "conflict" in text.lower(),
        "run_succeeded": bool(result) and not result.get("is_error", False),
    }
    if mode == "main":
        checks["main_routed_to_orchestrator"] = bool(orch_top)
        if path != "nested":
            checks["synthesis_by_orchestrator_(SYNTHESIZE_call_last)"] = synth_ok
    return dict(checks=checks, delegation_path=path, orchestrator_delegations=orch_calls, waves=list(per_msg.values()),
                all_agent_calls=calls, cost_usd=(result or {}).get("total_cost_usd"),
                num_turns=(result or {}).get("num_turns"), final_answer=text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["agent", "main"], default="agent")
    ap.add_argument("--query", default=DEFAULT_QUERY)
    ap.add_argument("--max-turns", type=int, default=60)
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--out", help="write the full JSON report here")
    a = ap.parse_args()
    events, secs, rc, stderr = run(a.mode, a.query, a.max_turns, a.timeout)
    rep = analyse(events, a.mode)
    rep.update(mode=a.mode, seconds=round(secs), returncode=rc, query=a.query)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        json.dump(rep, open(a.out, "w"), indent=2)
    print(f"mode={a.mode}  path={rep['delegation_path']}  time={rep['seconds']}s  turns={rep['num_turns']}  cost=${rep['cost_usd']}")
    print("waves (orchestrator's Agent calls grouped by turn):")
    for i, w in enumerate(rep["waves"], 1):
        print(f"  wave {i}: {', '.join(w)}")
    for k, v in rep["checks"].items():
        print(f"  {'✓' if v else '✗'} {k}")
    if rc != 0 and stderr:
        print("stderr tail:", stderr)
    sys.exit(0 if all(rep["checks"].values()) else 1)


if __name__ == "__main__":
    main()
