# Experts21 Team Console (web/)

A React (Vite) web app for consulting the Experts21 TinyML clinical-biosignal team:

- **Sidebar:** every agent with persona name, role, persona summary (voice) and **model tier** (opus / sonnet / haiku), grouped by domain and searchable.
- **One specialist:** a chat with any agent. The header shows the mission, voice, working style, preloaded skills and the **knowledge-folder manifest** (files, doc types, status).
- **Ask the whole team:** the orchestrator ("Ada") routes the question to 2–6 specialists plus a red-team challenger. The UI shows the coordination live (plan → wave 1 → wave 2 → synthesis), then **structured findings**:
  - Bottom line and attributed recommendations
  - Trade-offs and conflict resolutions, with the precedence rule applied
  - Risks by severity
  - Next steps with owners
  - Open questions
  - Quantities
  - Agents consulted

## How it is wired

```
browser ──POST /api/ask──▶ Netlify Function (web/netlify/functions/ask.mjs) ──▶ Anthropic Messages API
          route | consult | synthesize        ANTHROPIC_API_KEY stays server-side
```

- **Build-time loading.** `npm run build` first runs `scripts/build-team-data.mjs`, which reads the repository's `.claude/agents/*.md`, `.claude/skills/*/SKILL.md` and `knowledge/<agent>/`. It writes two bundles:
  - `src/generated/team.json` is **public** UI metadata: names, roles, personas, model tiers, skills and knowledge manifests. It contains no prompts.
  - `server-data/agents.json` is **server-only**: each agent's full system prompt with its preloaded skills and knowledge text. Only the function imports it.
- **The function.** Every Anthropic call goes through one Netlify Function, which reads `ANTHROPIC_API_KEY` from the environment, so keys never reach the client.
- **Model tiers.** Tiers map to model IDs: `opus` → `claude-opus-5-5`, `sonnet` → `claude-sonnet-5-5`, `haiku` → `claude-haiku-5-5`. Override them with `MODEL_OPUS`, `MODEL_SONNET` and `MODEL_HAIKU`.
- **Time limits.** Netlify's synchronous function limit is 60 s and can't be changed, so the browser drives the team pipeline as separate calls, each finishing well inside the limit: one route call, parallel specialist consults, a challenger consult, then one synthesis call. Responses are capped at 1,500–1,800 tokens per specialist.
- **Spend protection.**
  - A per-IP rate limit (30 requests/min) is set in the function's `config.rateLimit`.
  - Input sizes and agent names are validated.
  - An optional **`ACCESS_CODE`** gate is available: when set, requests must send the matching `x-access-code` header, which the UI's "Access code" button stores in the browser.
- **Knowledge stays current.** Knowledge folders are baked in at build time, so each push to `main` (for example after uploading a document to `knowledge/<agent>/`) rebuilds the site with the new knowledge.

## Local development

```bash
cd web
```

```bash
npm install
```

The zero-spend function test mocks the Anthropic API, so it needs no key:

```bash
npm run test:function
```

The production build writes to `dist/`:

```bash
npm run build
```

To run the full app with the function locally, use the Netlify CLI from the **repository root**, where `netlify.toml` lives:

```bash
npx netlify-cli@latest dev
```

For local live calls, put `ANTHROPIC_API_KEY` in a git-ignored `.env` file at the repository root. Never commit it.

## Deploying to Netlify

1. **New site from Git.** In Netlify, choose *Add new site → Import an existing project*, then pick this GitHub repository and the `main` branch. The root `netlify.toml` sets everything:

   | Setting | Value |
   |---|---|
   | Base directory | `web` |
   | Build command | `npm run build` |
   | Publish directory | `web/dist` |
   | Functions directory | `web/netlify/functions` |
   | Node version | 22 |

2. **Environment variables** (*Site configuration → Environment variables*):

   | Variable | Required | Purpose |
   |---|---|---|
   | `ANTHROPIC_API_KEY` | **yes** | Anthropic API key (Claude Console). Set it with scope *Functions*. |
   | `ACCESS_CODE` | recommended | Shared passphrase. Without it, anyone with the URL can spend your API credits (within the rate limit). |
   | `MODEL_OPUS` / `MODEL_SONNET` / `MODEL_HAIKU` | no | Override the model ID for a tier |

3. **Deploy once.** Once the site is linked, Netlify builds and deploys **on every push to `main`**. To save deploy minutes, batch content changes, such as several knowledge uploads, before pushing. Or turn off auto-publishing and publish manually.

4. **Smoke test:**
   1. Open the site and pick an agent.
   2. Ask a short question.
   3. Then run one team example.
   4. Check *Functions → ask* logs for errors.

### Cost notes

- A single-specialist answer costs one model call.
- A team answer costs 1 route call + N specialist calls + 1 synthesis call. With opus-tier specialists that's typically a few dollars per team question.
- Keep `ACCESS_CODE` set on any public URL.

## Verification status (2026-12-01)

All checks below ran with **no API key and $0 spent**:

- `npm run test:function`: **PASSED**. 8 groups and 5 mocked API calls cover route, consult, synthesize, the tier → model mapping, persona + skills + knowledge in prompts, validation, the `ACCESS_CODE` gate and a check that no prompts leak into the public bundle.
- `npm run build`: **PASSED**. The JS bundle is 229 kB (72 kB gzip), and a scan of `dist/` found no API keys or prompt text.
- Headless browser end-to-end test (Playwright) against the built `dist/`, with `/api/ask` served by the real function handler and a mocked Anthropic API:
  - The sidebar lists 32 agents with opus, sonnet and haiku tiers.
  - Team mode runs route → wave 1 → wave 2 → synthesis and renders every findings section.
  - The single-agent chat answers, and the knowledge manifest lists 8 files for Rafael.
  - No horizontal scroll at phone width, and no page errors.
- The function bundles with esbuild, the same bundler `netlify.toml` selects, and the bundled handler answers correctly.
- **Not run:** a live Anthropic call (no key in the build container) and `netlify build` / `netlify dev`. Netlify CLI use was held back for the single final deploy. Run the smoke test above after that deploy.

## Files

| Path | Purpose |
|---|---|
| `scripts/build-team-data.mjs` | Build-time loader for agents, personas, model tiers, skills and knowledge manifests |
| `netlify/functions/ask.mjs` | Server-side proxy: route / consult / synthesize, with forced-tool structured output, validation, gate and rate limit |
| `scripts/test-function.mjs` | Zero-spend tests with a mocked Anthropic API |
| `src/App.jsx` | Sidebar, specialist chat, team console, findings view |
| `src/Markdown.jsx` | Safe Markdown renderer (no HTML injection) |
| `../netlify.toml` | Root Netlify configuration |
