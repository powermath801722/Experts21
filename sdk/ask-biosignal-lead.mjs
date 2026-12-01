#!/usr/bin/env node
/**
 * Ask the TinyML & Edge Biosignal Architect (tml-biosignal-ml-architect) a question
 * through the Claude Agent SDK, loading the agent from .claude/agents/ plus its
 * knowledge folder (knowledge/<agent>/).
 *
 *   node ask-biosignal-lead.mjs --check                      # zero-spend loader check (no API call)
 *   node ask-biosignal-lead.mjs "Does a 30k-param INT8 CNN fit nRF52832?"
 *   node ask-biosignal-lead.mjs --agent sig-ecg-dsp-engineer --budget 1 "..."
 *
 * Requires ANTHROPIC_API_KEY for live runs. See sdk/README.md.
 */
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, relative, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { parse as parseYaml } from "yaml";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DEFAULT_AGENT = "tml-biosignal-ml-architect";
const MAX_KNOWLEDGE_BYTES = 400_000; // safety cap on embedded knowledge
const TEXT_EXT = new Set([".md", ".csv", ".yaml", ".yml", ".json", ".txt"]);

// ---------- CLI ----------
function parseArgs(argv) {
  const o = { check: false, agent: DEFAULT_AGENT, budget: 2, verbose: false, question: "" };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--check" || a === "--dry-run") o.check = true;
    else if (a === "--agent") o.agent = argv[++i];
    else if (a === "--budget") o.budget = Number(argv[++i]);
    else if (a === "--verbose") o.verbose = true;
    else if (a === "-h" || a === "--help") o.help = true;
    else rest.push(a);
  }
  o.question = rest.join(" ").trim();
  if (!o.agent || !/^[a-z0-9-]+$/.test(o.agent)) { console.error("--agent needs an agent slug, e.g. tml-quantization-engineer"); process.exit(2); }
  if (!(o.budget > 0)) { console.error("--budget needs a positive number of USD, e.g. --budget 1"); process.exit(2); }
  return o;
}

// ---------- loaders ----------
export function loadAgent(slug) {
  const path = join(REPO, ".claude", "agents", `${slug}.md`);
  if (!existsSync(path)) throw new Error(`agent file not found: ${relative(REPO, path)}`);
  const text = readFileSync(path, "utf8");
  const m = text.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) throw new Error(`no YAML frontmatter in ${relative(REPO, path)}`);
  const fm = parseYaml(m[1]);
  if (!fm.name || !fm.description) throw new Error("frontmatter needs name and description");
  const persona = (m[2].match(/You are \*\*([^*]+)\*\*\. \*\*Voice:\*\* (.*?) \*\*Working style:\*\* (.*?)\n/) || []).slice(1);
  return { path, fm, body: m[2], persona };
}

