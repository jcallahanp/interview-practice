# Project page spec (one page per portfolio project)

Purpose: John prints each page and studies it until he can explain the project in depth in a Boomi Presales SE interview. The page must hold everything he needs.

## Length (revised 2026-12-13, John: "more concise")
One printed page per project: about 550 to 650 words, excluding Sources. West POV only: up to two printed pages (about 1,100 words).
Check: `python3 build_project_pages.py` and confirm the page count per project.

## Writing rules
- Plain, short sentences. Active voice. One idea per sentence.
- Never use the words "simply", "just" or "easy".
- Facts only from the listed sources (repo files, portfolio inventory, portfolio data). Never invent a number, component, tool or result. If a source does not say it, leave it out.
- You may explain general concepts (what REST is, what a dead-letter topic is) in your own words. Keep each explanation to one or two sentences, then say how THIS project uses it.
- Mark simulated content, stand-in systems and unbuilt parts clearly.
- Never include secrets, keys, tokens, account or component IDs, hostnames of private systems, email addresses, phone numbers, or client owners' names.
- Write "the project" or describe the system. Do not write "I" or "John".

## File format (strict; a script turns it into the PDF)
Only these elements:
- `# Title` once, first line.
- One plain line after the title: a one-sentence description.
- `## Section` headings, in the order below.
- `### Subheading` only inside "Technical concepts".
- `- ` bullets. Start a bullet with `**Term:**` when it defines or names something.
- `1. ` numbered lines only for the end-to-end flow.
- Plain paragraphs.
- `**bold**` and `` `code` `` inline. Nothing else: no tables, no links, no images, no nested bullets.

## Sections, in this order
1. `## What it is` (2 to 4 sentences)
2. `## The business problem` (who has the problem, what it costs them, why the old way fails)
3. `## How it works, end to end` (numbered steps, one per hop, naming each system and what crosses the hop)
4. `## Components` (bullets: each part and its job)
4b. `## Components` may be left out when the flow already names every part.
5. `## Technical concepts` with only the `###` subheadings below that the project actually uses, in this order. For each concept, one plain-words clause, then how this project uses it. Never add a concept the project does not use: no "not used" bullets, no enterprise-scale alternatives.
   - `### Web services and APIs` (REST/HTTP, methods, status codes, JSON/XML, request and response, webhooks, SOAP or OData where present)
   - `### API design and API management` (contracts, versioning, validation, gateways, keys, plans, rate limits, developer access)
   - `### Enterprise messaging and events` (sync vs async, queues, topics, retries, dead-letter, idempotency, delivery guarantees, ordering)
   - `### Integration architecture` (iPaaS, point-to-point vs hub, connectors, runtimes, mapping and transformation, adapters, orchestration)
   - `### Data handling and quality` (validation, deduplication, master data, schemas, storage)
   - `### Security` (authentication, authorization, OAuth, secrets, TLS, data location)
   - `### Reliability, testing and monitoring`
   - `### AI and LLMs` (models, prompts, structured output, evals, agents, guardrails)
6. `## Design decisions and trade-offs` (bullets: the decision, why, what it costs)
7. `## Limits and what is not built`
8. `## Key numbers` (bullets; only numbers from the sources)
9. `## Sources` (bullets: repo paths and portfolio file sections you used; not printed)
