/**
 * Build-time loader: reads the repository's agent team and writes two bundles.
 *   src/generated/team.json      PUBLIC  (shipped to the browser): names, roles, personas, model tiers,
 *                                         skills, knowledge-folder manifests. No prompts.
 *   server-data/agents.json      SERVER  (imported only by the Netlify Function): full system prompts
 *                                         with preloaded skills and knowledge text.
 * Run automatically by `npm run build` / `npm run dev`.
 */
import { readFileSync, writeFileSync, readdirSync, statSync, existsSync, mkdirSync } from "node:fs";
import { join, relative, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { parse as parseYaml } from "yaml";

const WEB = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const REPO = resolve(WEB, "..");
const AGENTS = join(REPO, ".claude", "agents");
const SKILLS = join(REPO, ".claude", "skills");
const KNOW = join(REPO, "knowledge");
const TEXT_EXT = new Set([".md", ".csv", ".yaml", ".yml", ".json", ".txt"]);
const KNOWLEDGE_CAP = 120_000; // chars of knowledge text embedded per agent

const DOMAINS = {
  CLN: "Clinical Physiology", SIG: "Signal Processing", TML: "TinyML Modeling & Compression",
  EMB: "Embedded Systems & Firmware", HWP: "Hardware & Power", VAL: "Biostatistics & Validation",
  REG: "Regulatory & Compliance", SEC: "Security & Privacy", PRD: "Product & Systems",
  RED: "Red Team", ORC: "Orchestration & Meta", META: "Orchestration & Meta",
};

function splitFrontmatter(text, file) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) throw new Error(`no frontmatter: ${file}`);
  return [parseYaml(m[1]), m[2]];
}

function walk(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

function parseIndex(md) {
  // rows: | file | doc_type | status | added | review_by | owner | summary |
  return md.split("\n")
    .filter((l) => /^\|/.test(l) && !/^\|\s*-/.test(l) && !/^\|\s*file\s*\|/i.test(l))
    .map((l) => l.split("|").slice(1, -1).map((c) => c.trim()))
    .filter((c) => c.length >= 7 && c[0])
    .map(([file, doc_type, status, added, review_by, owner, summary]) => ({ file, doc_type, status, added, review_by, owner, summary }));
}

const skillText = Object.fromEntries(
  (existsSync(SKILLS) ? readdirSync(SKILLS) : [])
    .filter((s) => existsSync(join(SKILLS, s, "SKILL.md")))
    .map((s) => {
      const [fm, body] = splitFrontmatter(readFileSync(join(SKILLS, s, "SKILL.md"), "utf8"), s);
      return [s, { description: fm.description, body: body.trim() }];
    }),
);

const publicAgents = [];
const serverAgents = {};
for (const f of readdirSync(AGENTS).filter((x) => x.endsWith(".md")).sort()) {
  const [fm, body] = splitFrontmatter(readFileSync(join(AGENTS, f), "utf8"), f);
  const head = body.match(/^# (.+?) \(([A-Z]+-\d+)\)(?::\s*(.+))?$/m) || [];
  const code = head[2] || "";
  const persona = body.match(/You are \*\*([^*]+)\*\*\. \*\*Voice:\*\* (.*?) \*\*Working style:\*\* (.*?)\n/) || [];
  const mission = (body.match(/\*\*Mission:\*\* (.+)/) || [])[1] || fm.description;
  const kdir = join(KNOW, fm.name);
  const kfiles = walk(kdir).filter((p) => !p.endsWith(".gitkeep") && !p.includes("/_archive/"));
  const indexPath = join(kdir, "INDEX.md");
  const index = existsSync(indexPath) ? parseIndex(readFileSync(indexPath, "utf8")) : [];
  const manifest = kfiles.map((p) => ({ file: relative(REPO, p), bytes: statSync(p).size }))
    .sort((a, b) => a.file.localeCompare(b.file));

  // ---- server prompt: agent body + preloaded skills + knowledge text ----
  let used = 0;
  const kText = [];
  for (const p of kfiles.sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))) {
    const ext = p.slice(p.lastIndexOf(".")).toLowerCase();
    if (!TEXT_EXT.has(ext)) continue;
    const t = readFileSync(p, "utf8");
    if (used + t.length > KNOWLEDGE_CAP) break;
    used += t.length;
    kText.push(`<knowledge-file path="${relative(REPO, p)}">\n${t}\n</knowledge-file>`);
  }
  const skills = (fm.skills || []).filter((s) => skillText[s]);
  const system = [
    "# Deployment note (web app)",
    "You are running inside the Experts21 web app through the Anthropic Messages API. You have NO tools.",
    "Your Step 0 has been done for you: the knowledge folder files and your preloaded skills are embedded below. Treat them as read,",
    "and name the knowledge files you relied on (by path) under 'Quantities & assumptions'. The research corpus docs/ is not embedded;",
    "cite [S##] IDs only for facts you are confident appear in it, and mark uncertain claims V.",
    "Keep answers decision-ready and concise (aim for under ~900 words) because the web app has a response-time limit.",
    "",
    body.trim(),
    "",
    "# Preloaded skills",
    ...skills.map((s) => `\n<skill name="${s}">\n${skillText[s].body}\n</skill>`),
    "",
    `# Knowledge folder knowledge/${fm.name}/ (pre-loaded)`,
    ...kText,
  ].join("\n");
  serverAgents[fm.name] = { model: fm.model || "sonnet", system };

  publicAgents.push({
    slug: fm.name,
    code,
    title: head[1] || fm.name,
    domain: DOMAINS[code.split("-")[0]] || "Other",
    domainCode: code.split("-")[0],
    mission,
    model: fm.model || "inherit",
    persona: { name: persona[1] || head[3] || "", voice: persona[2] || "", style: persona[3] || "" },
    skills: fm.skills || [],
    knowledge: { files: manifest, index, curated: manifest.filter((m) => !/\/(README|INDEX)\.md$/.test(m.file)).length },
  });

  function rank(p) { return p.endsWith("README.md") ? 0 : p.endsWith("INDEX.md") ? 1 : 2; }
}

