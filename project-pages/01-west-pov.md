# Boomi Presales Build: West POV

A MES-to-SAP proof of value in Boomi on stand-in systems, inside a presales cycle for one real account.

## What it is
A presales cycle for West Pharmaceutical, run with five GTM tools, ending in a Boomi proof of value (POV). The buyer and call are **simulated**; the plant MES and SAP S/4HANA are **stand-ins** with fictional data on a Cloudflare Worker.

## The business problem
West is rolling out SAP S/4HANA site by site (public job posts). In the simulated call, the buyer said each new site rebuilds point-to-point interfaces; late material master updates hold up batch release; app-to-app work runs on SAP PI/PO, custom code and flat files; Quality requires an audit trail of every data change. Her metric: data migration effort per site from about 12 weeks to 6. SAP PI/PO mainstream maintenance ends December 2027.

## How it works, end to end
Presales: the Account Scorer screened 50 accounts; West tied for the top score. A 15-minute simulated call covered all 8 MEDDPICC elements. The Call Analyst wrote 7 POV success criteria and a mutual plan. Build:

1. The MES sends 1 to 500 order confirmations and goods movements as one envelope over HTTPS, with its gateway key.
2. The gateway checks key, plan and rate limit, then forwards to the Plant Events API.
3. The API checks business rules, publishes one message to an EU-region Event Streams topic, sends an Atom Queue kick, then answers 202. If queueing fails, the MES gets 503 and resends.
4. Post Events to SAP consumes it and checks the envelope ID in the audit store; an already closed envelope makes no SAP call.
5. The audit writer records `pending`, an OData-style `$batch` call goes to the SAP stand-in, and the row commits with before and after values; a failed commit cancels the SAP change (`reversed`).
6. Every 5 minutes, Sync Material Master reads SAP change pointers, updates the Data Hub golden record and sends one mapped update per target per site.
7. The triage agent reads the Insight API through the gateway; its one write tool, a material resync, needs human approval.

## Components
- **Processes:** Plant Events API, Post Events to SAP (duplicate check, maps, retries), Sync Material Master (site list in an extension).
- **Sweeps:** two 5-minute processes; resolve stuck `pending` rows and mark open dead-lettered envelopes `failed`.
- **Shared sub-processes:** Write Audit Entry (`pending`, then `committed`, `reversed` or `failed`); Handle Error (dead letter first, then alert and audit `failed`).
- **Insight API, gateway and agent:** Insight API for audit changes, sync status, flow health and resync; Cloud API Management with two plans; an Agent Garden agent.

## Technical concepts
### Web services and APIs
- **REST:** resources at URLs, standard HTTP methods, stateless calls, usually JSON. The MES POSTs envelopes; the Insight API takes GETs and a resync POST.
- **OData:** an open standard for REST-style data APIs; SAP uses it for S/4HANA. The stand-in's `$batch` is one JSON envelope, not real multipart.

### API design and API management
- **API gateway:** checks callers before the backend; it fronts both APIs.
- **Plans and rate limits:** MES: 5 a second, 5,000 a day; agent: 2 a second, 1,000 a day. Excess gets 429.
- **Contract and versioning:** portal docs come from generated OpenAPI. Paths carry `v1`; releases are packaged versions.
- **Validation:** the Insight API allow-lists query values; injection gets 400.

### Enterprise messaging and events
- **Async and topics:** the API answers before SAP is touched; one topic message per envelope.
- **Dead letter:** failed messages go to a topic with the reason.
- **Retries:** a transient SAP error gets one immediate retry, then requeues, up to 5 attempts about 2 minutes apart, then Handle Error and dead letter.
- **At-least-once delivery:** unacknowledged messages are redelivered. Acknowledging on receipt leaves a crash window before the first audit row; acknowledge-later failed in testing.
- **Idempotency:** a repeat makes no second change. If the last status is `pending`, it posts again; if SAP already has it, the unique envelope ID returns 409 and the posting is read back.

