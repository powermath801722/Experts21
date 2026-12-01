import { useMemo, useRef, useState, useEffect } from "react";
import team from "./generated/team.json";
import Markdown from "./Markdown.jsx";
import { ask, getAccessCode, setAccessCode } from "./api.js";

const AGENTS = team.agents;
const BY_SLUG = Object.fromEntries(AGENTS.map((a) => [a.slug, a]));
const CONSULTABLE = AGENTS.filter((a) => a.slug !== "meta-agent");

const EXAMPLES = [
  { label: "INT4/INT8 vs SRAM vs false alarms", q: "Single-lead ECG patch on nRF52832 (Cortex-M4F 64 MHz, 64 kB SRAM, 512 kB flash) with Zephyr + BLE. Beat classification (AAMI N/S/V/F) plus 30-s AF/VT detection. TFLM arena ≤ 20 kB; AF episode Se ≥ 95%; VT Se ≥ 98%; ≤ 1 false VT alarm per patient-day. Compare INT8 PTQ vs QAT vs 16x8 vs mixed INT4 vs pruning + INT8 on SRAM, flash, latency, per-class sensitivity and false alarms/day. Pick one and resolve the conflicts." },
  { label: "Validation vs latency & battery", q: "Design an inter-patient validation protocol for a 14-day 2-lead ECG patch that must alarm on VT/VF within 10 s and notify AF ≥ 30 s, with ≥ 14 days battery on 220 mAh, INT8 on-target. Quantify how latency and battery targets constrain what we can claim." },
  { label: "HIPAA / FDA SaMD exposure audit", q: "Audit HIPAA/FTC/FDA SaMD exposure across our wrist device firmware (Cortex-M33), BLE pairing, phone→cloud sync of strips, and monthly model retraining with OTA updates. Produce an exposure register with owners and say what a PCCP must contain." },
  { label: "PPG AF fairness vs coverage vs battery", q: "Wrist PPG AF screening, OTC, adults 50+: ≥ 7 days battery, notification PPV ≥ 0.80, no disparate performance across objectively measured skin pigmentation. Choose sampling, LED duty, motion gating and model, and state the claims the evidence would support." },
  { label: "Deterioration: patch vs hub vs cloud", q: "72-h post-surgical ward ECG+PPG patch to warn of deterioration 15–60 min early with ≤ 2 actionable alarms per patient-day. Compare computing on the patch, on a bedside hub, or in the cloud, and pick one as an ADR." },
];

const tierClass = (m) => `tier tier-${m}`;

export default function App() {
  const [mode, setMode] = useState("team"); // "team" | "agent"
  const [selected, setSelected] = useState("tml-biosignal-ml-architect");
  const [filter, setFilter] = useState("");
  const [navOpen, setNavOpen] = useState(false);

  const groups = useMemo(() => {
    const f = filter.trim().toLowerCase();
    const list = CONSULTABLE.filter((a) => !f || [a.title, a.slug, a.persona.name, a.domain, a.mission].join(" ").toLowerCase().includes(f));
    const g = {};
    for (const a of list) (g[a.domain] ||= []).push(a);
    return Object.entries(g);
  }, [filter]);

  // Ada (orchestrator) coordinates rather than answering alone, so her entry opens team mode.
  const pick = (slug) => {
    if (slug === "orchestrator") setMode("team");
    else { setSelected(slug); setMode("agent"); }
    setNavOpen(false);
  };

  return (
    <div className="app">
      <header className="topbar">
        <button className="nav-toggle" onClick={() => setNavOpen((v) => !v)} aria-label="Toggle agent list">☰</button>
        <div className="brand">
          <span className="logo" aria-hidden>∿</span>
          <div>
            <h1>Experts21</h1>
            <p>TinyML clinical-biosignal expert team</p>
          </div>
        </div>
        <div className="mode-switch" role="tablist">
          <button role="tab" aria-selected={mode === "agent"} className={mode === "agent" ? "on" : ""} onClick={() => setMode("agent")}>One specialist</button>
          <button role="tab" aria-selected={mode === "team"} className={mode === "team" ? "on" : ""} onClick={() => setMode("team")}>Ask the whole team</button>
        </div>
        <AccessCode />
      </header>

      <aside className={`sidebar ${navOpen ? "open" : ""}`}>
        <input className="search" placeholder={`Search ${CONSULTABLE.length} agents…`} value={filter} onChange={(e) => setFilter(e.target.value)} />
        <div className="legend">
          <span className="tier tier-opus">opus</span> deep judgment
          <span className="tier tier-sonnet">sonnet</span> engineering
          <span className="tier tier-haiku">haiku</span> lookups
        </div>
        <nav>
          {groups.map(([domain, list]) => (
            <section key={domain}>
              <h2>{domain}</h2>
              {list.map((a) => (
                <button key={a.slug} className={`agent-item ${(mode === "agent" && selected === a.slug) || (mode === "team" && a.slug === "orchestrator") ? "active" : ""}`} onClick={() => pick(a.slug)} title={a.mission}>
                  <span className="avatar" aria-hidden>{a.persona.name?.[0] || "?"}</span>
                  <span className="agent-meta">
                    <span className="agent-name">{a.persona.name} <span className="code">{a.code}</span></span>
                    <span className="agent-role">{a.title}</span>
                    <span className="agent-voice">{a.persona.voice}</span>
                  </span>
                  <span className={tierClass(a.model)}>{a.model}</span>
                </button>
              ))}
            </section>
          ))}
        </nav>
      </aside>

      <main className="main">
        {mode === "agent" ? <AgentChat key={selected} agent={BY_SLUG[selected]} /> : <TeamConsole onOpenAgent={pick} />}
      </main>
    </div>
  );
}

