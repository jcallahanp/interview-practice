# Open Health
Open-source, self-hosted health log that any MCP client can read and write, running as one Cloudflare Worker.

## What it is
A public, MIT-licensed MCP server with 24 tools. The data lands in SQLite (Cloudflare D1) in the owner's own Cloudflare account. The same Worker serves a dashboard, a web MCP console and webhooks for phone health apps.

## The business problem
Health apps keep data in the vendor's cloud and decide what an AI can see. Open Health gives each owner a copy in their own account, on Cloudflare's free plan, with no AI keys and no per-user cost to the maintainer. The server makes no LLM calls: the user's agent estimates macros, and the server stores them.

## How it works, end to end
1. **AI app → `/register`:** the client reads OAuth metadata and registers for a client ID.
2. **AI app → `/authorize`:** with a PKCE challenge; the owner types the passphrase; the Worker redirects to the app with a code.
3. **AI app → `/token`:** code plus verifier buys an access token, stored in KV.
4. **AI app → `/mcp`:** `initialize` and `tools/list` with the bearer token.
5. **AI app → `/mcp`:** `tools/call` for `log_meal` with the agent's macro estimate.
6. **Worker → D1:** one validated row with an `entry_id`; the reply returns `logged` and the ID.
7. **Phone app → `/ingest`:** Health Auto Export (iPhone) or HC Webhook (Android) posts JSON with an ingest token; one batch writes daily metrics.
8. **Browser → dashboard:** the owner signs in; the dashboard reads D1.

## Components
- **Worker:** routes `/mcp`, OAuth, pages, export and ingest.
- **OAuth provider:** Cloudflare's OAuth library plus a passphrase consent page.
- **D1:** all health data, 8 migrations.
- **KV:** OAuth tokens and failed-attempt counters.

## Technical concepts

### Web services and APIs
- **JSON-RPC 2.0:** a message format where each request names a `method`, carries `params` and an `id`, and gets a matching `result` or `error`. MCP calls use it.
- **MCP:** a protocol that lets an AI app discover a server's tools and call them. Open Health exposes 24.
- **Streamable HTTP:** MCP's HTTP transport: the client POSTs JSON-RPC to one endpoint and gets JSON or a server-sent event stream back. Open Health serves it at `/mcp`.
- **Webhooks:** the sender pushes data to a URL instead of being polled. Ingest returns, for example, 401 (bad token), 413 (over 5 MB), 400 (not JSON), 429 (rate-limited) or 200.

### API design and API management
- **Contracts:** what a caller must send and gets back. Zod schemas validate every tool's arguments.
- **Versioning:** changing without breaking callers. Client and server agree an MCP protocol version; the database uses numbered migrations.
- **Rate limits:** a cap on requests per caller. After 10 failed passphrases or 30 failed ingest tokens per IP in 10 minutes: 429.
- **Developer access:** how callers get credentials. Clients self-register; no gateway, plans or quotas, which an enterprise API gateway would add.

### Enterprise messaging and events
- **Sync vs async:** sync waits for the answer; async hands work to a queue. Every call here is sync; at enterprise scale a queue with retries and a dead-letter topic would buffer webhooks.
- **Idempotency:** a repeated request changes nothing. A retry with the returned `entry_id` gets `already_logged`; concurrent retries still make one row.
- **Duplicate guard:** catches a re-send that has no ID. For meals: same description and meal type, eaten within 1 hour of a meal written in the last 2 hours, returns `possible_duplicate` and writes nothing unless `force` is set.
- **Ordering:** rules for which of two versions wins. Most wearable samples are keyed by source, kind, start and end (Health Connect raw records by vendor ID, day totals by date, sleep by night). The newer export wins.

### Integration architecture
- **Point-to-point:** each system connects directly to another. One Worker links AI clients, phone apps and the database. At enterprise scale an iPaaS or integration hub would connect systems through shared connectors and mappings.
- **Mapping:** converting one format into another. Two parsers convert kJ to kcal, lb to kg, times to local dates.
- **Orchestration:** running steps in a fixed order. Ingest parses, resolves overlaps, then writes one atomic batch.

### Data handling and quality
- **Validation:** checking data before storing it. Out-of-range values are refused; inconsistent macros get a warning.
- **Deduplication:** keeping one copy of each fact. Stored step spans never overlap; a covering span replaces a smaller one.
- **Bulk writes:** many rows per statement. Lists go in as one JSON parameter, since D1 allows 100 bound parameters.

### Security
- **OAuth 2.1 and PKCE:** OAuth gives an app a token without the password; PKCE sends a secret's hash first and the secret later, so a stolen code is useless. The checks use S256.
- **Dynamic client registration:** a client registers itself, no manual setup. Tokens are bound to `<origin>/mcp`.
- **Secrets:** values that grant access. There is one, `OWNER_PASSPHRASE`; the cookie key derives from it via HMAC-SHA256.
- **Hashed tokens:** storing a hash means a leaked database reveals no token. The 32-byte ingest token is stored only as a SHA-256 hash and compared in constant time.

### Reliability, testing and monitoring
- **End-to-end checks:** tests that drive the real system from outside. There are 135 checks in `checks/run.sh all`; most groups start their own local `wrangler dev` with a fresh database.
- **CI:** a service that runs the checks on every change. GitHub Actions runs a type check and all 135 checks, including a git-history secrets scan, on pushes and pull requests to main, offline, with no keys.
- **Monitoring:** seeing a running system's health. Here: `/healthz`, Workers observability, `ingest_log`.

### AI and LLMs
- **Models:** the LLM that reasons over requests. None runs in the server; the client's model estimates macros.
- **Prompts:** instructions given to a model. The `initialize` reply carries them; `AGENTS.md` repeats them.
- **Guardrails:** rules that limit what an agent does. Tool descriptions tell agents to confirm deletes and reuse only a returned `entry_id`.
- **Evals:** repeatable tests of model behaviour. None; a fresh agent cloned the repo and logged a meal through Claude Code.

## Design decisions and trade-offs
- **Free-plan Worker:** no per-user cost. Cost: 10 ms CPU per request, so queries batch.
- **No LLM calls:** no keys. Cost: macros only as good as the agent's estimate.
- **One owner, one passphrase:** one secret. Cost: no multi-user accounts.

## Limits and what is not built
- Version 0.1; not security-audited.
- Apple Health ingest tested with fixtures, not a live iPhone.
- Demo: fake (simulated) data, no sign-in.
- Not medical software.

## Key numbers
- 24 MCP tools.
- 135 checks, green in CI.
- 60 days of fake demo data.
- 5 MB ingest cap.
- 2-hour duplicate window.

## Sources
- /home/claude/jcallahanp/open-health/README.md
- /home/claude/jcallahanp/open-health/docs/DESIGN.md
- /home/claude/jcallahanp/open-health/GOAL.md, PROGRESS.md, CLAUDE.md
- /home/claude/jcallahanp/open-health/src/index.ts, auth.ts, ingest.ts, tools.ts, nutrition.ts, util.ts, console.ts
- /home/claude/jcallahanp/open-health/checks/run.sh (OAuth PKCE S256 flow, Streamable HTTP headers)
- /home/claude/jcallahanp/open-health/wrangler.jsonc, package.json, .github/workflows/ci.yml
- /home/claude/portfolio/docs/inventory.md section G
- /home/claude/portfolio/site/data/projects.js entry "open-health"
