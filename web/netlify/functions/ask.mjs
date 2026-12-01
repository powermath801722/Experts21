/**
 * Netlify Function: the ONLY place the Anthropic API key is used.
 * POST /api/ask  { action: "route" | "consult" | "synthesize", ... }
 *
 *   route      { question }                              → { plan: { summary, agents:[{slug, wave, brief}] } }
 *   consult    { agent, messages:[{role,content}] }      → { text, model, usage }
 *   synthesize { question, reports:[{slug, text}] }      → { findings: {...structured...} }
 *
 * Each step finishes well inside Netlify's 60 s synchronous limit; the browser drives the
 * multi-agent pipeline (route → parallel consults → challenger → synthesize).
 * Env: ANTHROPIC_API_KEY (required), ACCESS_CODE (optional gate),
 *      MODEL_OPUS / MODEL_SONNET / MODEL_HAIKU (optional model-ID overrides).
 */
import agents from "../../server-data/agents.json" with { type: "json" };

const API = "https://api.anthropic.com/v1/messages";
const MODELS = {
  opus: process.env.MODEL_OPUS || "claude-opus-5-5",
  sonnet: process.env.MODEL_SONNET || "claude-sonnet-5-5",
  haiku: process.env.MODEL_HAIKU || "claude-haiku-5-5",
};
const MAX_TOKENS = { opus: 1500, sonnet: 1800, haiku: 1200 };
const TIMEOUT_MS = 55_000;
const SPECIALISTS = Object.keys(agents).filter((k) => !k.startsWith("__") && !["orchestrator", "meta-agent"].includes(k));
const ORCH = agents.__orchestration;

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
const clip = (s, n) => (typeof s === "string" ? s.slice(0, n) : "");

async function callClaude({ tier, system, messages, maxTokens, tools, toolChoice, fetchImpl = fetch }) {
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) throw Object.assign(new Error("Server is missing ANTHROPIC_API_KEY"), { status: 500 });
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), TIMEOUT_MS);
  try {
    const res = await fetchImpl(API, {
      method: "POST",
      signal: ctrl.signal,
      headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({
        model: MODELS[tier] || MODELS.sonnet,
        max_tokens: maxTokens ?? MAX_TOKENS[tier] ?? 1500,
        system,
        messages,
        ...(tools ? { tools, tool_choice: toolChoice } : {}),
      }),
    });
    const data = await res.json();
    if (!res.ok) throw Object.assign(new Error(data?.error?.message || `Anthropic API error ${res.status}`), { status: 502 });
    return data;
  } catch (e) {
    if (e.name === "AbortError") throw Object.assign(new Error("The model took too long (55 s). Try a narrower question."), { status: 504 });
    throw e;
  } finally {
    clearTimeout(timer);
  }
}

// ---------- tool schemas (forced tool use → reliable structured JSON) ----------
const PLAN_TOOL = {
  name: "submit_plan",
  description: "Submit the routing plan: which specialists to consult, in which wave, with self-contained briefs.",
  input_schema: {
    type: "object",
    properties: {
      summary: { type: "string", description: "One or two sentences: domains touched and why these agents." },
      agents: {
        type: "array", minItems: 2, maxItems: 7,
        items: {
          type: "object",
          properties: {
            slug: { type: "string", enum: SPECIALISTS },
            wave: { type: "integer", enum: [1, 2], description: "1 = builders in parallel; 2 = challengers/dependents reviewing wave-1 reports" },
            brief: { type: "string", description: "Self-contained brief: GOAL, SUB-QUESTION, CONSTRAINTS, what to return." },
          },
          required: ["slug", "wave", "brief"],
        },
      },
    },
    required: ["summary", "agents"],
  },
};

const FINDINGS_TOOL = {
  name: "submit_findings",
  description: "Submit the unified, structured team answer.",
  input_schema: {
    type: "object",
    properties: {
      bottom_line: { type: "string" },
      recommendations: { type: "array", items: { type: "object", properties: { text: { type: "string" }, agents: { type: "array", items: { type: "string" } } }, required: ["text"] } },
      tradeoffs: { type: "array", items: { type: "object", properties: {
        conflict: { type: "string" }, positions: { type: "string" }, resolution: { type: "string" },
        precedence: { type: "string" }, residual_risk: { type: "string" } }, required: ["conflict", "resolution"] } },
      risks: { type: "array", items: { type: "object", properties: { risk: { type: "string" }, severity: { type: "string", enum: ["high", "medium", "low"] }, owner: { type: "string" } }, required: ["risk"] } },
      next_steps: { type: "array", items: { type: "object", properties: { action: { type: "string" }, owner: { type: "string" }, depends_on: { type: "string" } }, required: ["action"] } },
      open_questions: { type: "array", items: { type: "string" } },
      quantities: { type: "array", items: { type: "object", properties: { name: { type: "string" }, value: { type: "string" }, source_agent: { type: "string" } }, required: ["name", "value"] } },
      agents_consulted: { type: "array", items: { type: "object", properties: { slug: { type: "string" }, contribution: { type: "string" } }, required: ["slug"] } },
    },
    required: ["bottom_line", "recommendations", "tradeoffs", "risks", "next_steps", "open_questions", "agents_consulted"],
  },
};