function AccessCode() {
  const [open, setOpen] = useState(false);
  const [val, setVal] = useState(getAccessCode());
  return (
    <div className="access">
      <button className="ghost" onClick={() => setOpen((v) => !v)}>{getAccessCode() ? "Access code ✓" : "Access code"}</button>
      {open && (
        <form className="access-pop" onSubmit={(e) => { e.preventDefault(); setAccessCode(val.trim()); setOpen(false); }}>
          <label>If the site owner set ACCESS_CODE, enter it here. It's stored only in this browser.
            <input type="password" value={val} onChange={(e) => setVal(e.target.value)} autoFocus />
          </label>
          <button className="primary" type="submit">Save</button>
        </form>
      )}
    </div>
  );
}

function AgentHeader({ agent }) {
  const [showK, setShowK] = useState(false);
  const k = agent.knowledge;
  return (
    <div className="agent-header">
      <div className="agent-title">
        <span className="avatar lg" aria-hidden>{agent.persona.name?.[0]}</span>
        <div>
          <h2>{agent.persona.name} · {agent.title}</h2>
          <p className="sub"><span className="code">{agent.code}</span> · {agent.domain} · <span className={tierClass(agent.model)}>{agent.model}</span></p>
        </div>
      </div>
      <p className="mission">{agent.mission}</p>
      <dl className="persona">
        <dt>Voice</dt><dd>{agent.persona.voice}</dd>
        <dt>Working style</dt><dd>{agent.persona.style}</dd>
      </dl>
      <div className="chips">{agent.skills.map((s) => <span className="chip" key={s}>{s}</span>)}</div>
      <button className="link" onClick={() => setShowK((v) => !v)}>
        Knowledge folder: {k.curated} curated document{k.curated === 1 ? "" : "s"}, {k.files.length} file{k.files.length === 1 ? "" : "s"} {showK ? "▴" : "▾"}
      </button>
      {showK && (
        <ul className="kfiles">
          {k.files.map((f) => {
            const idx = k.index.find((r) => f.file.endsWith(r.file));
            return <li key={f.file}><code>{f.file}</code> <span className="muted">{(f.bytes / 1024).toFixed(1)} kB{idx ? ` · ${idx.doc_type} · ${idx.status}` : ""}</span></li>;
          })}
        </ul>
      )}
    </div>
  );
}

function AgentChat({ agent }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const endRef = useRef(null);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, busy]);

  async function send(e) {
    e?.preventDefault();
    const q = input.trim();
    if (!q || busy) return;
    const next = [...messages, { role: "user", content: q }];
    setMessages(next); setInput(""); setBusy(true); setError("");
    try {
      const r = await ask({ action: "consult", agent: agent.slug, messages: next });
      setMessages([...next, { role: "assistant", content: r.text, meta: `${r.model} · ${r.usage?.output_tokens ?? "?"} tokens${r.stop_reason === "max_tokens" ? " · truncated" : ""}` }]);
    } catch (err) {
      setError(err.message);
      setMessages(messages);
      setInput(q);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="chat">
      <AgentHeader agent={agent} />
      <div className="messages" aria-live="polite">
        {!messages.length && <p className="empty">Ask {agent.persona.name} a question in their remit. Their answer uses their preloaded skills and knowledge folder.</p>}
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="who">{m.role === "user" ? "You" : `${agent.persona.name} (${agent.code})`}</div>
            {m.role === "user" ? <p>{m.content}</p> : <Markdown text={m.content} />}
            {m.meta && <div className="meta">{m.meta}</div>}
          </div>
        ))}
        {busy && <div className="msg assistant thinking"><div className="who">{agent.persona.name}</div><span className="dots">Thinking</span></div>}
        <div ref={endRef} />
      </div>
      {error && <div className="error">{error}</div>}
      <form className="composer" onSubmit={send}>
        <textarea value={input} onChange={(e) => setInput(e.target.value)} placeholder={`Message ${agent.persona.name}…`} rows={3}
          onKeyDown={(e) => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) send(e); }} />
        <button className="primary" disabled={busy || !input.trim()}>{busy ? "Waiting…" : "Send"}</button>
      </form>
    </div>
  );
}

