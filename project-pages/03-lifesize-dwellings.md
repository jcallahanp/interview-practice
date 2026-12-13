# Lifesize Dwellings: Website and Boomi Lead Intake
A new website for a small design-build crew, with a lead form that runs through a Boomi intake process.

## What it is
A static Astro site on Cloudflare Pages for a design-build crew near Lake Lure, NC. Its contact form feeds a Boomi process that logs each lead and sends two emails. The site is a pre-launch preview awaiting owner sign-off.

## The business problem
The old site was one static page: low-resolution photos, no project pages, no SEO basics, and a JotForm iframe that threw errors. Leads had no follow-up.

## How it works, end to end
1. **Browser to Pages Function:** the form POSTs JSON over HTTPS to `/api/lead`.
2. **Pages Function:** drops honeypot spam, validates fields, stamps a lead ID (UUID).
3. **Pages Function to Boomi:** POSTs the lead to a Boomi listener with Basic auth, waiting up to 60 seconds.
4. **Boomi process:** loads settings, validates in Groovy, wraps the lead in an envelope with a shared key.
5. **Boomi to Apps Script:** an HTTP Client connector POSTs the envelope to the adapter.
6. **Apps Script to Sheet and Mail:** checks the key, drops a repeated lead ID, appends a row, emails owner and customer.
7. **Response back:** Boomi returns `created` or `duplicate`; the form shows a thank-you.

## Components
- **Pages Function (`functions/api/lead.js`):** validation, lead ID, forward to Boomi, optional fallback webhook.
- **Boomi process "LSD Lead Intake":** six shapes: listener, settings, Groovy validate, HTTP call, Groovy result check, response.
- **Apps Script adapter (`Code.gs`):** dedupe, sheet write, both emails.

## Technical concepts

### Web services and APIs
- **REST and SOAP:** REST exposes resources at URLs, uses standard methods, keeps calls stateless and usually sends JSON. SOAP sends an XML envelope to one endpoint under a WSDL contract. Here every hop is JSON over HTTP POST in an RPC style: the Boomi listener runs an Execute operation, and the adapter switches on an `action` field. No SOAP.
- **Status codes:** a number in each response that says how the call went: 2xx success, 4xx caller error, 5xx server error. The function returns 200, 400 for invalid input, or 502 when no destination got the lead. Boomi returns 500 on failure.

### API design and API management
- **Contract:** the agreed request shape: 13 fields in `boomi/profiles/lead.json`.
- **Versioning:** changing a contract without breaking callers. None here; the enterprise option is a version field or path, managed in API Management.
- **Validation:** checking input before acting on it. The function caps field lengths while cleaning and checks required fields, email and phone; the Groovy script repeats the checks and rejects overlong fields.
- **Gateway:** a front door adding keys, plans and rate limits. Here one route behind Basic auth; Boomi API Management is the enterprise option.

### Enterprise messaging and events
- **Sync vs async:** a synchronous caller waits for the result; an asynchronous one gets an immediate reply. This flow is synchronous; the enterprise option is a queue or event stream behind an immediate reply.
- **Delivery guarantees, ordering and dead-letter:** promises such as at-least-once or in-order delivery; a dead-letter queue holds failures. Here: one attempt plus an optional fallback webhook. A queue with dead-letter adds at-least-once delivery; a keyed stream keeps order.
- **Idempotency:** a repeated request has the same effect as one. Dedupe on lead ID makes a resend of the same ID safe. Each submission gets a new UUID; nothing retries.
- **Concurrency control:** keeping parallel calls from corrupting data. A script lock stops two concurrent calls from both passing the dedupe check.

### Integration architecture
- **iPaaS:** a hosted integration platform. Boomi is the hub between website and Google.
- **Runtime:** where processes execute: Boomi's Test cloud, Low Latency mode for fast listener calls.
- **Adapter:** code that translates one system's interface for another. One Apps Script web app does every Google action, so Boomi uses one connector seat and no OAuth client.
- **Mapping:** turning one data shape into another. Groovy builds the envelope instead of a Boomi Map shape with profiles, the usual enterprise approach.

### Data handling and quality
- **Deduplication:** one record per item. The adapter checks each lead ID against the sheet.
- **Formula injection guard:** blocking formulas in input. A cell starting with `=`, `+`, `-` or `@` is stored as text.
- **Master data:** the single trusted record of each customer. Here a sheet logs leads, no customer matching; enterprise option: a CRM or master data hub.

### Security
- **Secrets:** credentials kept out of code. Boomi credentials are Cloudflare environment secrets.
- **Authentication:** proving who is calling. The function sends Boomi Basic auth over TLS; Boomi sends the adapter a shared secret, without which it returns `unauthorized`.
- **OAuth and authorization:** OAuth issues scoped, expiring tokens; authorization decides what a caller may do. Boomi's listener login can only call the APIs on its component filter; the adapter has no authorization beyond the shared secret, and any caller with it may use the adapter, which runs as the sheet owner. Enterprise option: OAuth client credentials.
- **Data location:** leads pass through a US East Boomi cloud into a Google Sheet.
- **Known weakness:** the adapter key is a plain property; production should encrypt it.

### Reliability, testing and monitoring
- **Unit tests:** automated checks of one component. `npm test` runs 8 function checks; 4 point at a fake Boomi server.
- **Integration tests:** checks across systems. A valid lead returned `created` with a row and two emails; a repeat returned `duplicate`.
- **Monitoring and alerting:** watching runs and flagging failures. Here logs and Boomi Process Reporting, no alerts; enterprise option: failure alerts.

### AI and LLMs
- **Generative models:** models that produce text or images from prompts. No model runs in the lead flow; validation is rule-based. Gemini retouched 16 photos and made 5 concept renderings labelled as AI. An enterprise option is an LLM step that classifies leads.

## Design decisions and trade-offs
- **Function in front of Boomi:** keeps credentials off the browser. Cost: validation in two places.
- **Apps Script adapter over Boomi's Sheets and Mail connectors:** one seat, no OAuth. Cost: Google logic outside Boomi.
- **Synchronous, 60-second timeout:** no false success. Cost: Boomi calls took 3 to 72 seconds; the visitor waits up to 60, and a timeout can show "please call us" after the lead was stored.
- **Boomi for a small builder:** the plan calls it heavy and paid, proposed to showcase Boomi skills. Fallback: n8n or Workers.

## Limits and what is not built
- Next Phase: owner sign-off, real domain, owner's inbox as recipient.
- Non-production Boomi environment; demo emails go only to a test inbox.
- **Designed, not built:** "Job Won" and "Review Request" follow-on processes.

## Key numbers
- 44 photos became 7 project pages.
- 16 retouched photos, 5 AI concepts, 23 Gemini calls.
- 8 of 8 function tests pass.
- About 16 seconds end to end on the demo.

## Sources
- `lifesizedwellings-redo/README.md`, `PLAN.md` §1, §4, §5, `PROGRESS.md`, `DEPLOY.md`
- `lifesizedwellings-redo/functions/api/lead.js`, `scripts/test-lead.mjs` (run 2026-12-13: 8/8 PASS), `src/components/ContactForm.astro`
- `lifesizedwellings-redo/boomi/README.md`, `boomi/google-adapter/Code.gs`, `boomi/scripts/lead-validate.groovy`, `boomi/scripts/lead-response.groovy`, `boomi/profiles/lead.json`, `boomi/export/*.xml` (shape and operation types only)
- `lifesizedwellings-redo/assets/ai/COST-LOG.md`
- `portfolio/docs/inventory.md` section A and "Audit fixes (2026-12-09)"
- `portfolio/site/data/projects.js` entry `lifesized`