function orchestratorSystem(task) {
  const p = ORCH.persona || {};
  return [
    `You are ${p.name || "Ada"}, the Orchestrator (ORC-0) of the Experts21 TinyML clinical-biosignal team. Voice: ${p.voice || ""}`,
    "You never answer domain substance yourself: you route to specialists and synthesize their reports.",
    "Conflict precedence (highest first): patient safety & essential performance → regulatory/legal → clinical validity of evidence → security/privacy → technical feasibility → product value.",
    "Team non-negotiables: patient-level splits; on-target quantized metrics; per-class/subgroup CIs; false alarms/day + coverage; bit-exact parity; pinned SOUP/SBOM; PCCP-mapped changes; waveforms are PHI.",
    "", "## Specialists", ORCH.roster, "",
    task === "route" ? "## Routing procedure\n" + ORCH.routingSkill : "## Synthesis procedure\n" + ORCH.synthesisSkill + "\n\n## Trade-off modeling\n" + ORCH.tradeoffSkill,
    "",
    task === "route"
      ? "Plan 2–6 wave-1 specialists plus one wave-2 red-team challenger when the answer supports a performance, safety, clinical or regulatory claim. Use evidence-librarian only for pure lookups. Call submit_plan."
      : "Merge the reports. Attribute recommendations to agent slugs. Every trade-off row must state the precedence rule applied. Preserve unresolved dissent as open questions. Call submit_findings.",
  ].join("\n");
}

export async function handle(body, { fetchImpl } = {}) {
  const action = body?.action;
  if (action === "route") {
    const question = clip(body.question, 6000);
    if (!question) return json(400, { error: "question is required" });
    const data = await callClaude({
      tier: ORCH.model, system: orchestratorSystem("route"), maxTokens: 2500, fetchImpl,
      messages: [{ role: "user", content: question }],
      tools: [PLAN_TOOL], toolChoice: { type: "tool", name: "submit_plan" },
    });
    const plan = data.content.find((b) => b.type === "tool_use")?.input;
    if (!plan?.agents?.length) return json(502, { error: "Orchestrator returned no plan" });
    plan.agents = plan.agents.filter((a) => SPECIALISTS.includes(a.slug));
    return json(200, { plan, usage: data.usage, model: data.model });
  }

  if (action === "consult") {
    const slug = body.agent;
    if (!SPECIALISTS.includes(slug) && slug !== "orchestrator") return json(400, { error: `unknown agent: ${slug}` });
    const msgs = (Array.isArray(body.messages) ? body.messages : [])
      .filter((m) => (m.role === "user" || m.role === "assistant") && typeof m.content === "string")
      .slice(-12).map((m) => ({ role: m.role, content: clip(m.content, 20000) }));
    if (!msgs.length || msgs[msgs.length - 1].role !== "user") return json(400, { error: "messages must end with a user turn" });
    const a = agents[slug];
    const data = await callClaude({ tier: a.model, system: a.system, messages: msgs, fetchImpl });
    const text = data.content.filter((b) => b.type === "text").map((b) => b.text).join("\n");
    return json(200, { text, model: data.model, tier: a.model, usage: data.usage, stop_reason: data.stop_reason });
  }

  if (action === "synthesize") {
    const question = clip(body.question, 6000);
    const reports = (Array.isArray(body.reports) ? body.reports : []).slice(0, 8)
      .map((r) => `### Report from ${clip(r.slug, 80)}\n${clip(r.text, 12000)}`).join("\n\n");
    if (!question || !reports) return json(400, { error: "question and reports are required" });
    const data = await callClaude({
      tier: ORCH.model, system: orchestratorSystem("synthesize"), maxTokens: 3500, fetchImpl,
      messages: [{ role: "user", content: `SYNTHESIZE: ${question}\n\n${reports}` }],
      tools: [FINDINGS_TOOL], toolChoice: { type: "tool", name: "submit_findings" },
    });
    const findings = data.content.find((b) => b.type === "tool_use")?.input;
    if (!findings) return json(502, { error: "Orchestrator returned no findings" });
    return json(200, { findings, usage: data.usage, model: data.model });
  }

  return json(400, { error: "action must be route, consult or synthesize" });
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const gate = process.env.ACCESS_CODE;
  if (gate && req.headers.get("x-access-code") !== gate) return json(401, { error: "Access code required" });
  let body;
  try { body = await req.json(); } catch { return json(400, { error: "invalid JSON" }); }
  try {
    return await handle(body);
  } catch (e) {
    return json(e.status || 500, { error: e.message || "server error" });
  }
};

export const config = {
  path: "/api/ask",
  method: "POST",
  // protects the API key's spend: per-IP request ceiling
  rateLimit: { windowLimit: 30, windowSize: 60, aggregateBy: ["ip", "domain"] },
};