const order = ["CLN", "SIG", "TML", "EMB", "HWP", "VAL", "REG", "SEC", "PRD", "RED", "ORC", "META"];
publicAgents.sort((a, b) => order.indexOf(a.domainCode) - order.indexOf(b.domainCode) || a.code.localeCompare(b.code));

// orchestration context for route/synthesize (server only)
const roster = publicAgents
  .filter((a) => !["orchestrator", "meta-agent"].includes(a.slug))
  .map((a) => `- ${a.slug} (${a.code}, ${a.title}, ${a.model}): ${a.mission}`).join("\n");
const orch = serverAgents["orchestrator"];
serverAgents.__orchestration = {
  model: orch?.model || "sonnet",
  persona: publicAgents.find((a) => a.slug === "orchestrator")?.persona || {},
  roster,
  routingSkill: skillText["query-routing"]?.body || "",
  synthesisSkill: skillText["cross-domain-synthesis"]?.body || "",
  tradeoffSkill: skillText["tradeoff-modeling"]?.body || "",
};

mkdirSync(join(WEB, "src", "generated"), { recursive: true });
mkdirSync(join(WEB, "server-data"), { recursive: true });
writeFileSync(join(WEB, "src", "generated", "team.json"),
  JSON.stringify({ generatedAt: new Date().toISOString(), agents: publicAgents }, null, 1));
writeFileSync(join(WEB, "server-data", "agents.json"), JSON.stringify(serverAgents));
const kb = (s) => (s / 1024).toFixed(0);
console.log(`team data: ${publicAgents.length} agents · public ${kb(JSON.stringify(publicAgents).length)} kB · server ${kb(JSON.stringify(serverAgents).length)} kB`);
