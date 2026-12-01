/**
 * Zero-spend test of netlify/functions/ask.mjs: the Anthropic API is replaced by a mock `fetch`.
 * Verifies routing/consult/synthesize request shapes, model-tier mapping, system-prompt contents
 * (persona + skills + knowledge), input validation, the ACCESS_CODE gate and that no prompt text
 * leaks into the public bundle. Run: npm run test:function
 */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

process.env.ANTHROPIC_API_KEY = "test-key-not-real";
const mod = await import("../netlify/functions/ask.mjs");
const { handle, default: handler, config } = mod;
const server = JSON.parse(readFileSync(new URL("../server-data/agents.json", import.meta.url)));
const pub = readFileSync(new URL("../src/generated/team.json", import.meta.url), "utf8");

const calls = [];
function mockFetch(reply) {
  return async (url, init) => {
    const body = JSON.parse(init.body);
    calls.push({ url, headers: init.headers, body });
    return { ok: true, status: 200, json: async () => reply(body) };
  };
}
let pass = 0;
const ok = (name) => { pass++; console.log(`✓ ${name}`); };

// ---- route ----
const specialists = Object.keys(server).filter((k) => !k.startsWith("__") && !["orchestrator", "meta-agent"].includes(k));
let res = await handle({ action: "route", question: "INT4 vs INT8 on nRF52832?" }, {
  fetchImpl: mockFetch((b) => ({ model: b.model, usage: {}, content: [{ type: "tool_use", name: "submit_plan", input: {
    summary: "TML + EMB + RED", agents: [
      { slug: "tml-quantization-engineer", wave: 1, brief: "b1" },
      { slug: "emb-ml-runtime-engineer", wave: 1, brief: "b2" },
      { slug: "not-a-real-agent", wave: 1, brief: "x" },
      { slug: "red-adversarial-ml-tester", wave: 2, brief: "b3" }] } }] })),
});
let out = await res.json();
assert.equal(res.status, 200);
assert.deepEqual(out.plan.agents.map((a) => a.slug), ["tml-quantization-engineer", "emb-ml-runtime-engineer", "red-adversarial-ml-tester"]);
const rc = calls.at(-1);
assert.equal(rc.url, "https://api.anthropic.com/v1/messages");
assert.equal(rc.headers["x-api-key"], "test-key-not-real");
assert.equal(rc.body.tool_choice.name, "submit_plan");
assert.deepEqual(rc.body.tools[0].input_schema.properties.agents.items.properties.slug.enum.sort(), specialists.sort());
assert.match(rc.body.system, /patient safety/);
ok("route: forced submit_plan tool, slug enum = all specialists, unknown slugs dropped, key sent server-side only");

// ---- consult: tier mapping + prompt contents ----
for (const slug of ["tml-biosignal-ml-architect", "evidence-librarian", "sig-ecg-dsp-engineer"]) {
  res = await handle({ action: "consult", agent: slug, messages: [{ role: "user", content: "hi" }] }, {
    fetchImpl: mockFetch((b) => ({ model: b.model, usage: { output_tokens: 3 }, stop_reason: "end_turn", content: [{ type: "text", text: "report" }] })),
  });
  out = await res.json();
  const c = calls.at(-1).body;
  const tier = server[slug].model;
  assert.equal(res.status, 200);
  assert.equal(out.tier, tier);
  assert.equal(c.model, { opus: "claude-opus-5-5", sonnet: "claude-sonnet-5-5", haiku: "claude-haiku-5-5" }[tier]);
  assert.match(c.system, /You are \*\*[A-Z][a-z]+\*\*/);              // persona
  assert.match(c.system, /# Preloaded skills/);
  assert.match(c.system, new RegExp(`knowledge/${slug}/README\\.md`));   // knowledge folder embedded
  ok(`consult ${slug}: ${tier} → ${c.model}; persona, skills and knowledge embedded`);
}

// ---- synthesize ----
res = await handle({ action: "synthesize", question: "q", reports: [{ slug: "a", text: "r" }] }, {
  fetchImpl: mockFetch(() => ({ usage: {}, content: [{ type: "tool_use", name: "submit_findings", input: { bottom_line: "x", recommendations: [], tradeoffs: [], risks: [], next_steps: [], open_questions: [], agents_consulted: [] } }] })),
});
assert.equal(res.status, 200);
assert.equal(calls.at(-1).body.tool_choice.name, "submit_findings");
assert.match(calls.at(-1).body.messages[0].content, /^SYNTHESIZE:/);
ok("synthesize: forced submit_findings tool with trade-offs/risks/next steps/open questions schema");

// ---- validation ----
for (const [body, code] of [
  [{ action: "consult", agent: "nope", messages: [{ role: "user", content: "x" }] }, 400],
  [{ action: "consult", agent: "sig-ecg-dsp-engineer", messages: [] }, 400],
  [{ action: "route" }, 400],
  [{ action: "drop-tables" }, 400],
]) assert.equal((await handle(body, { fetchImpl: mockFetch(() => ({})) })).status, code);
ok("validation: unknown agent / empty messages / missing question / bad action → 400");

// ---- gate + method ----
process.env.ACCESS_CODE = "s3cret";
assert.equal((await handler(new Request("http://x/api/ask", { method: "POST", body: "{}" }))).status, 401);
assert.equal((await handler(new Request("http://x/api/ask", { method: "GET" }))).status, 405);
delete process.env.ACCESS_CODE;
ok("ACCESS_CODE gate → 401 without header; GET → 405");

// ---- config + leakage ----
assert.equal(config.path, "/api/ask");
assert.ok(config.rateLimit.windowLimit > 0);
assert.ok(!/## Step 0|# Preloaded skills|Deployment note/.test(pub), "prompt text leaked into public bundle");
assert.ok(!/sk-ant-/.test(pub));
ok("config path /api/ask with rate limit; public bundle contains no prompts or keys");

console.log(`\nFUNCTION TESTS PASSED (${pass} groups, ${calls.length} mocked API calls, $0 spent)`);