const STEP_LABEL = { idle: "", routing: "Routing", wave1: "Wave 1: specialists", wave2: "Wave 2: challenger review", synth: "Synthesizing", done: "Done", error: "Stopped" };

function TeamConsole({ onOpenAgent }) {
  const [question, setQuestion] = useState("");
  const [step, setStep] = useState("idle");
  const [plan, setPlan] = useState(null);
  const [runs, setRuns] = useState({}); // slug -> {status, text, error, model}
  const [findings, setFindings] = useState(null);
  const [error, setError] = useState("");
  const busy = !["idle", "done", "error"].includes(step);

  const patch = (slug, v) => setRuns((r) => ({ ...r, [slug]: { ...r[slug], ...v } }));

  async function consult(item, extra = "") {
    patch(item.slug, { status: "running" });
    try {
      const r = await ask({ action: "consult", agent: item.slug, messages: [{ role: "user", content: item.brief + extra }] });
      patch(item.slug, { status: "done", text: r.text, model: r.model });
      return { slug: item.slug, text: r.text };
    } catch (e) {
      patch(item.slug, { status: "error", error: e.message });
      return null;
    }
  }

  async function run(e) {
    e?.preventDefault();
    const q = question.trim();
    if (!q || busy) return;
    setPlan(null); setRuns({}); setFindings(null); setError("");
    try {
      setStep("routing");
      const { plan: p } = await ask({ action: "route", question: q });
      setPlan(p);
      setRuns(Object.fromEntries(p.agents.map((a) => [a.slug, { status: "queued" }])));
      setStep("wave1");
      const w1 = (await Promise.all(p.agents.filter((a) => a.wave !== 2).map((a) => consult(a)))).filter(Boolean);
      const w2items = p.agents.filter((a) => a.wave === 2);
      let w2 = [];
      if (w2items.length) {
        setStep("wave2");
        const ctx = "\n\nWAVE-1 REPORTS TO REVIEW:\n\n" + w1.map((r) => `### ${r.slug}\n${r.text}`).join("\n\n");
        w2 = (await Promise.all(w2items.map((a) => consult(a, ctx)))).filter(Boolean);
      }
      const reports = [...w1, ...w2];
      if (!reports.length) throw new Error("No specialist returned a report.");
      setStep("synth");
      const { findings: f } = await ask({ action: "synthesize", question: q, reports });
      setFindings(f);
      setStep("done");
    } catch (err) {
      setError(err.message);
      setStep("error");
    }
  }

  return (
    <div className="team">
      <section className="team-intro">
        <h2>Ask the whole team</h2>
        <p>Ada, the orchestrator, routes your question to the minimal set of specialists, adds a red-team challenger for claim-bearing questions, then resolves the conflicts by precedence: safety, then regulatory, clinical validity, security/privacy, feasibility, product.</p>
      </section>
      <form className="team-form" onSubmit={run}>
        <textarea rows={4} value={question} onChange={(e) => setQuestion(e.target.value)}
          placeholder="Describe the system and the constraints that pull against each other (device, signals, population, budgets, targets)…" />
        <div className="examples">
          {EXAMPLES.map((x) => <button type="button" key={x.label} className="chip button" onClick={() => setQuestion(x.q)} disabled={busy}>{x.label}</button>)}
        </div>
        <button className="primary" disabled={busy || !question.trim()}>{busy ? STEP_LABEL[step] + "…" : "Consult the team"}</button>
      </form>

      {step !== "idle" && <Pipeline step={step} />}
      {error && <div className="error">{error}</div>}

      {plan && (
        <section className="plan">
          <h3>Coordination</h3>
          <p className="muted">{plan.summary}</p>
          <div className="plan-grid">
            {plan.agents.map((a) => {
              const ag = BY_SLUG[a.slug];
              const r = runs[a.slug] || {};
              return (
                <details key={a.slug} className={`plan-card ${r.status}`}>
                  <summary>
                    <span className="avatar" aria-hidden>{ag?.persona.name?.[0]}</span>
                    <span className="agent-meta">
                      <span className="agent-name">{ag?.persona.name} <span className="code">{ag?.code}</span> <span className="wave">wave {a.wave}</span></span>
                      <span className="agent-role">{ag?.title}</span>
                    </span>
                    <span className={`status ${r.status}`}>{r.status}</span>
                  </summary>
                  <div className="brief"><strong>Brief</strong><p>{a.brief}</p></div>
                  {r.text && <div className="report"><Markdown text={r.text} /></div>}
                  {r.error && <div className="error">{r.error}</div>}
                  <button className="link" type="button" onClick={() => onOpenAgent(a.slug)}>Chat with {ag?.persona.name} →</button>
                </details>
              );
            })}
          </div>
        </section>
      )}

      {findings && <Findings f={findings} />}
    </div>
  );
}

