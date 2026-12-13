# Lifesize Dwellings: Website and Boomi Lead Intake
A new website for a small design-build crew, with a lead form that runs through a Boomi intake process.

## What it is
A static Astro site on Cloudflare Pages for a design-build crew near Lake Lure, NC. Its contact form feeds a Boomi process that logs each lead and sends two emails. The site is a pre-launch preview awaiting owner sign-off.

## The business problem
The old site was one static page: low-resolution photos, no project pages, no SEO basics, and a JotForm iframe that threw errors. Leads had no follow-up.

## How it works, end to end
1. **Browser to Pages Function:** JSON over HTTPS to `/api/lead`; drops honeypot spam, validates, stamps a UUID lead ID.
2. **Pages Function to Boomi:** POSTs the lead to a Boomi listener with Basic auth, waiting up to 60 seconds.
3. **Boomi to Apps Script:** Groovy validates and wraps the lead with a shared key; an HTTP Client connector POSTs it.
4. **Apps Script to Sheet and Mail:** checks the key, drops a repeated lead ID, appends a row, emails owner and customer. Boomi returns `created` or `duplicate`; the form shows a thank-you.

## Components
- Pages Function `functions/api/lead.js` (optional fallback webhook); Boomi process "LSD Lead Intake" (six shapes); Apps Script adapter `Code.gs`.

## Technical concepts

### Web services and APIs
- **REST-style JSON over HTTP:** REST exposes resources at URLs with standard methods and stateless calls. Here every hop is JSON over HTTP POST in an RPC style; the adapter switches on an `action` field.
- **Status codes:** the function returns 200, 400 for invalid input, or 502 when no destination got the lead.

### API design and API management
- **Contract and validation:** 13 fields. The function caps lengths, checks required fields, email and phone; Groovy repeats them.

### Enterprise messaging and events
- **Idempotency:** dedupe on lead ID makes resending the same ID safe; each submission gets a new UUID. A script lock stops two concurrent calls from both passing the dedupe check.

### Integration architecture
- **iPaaS:** a hosted integration platform. Boomi is the hub between website and Google, on its Test cloud in Low Latency mode.
- **Adapter:** code that translates one system's interface for another. One Apps Script web app does every Google action, so Boomi uses one connector seat and no OAuth client. Cost: Google logic sits outside Boomi.
- **Mapping:** turning one data shape into another. Groovy builds the envelope instead of a Boomi Map shape with profiles.

### Security
- **Authentication:** Basic auth over TLS to Boomi, from Cloudflare secrets; a shared secret to the adapter. Any caller with that secret may use the adapter; the key is a plain property (known weakness).

### Reliability, testing and monitoring
- **Testing:** `npm test` runs 8 function checks, 4 against a fake Boomi. Monitoring: logs, Boomi Process Reporting, no alerts.

## Design decisions and trade-offs
- **Function in front of Boomi:** keeps credentials off the browser. Cost: validation in two places.
- **Synchronous, one attempt, 60-second timeout:** no false success. Cost: Boomi calls took 3 to 72 seconds; a timeout can show "please call us" after the lead was stored.
- **Boomi for a small builder:** proposed to showcase Boomi skills; the plan calls it heavy and paid.

## Limits and what is not built
- **Next Phase:** owner sign-off, real domain, owner's inbox as recipient. Demo emails go only to a test inbox.
- **Designed, not built:** follow-on processes.

## Key numbers
- 44 photos became 7 project pages; 8 of 8 function tests pass; about 16 seconds end to end on the demo.

## Sources
- `lifesizedwellings-redo/README.md`, `PLAN.md` §1, §4, §5, `PROGRESS.md`, `DEPLOY.md`
- `lifesizedwellings-redo/functions/api/lead.js`, `scripts/test-lead.mjs` (run 2026-12-13: 8/8 PASS), `src/components/ContactForm.astro`
- `lifesizedwellings-redo/boomi/README.md`, `boomi/google-adapter/Code.gs`, `boomi/scripts/lead-validate.groovy`, `boomi/scripts/lead-response.groovy`, `boomi/profiles/lead.json`, `boomi/export/*.xml` (shape and operation types only)
- `lifesizedwellings-redo/assets/ai/COST-LOG.md`
- `portfolio/docs/inventory.md` section A and "Audit fixes (2026-12-09)"
- `portfolio/site/data/projects.js` entry `lifesized`
