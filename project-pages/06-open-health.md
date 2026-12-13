# Open Health
Open-source, self-hosted health log that any MCP client can read and write, running as one Cloudflare Worker.

## What it is
A public, MIT-licensed MCP server with 24 tools. Data lands in SQLite (Cloudflare D1) in the owner's own Cloudflare account.

## The business problem
Health apps keep data in vendor clouds and decide what an AI sees. Open Health gives each owner a copy in their own account.

## How it works, end to end
1. **AI app → `/register`:** reads OAuth metadata and registers for a client ID.
2. **AI app → `/authorize`:** sends a PKCE challenge; the owner types the passphrase; the Worker redirects back with a code.
3. **AI app → `/token`:** code plus verifier buys an access token, stored in KV.
4. **AI app → `/mcp`:** `initialize`, `tools/list`, then `tools/call` for `log_meal` with the agent's macro estimate.
5. **Worker → D1:** one validated row; the reply returns `logged` and its `entry_id`.
6. **Phone app → `/ingest`:** Health Auto Export (iPhone) or HC Webhook (Android) posts JSON; one batch writes daily metrics.
7. **Browser → dashboard:** the owner signs in; the dashboard reads D1.

## Components
- **Worker:** routes `/mcp`, OAuth, pages, export, ingest. **D1:** health data, 8 migrations. **KV:** OAuth tokens, failed-attempt counters.

## Technical concepts

### Web services and APIs
- **MCP:** clients discover and call tools via JSON-RPC 2.0 POSTs to `/mcp` (Streamable HTTP); replies: JSON or SSE stream.
- **Webhooks:** pushed, not polled. Ingest returns, for example, 401 (bad token), 413 (over 5 MB), 400 (not JSON), 429 or 200.

### API design and API management
- **Contracts and versioning:** Zod schemas validate every tool's arguments; out-of-range values are refused and inconsistent macros get a warning. Client and server agree an MCP protocol version.
- **Rate limits:** after 10 failed passphrases or 30 failed ingest tokens per IP in 10 minutes: 429.

### Enterprise messaging and events
- **Idempotency:** a retry with the returned `entry_id` gets `already_logged`; concurrent retries still make one row.
- **Duplicate guard:** for a meal re-sent without an ID: same description and meal type, eaten within 1 hour of a meal written in the last 2 hours, returns `possible_duplicate` and writes nothing unless `force` is set.

### Integration architecture
- **Mapping and orchestration:** converts kJ to kcal, lb to kg, times to local dates; resolves overlaps; writes one atomic batch.

### Security
- **OAuth 2.1 and PKCE:** PKCE sends a secret's hash first and the secret later, so a stolen code is useless (S256).
- **Secrets and tokens:** the only configured secret is `OWNER_PASSPHRASE`. The 32-byte ingest token is stored only as a SHA-256 hash, compared in constant time.

### Reliability, testing and monitoring
- **CI:** GitHub Actions runs a type check and all 135 checks, including a git-history secrets scan, on pushes and PRs to main.

### AI and LLMs
- **Guardrails:** tool descriptions tell agents to confirm deletes and reuse only a returned `entry_id`.

## Design decisions and trade-offs
- **Free-plan Worker:** no per-user cost. Cost: 10 ms CPU per request, so queries batch.
- **No LLM calls:** no keys. Cost: macros only as good as the agent's estimate.
- **One owner, one passphrase:** one secret. Cost: no multi-user accounts.

## Limits and what is not built
- Version 0.1; not security-audited; not medical software. Apple Health ingest tested with fixtures, not a live iPhone.

## Key numbers
- 24 MCP tools; 135 checks, green in CI; 60 days of fake (simulated) demo data; 5 MB ingest cap; 2-hour duplicate window.

## Sources
- /home/claude/jcallahanp/open-health/README.md
- /home/claude/jcallahanp/open-health/docs/DESIGN.md
- /home/claude/jcallahanp/open-health/GOAL.md, PROGRESS.md, CLAUDE.md
- /home/claude/jcallahanp/open-health/src/index.ts, auth.ts, ingest.ts, tools.ts, nutrition.ts, util.ts, console.ts
- /home/claude/jcallahanp/open-health/checks/run.sh (OAuth PKCE S256 flow, Streamable HTTP headers)
- /home/claude/jcallahanp/open-health/wrangler.jsonc, package.json, .github/workflows/ci.yml
- /home/claude/portfolio/docs/inventory.md section G
- /home/claude/portfolio/site/data/projects.js entry "open-health"