function Pipeline({ step }) {
  const order = ["routing", "wave1", "wave2", "synth", "done"];
  const cur = order.indexOf(step);
  return (
    <ol className="pipeline">
      {order.map((s, i) => (
        <li key={s} className={i < cur || step === "done" ? "done" : i === cur ? "active" : ""}>{STEP_LABEL[s]}</li>
      ))}
    </ol>
  );
}

function Findings({ f }) {
  const name = (slug) => (BY_SLUG[slug] ? `${BY_SLUG[slug].persona.name} (${BY_SLUG[slug].code})` : slug);
  return (
    <section className="findings">
      <h3>Unified answer</h3>
      <p className="bottom-line">{f.bottom_line}</p>

      {!!f.recommendations?.length && (<>
        <h4>Recommendations</h4>
        <ol>{f.recommendations.map((r, i) => <li key={i}>{r.text}{r.agents?.length ? <span className="muted">: {r.agents.map(name).join(", ")}</span> : null}</li>)}</ol>
      </>)}

      {!!f.tradeoffs?.length && (<>
        <h4>Trade-offs & conflict resolutions</h4>
        <div className="table-wrap"><table>
          <thead><tr><th>Conflict</th><th>Positions</th><th>Resolution</th><th>Precedence</th><th>Residual risk</th></tr></thead>
          <tbody>{f.tradeoffs.map((t, i) => <tr key={i}><td>{t.conflict}</td><td>{t.positions}</td><td>{t.resolution}</td><td>{t.precedence}</td><td>{t.residual_risk}</td></tr>)}</tbody>
        </table></div>
      </>)}

      <div className="two-col">
        {!!f.risks?.length && (<div>
          <h4>Risks</h4>
          <ul className="risks">{f.risks.map((r, i) => <li key={i}><span className={`sev ${r.severity || "medium"}`}>{r.severity || "?"}</span> {r.risk}{r.owner ? <span className="muted">: {name(r.owner)}</span> : null}</li>)}</ul>
        </div>)}
        {!!f.open_questions?.length && (<div>
          <h4>Open questions</h4>
          <ul>{f.open_questions.map((q, i) => <li key={i}>{q}</li>)}</ul>
        </div>)}
      </div>

      {!!f.next_steps?.length && (<>
        <h4>Next steps</h4>
        <div className="table-wrap"><table>
          <thead><tr><th>Action</th><th>Owner</th><th>Depends on</th></tr></thead>
          <tbody>{f.next_steps.map((s, i) => <tr key={i}><td>{s.action}</td><td>{s.owner ? name(s.owner) : ""}</td><td>{s.depends_on}</td></tr>)}</tbody>
        </table></div>
      </>)}

      {!!f.quantities?.length && (<>
        <h4>Quantities & budgets</h4>
        <ul className="quantities">{f.quantities.map((q, i) => <li key={i}><strong>{q.name}:</strong> {q.value}{q.source_agent ? <span className="muted">: {name(q.source_agent)}</span> : null}</li>)}</ul>
      </>)}

      {!!f.agents_consulted?.length && (<>
        <h4>Agents consulted</h4>
        <ul>{f.agents_consulted.map((a, i) => <li key={i}><strong>{name(a.slug)}</strong>{a.contribution ? `: ${a.contribution}` : ""}</li>)}</ul>
      </>)}
    </section>
  );
}