function walk(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

export function loadKnowledge(slug) {
  const dir = join(REPO, "knowledge", slug);
  const files = walk(dir).filter((p) => !p.includes(`${"/"}_archive${"/"}`) && !p.endsWith(".gitkeep"));
  const docs = [];
  let bytes = 0;
  const skipped = [];
  // README + INDEX first, then everything else in path order
  files.sort((a, b) => rank(a) - rank(b) || a.localeCompare(b));
  for (const p of files) {
    const ext = p.slice(p.lastIndexOf(".")).toLowerCase();
    const size = statSync(p).size;
    if (!TEXT_EXT.has(ext)) { skipped.push({ file: relative(REPO, p), reason: "binary (sidecar .meta.yaml is used instead)" }); continue; }
    if (bytes + size > MAX_KNOWLEDGE_BYTES) { skipped.push({ file: relative(REPO, p), reason: "size cap" }); continue; }
    docs.push({ file: relative(REPO, p), size, content: readFileSync(p, "utf8") });
    bytes += size;
  }
  return { dir: relative(REPO, dir), docs, skipped, bytes, curated: docs.filter((d) => !/\/(README|INDEX)\.md$/.test(d.file)).length };
  function rank(p) { return p.endsWith("README.md") ? 0 : p.endsWith("INDEX.md") ? 1 : 2; }
}

export function checkSkills(skills = []) {
  return skills.map((s) => ({ skill: s, ok: existsSync(join(REPO, ".claude", "skills", s, "SKILL.md")) }));
}

export function buildAgentDefinition(agent, knowledge) {
  const tools = String(agent.fm.tools || "Read, Grep, Glob")
    .split(",").map((t) => t.trim())
    .filter((t) => ["Read", "Grep", "Glob", "WebFetch", "WebSearch"].includes(t)); // read-only in this script
  const knowledgeBlock = knowledge.docs
    .map((d) => `<knowledge-file path="${d.file}">\n${d.content}\n</knowledge-file>`)
    .join("\n\n");
  const prompt = `${agent.body}

## Knowledge folder (pre-loaded by sdk/ask-biosignal-lead.mjs)

Step 0 is already done for you: below are the files under ${knowledge.dir}/ (README, INDEX and ${knowledge.curated} curated document(s)).
Treat them as read. In your answer, list under "Knowledge files consulted" the exact paths you relied on.
You can still Read files in docs/ and knowledge/ if you need more.

${knowledgeBlock}`;
  return {
    description: agent.fm.description,
    prompt,
    tools,
    model: agent.fm.model || "inherit",
    skills: agent.fm.skills || [],
  };
}

// ---------- main ----------
async function main() {
  const o = parseArgs(process.argv.slice(2));
  if (o.help || (!o.check && !o.question)) {
    console.log(`Usage:
  node ask-biosignal-lead.mjs --check                 zero-spend loader check
  node ask-biosignal-lead.mjs [--agent <slug>] [--budget <usd>] [--verbose] "<question>"`);
    process.exit(o.help ? 0 : 2);
  }

  const agent = loadAgent(o.agent);
  const knowledge = loadKnowledge(o.agent);
  const skills = checkSkills(agent.fm.skills);
  const def = buildAgentDefinition(agent, knowledge);

  if (o.check) {
    let sdkOk = true, sdkErr = "";
    try { await import("@anthropic-ai/claude-agent-sdk"); } catch (e) { sdkOk = false; sdkErr = e.message; }
    const rows = [
      ["agent file", relative(REPO, agent.path), true],
      ["name / model", `${agent.fm.name} / ${agent.fm.model ?? "(none)"}`, Boolean(agent.fm.model)],
      ["persona", agent.persona[0] ? `${agent.persona[0]}` : "(not found)", Boolean(agent.persona[0])],
      ["skills", `${skills.filter((s) => s.ok).length}/${skills.length} found: ${skills.map((s) => s.skill + (s.ok ? "" : "✗")).join(", ")}`, skills.every((s) => s.ok)],
      ["knowledge folder", `${knowledge.dir}: ${knowledge.docs.length} text file(s), ${knowledge.curated} curated, ${knowledge.bytes} bytes${knowledge.skipped.length ? `, ${knowledge.skipped.length} skipped` : ""}`, knowledge.docs.some((d) => d.file.endsWith("README.md"))],
      ["prompt size", `${def.prompt.length} chars (agent body + knowledge)`, true],
      ["tools (read-only)", def.tools.join(", "), def.tools.length > 0],
      ["Agent SDK import", sdkOk ? "@anthropic-ai/claude-agent-sdk resolves" : `FAILED: ${sdkErr}`, sdkOk],
      ["ANTHROPIC_API_KEY", process.env.ANTHROPIC_API_KEY ? "set (live runs possible)" : "not set (live runs will fail; the check itself needs no key)", true],
    ];
    for (const [k, v, ok] of rows) console.log(`${ok ? "✓" : "✗"} ${k.padEnd(18)} ${v}`);
    for (const d of knowledge.docs) console.log(`    · ${d.file} (${d.size} B)`);
    for (const s of knowledge.skipped) console.log(`    · skipped ${s.file}: ${s.reason}`);
    const pass = rows.every((r) => r[2]);
    console.log(pass ? "\nLOADER CHECK PASSED (no API call made, $0 spent)" : "\nLOADER CHECK FAILED");
    process.exit(pass ? 0 : 1);
  }

  if (!process.env.ANTHROPIC_API_KEY) {
    console.error("ANTHROPIC_API_KEY is not set. Export it (see sdk/README.md) or run with --check.");
    process.exit(2);
  }
  const { query } = await import("@anthropic-ai/claude-agent-sdk");
  const relay = `Call the Agent tool exactly once with subagent_type "${o.agent}" and pass the user's question verbatim as the prompt. ` +
    `When it returns, output its report verbatim, with no additions or summary.`;

  let consulted = false;
  for await (const msg of query({
    prompt: o.question,
    options: {
      cwd: REPO,
      settingSources: ["project"],            // loads .claude/skills so the agent's skills preload
      systemPrompt: relay,
      model: "haiku",                         // thin relay; the agent runs on its own frontmatter brain
      agents: { [o.agent]: def },             // programmatic definition overrides the filesystem one
      allowedTools: ["Agent", "Read", "Grep", "Glob"],
      disallowedTools: ["Write", "Edit", "Bash", "Agent(fork)"],
      env: { ...process.env, CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH: "1" },
      maxBudgetUsd: o.budget,
    },
  })) {
    if (msg.type === "assistant" && !msg.parent_tool_use_id) {
      for (const b of msg.message?.content ?? []) {
        if (b.type === "tool_use" && (b.name === "Agent" || b.name === "Task")) {
          consulted = true;
          if (o.verbose) console.error(`→ delegated to ${b.input?.subagent_type}`);
        }
      }
    }
    if (msg.type === "result") {
      console.log(msg.result ?? "");
      console.error(`\n[${msg.subtype}] cost $${msg.total_cost_usd?.toFixed?.(4) ?? msg.total_cost_usd} · agent consulted: ${consulted ? o.agent : "NO"}`);
      process.exit(msg.subtype === "success" ? 0 : 1);
    }
  }
}

main().catch((e) => { console.error(`error: ${e.message}`); process.exit(1); });