### Integration architecture
- **iPaaS hub:** one cloud hub instead of point-to-point links. Site two needed 0 of 85 components changed.
- **Runtime:** the POV used a shared test cloud; production would put (Next Phase) a local runtime in each plant DMZ calling out on port 443 only, so no inbound firewall port opens.
- **Mapping:** events into SAP calls; golden records into one shape per site target.

### Data handling and quality
- **Golden record and MDM:** one trusted record per entity. Data Hub matches on material number, quarantining bad base units.
- **Audit store:** append-only; database triggers refuse updates and deletes.

### Security
- **Keys:** no key, unknown key and wrong plan each got 403; the gateway run passed 7 of 7. Production moves to OAuth (short-lived scoped tokens).
- **Secrets:** kept in encrypted extensions.
- **Data location:** Event Streams and audit store in the EU; runtime, Data Hub and agent in the US.

### Reliability, testing and monitoring
- **Harness runs:** order flow 18 of 18 (last re-run 17 of 18: cold-start 502, envelope committed), gateway 7 of 7, material sync 9 of 9 (re-graded), burst 3 of 3. Latency bar changed after run 4.
- **Fault injection:** a default-off switch gates hooks in the API and posting process: SAP 503, lost reply, failed commit, stop after `pending`, queue failure. Stand-in endpoints cause outages; bad data and resends are real inputs.
- **Monitoring:** counters, Process Reporting logs, flow health.

### AI and LLMs
- **Agent:** an LLM calling tools; here 3 read and 1 write tool.
- **Guardrails:** answer from tool data only, cite audit IDs.
- **Evals:** graded cases: 4 triage, 3 attack, 1 approval case; scripts plus a fresh `claude -p` judge. Attacks 3 of 3 refused; root cause 3 of 4.

## Design decisions and trade-offs
- **Envelope batching:** fits free quotas. Cost: duplicates caught per envelope, not event.
- **Audit with reversal:** meets the audit need on stand-ins. Cost: two audit writes per envelope.
- **Atom Queue kick:** the API had waited on posting and hit a 30-second edge timeout. Cost: a legacy Boomi feature; the listener adds its own start delay.
- **One Data Hub channel:** keeps a new site at zero new components. Cost: a down site gets no held queue and needs a resync.
- **Cloud runtime:** no plant hardware. Cost: shared start queue, data cap.

## Limits and what is not built
- Audit trail met on stand-ins only. Quality decides whether CSV applies; Process Reporting is not a GxP trail.
- No 30-day soak or full day at West's volume.
- The shared runtime login bypasses the gateway (production needs a private runtime); agent plant scope is set by instructions only.
- Real SAP and MES, EU tenancy and DPA: **Next Phase**.

## Key numbers
- Burst: 15,000 events, 0 lost, at least 1,409 a minute; 9 of 30 sends got a cold-start 502.
- End-to-end p95 67 to 123 seconds (136.9 in the burst); material sync 290 to 301 seconds; no targets set.

## Sources
- /home/claude/portfolio/site/data/boomi-pov.js
- /home/claude/portfolio/docs/inventory.md section F
- boomi-go-to-market-project: systems/F-boomi/HISTORY.md, systems/F-boomi/agent/config, systems/F-boomi/tests/s6_testset.json, systems/F-boomi/components (file list), systems/F-boomi/standins/src/index.ts (meta endpoints)
- boomi-go-to-market-project: DECISIONS.md (D43 to D53), PROGRESS.md
- boomi-go-to-market-project: work/build-plan/BUILD-SPEC.md, work/security/SECURITY.md, work/s2/PROGRESS.md (Atom Queue), work/s4/PROGRESS.md (single channel)
- boomi-go-to-market-project: runs/F-s2/2026-12-02-8 and -10, F-s3/2026-12-02-2, F-s4/2026-12-02-3, F-s5/2026-12-03-1, F-s6/2026-12-03-3 (checks.json)
