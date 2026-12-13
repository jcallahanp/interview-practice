# Boomi Presales Build: West POV

A MES-to-SAP proof of value built in Boomi against stand-in systems, inside a presales cycle for one real account.

## What it is
A presales cycle for West Pharmaceutical, run with five GTM tools and ending in a Boomi proof of value (POV). The buyer and call are **simulated**; the plant MES and SAP S/4HANA are **stand-ins** with fictional data on a Cloudflare Worker. The build posts plant events to SAP with an audit trail, syncs material data to each site, and adds an AI triage agent.

## The business problem
West is rolling out SAP S/4HANA site by site (public job posts). In the simulated call, each new site rebuilds point-to-point interfaces, and late material master updates hold up batch release. App-to-app work runs mostly on SAP PI/PO; its mainstream maintenance ends December 2027. The buyer's metric: data migration effort per site from about 12 weeks to 6. Quality requires an audit trail of every data change.

## How it works, end to end
Presales: the Account Scorer screened 50 accounts; West tied for the top score. The Account Researcher briefed from 20 public sources. The Call Simulator ran a 15-minute call covering all 8 MEDDPICC elements. The Call Analyst wrote 7 POV success criteria and a mutual plan. Build flow:

1. The MES sends 1 to 500 order confirmations and goods movements as one envelope over HTTPS to the API gateway, with its key.
2. The gateway checks key, plan and rate limit and forwards to the Plant Events API.
3. The API checks business rules, answers 202, and publishes the envelope as one message to an EU-region Event Streams topic. An Atom Queue kick starts posting.
4. Post Events to SAP consumes it and checks the envelope ID against the audit store; a resend makes no SAP call.
5. The audit writer records `pending`, one OData `$batch` goes to SAP, and the row commits with before and after values. A failed commit cancels the SAP change and marks the row `reversed`.
6. Every 5 minutes, Sync Material Master reads SAP change pointers, updates the Data Hub golden record and sends one mapped update per target per site.
7. The triage agent reads the Insight API through the gateway; its one write tool, a material resync, needs human approval.

## Components
- **Plant Events API:** API Service with business rules; 400 on a rule failure.
- **Post Events to SAP:** listener, duplicate check, maps, 5 retries with back-off.
- **Sync Material Master:** scheduled; the site list is an extension value.
- **Material golden record:** Data Hub model matched on material number.
- **Write Audit Entry (shared):** `pending` row, then `committed`, `reversed` or `failed`.
- **Handle Error (shared):** dead letter first, then alert and audit `failed`. Sweeps resolve stuck `pending` rows.
- **Insight API:** audit changes, sync status, flow health, resync.
- **API gateway:** Boomi Cloud API Management; two plans, one key per consumer.
- **Triage agent:** Agent Garden agent, four API tools.

## Technical concepts
### Web services and APIs
- **REST:** resources over HTTP with methods and status codes. The MES POSTs JSON; the Insight API answers GETs.
- **OData:** SAP's REST-based protocol. `$batch` carries many operations in one call; one per envelope here.

### API design and API management
- **Contract:** portal docs come from the runtime's generated OpenAPI. A profile root named `Root` broke it; a rename fixed it.
- **Versioning:** paths carry `v1`; releases are packaged component versions.
- **Plans:** MES 5 calls a second and 5,000 a day; agent 2 and 1,000. Excess gets 429.
- **Validation:** the Insight API allow-lists query values; injection gets 400.

### Enterprise messaging and events
- **Async:** the API answers before SAP is touched; the plant never waits on SAP.
- **Dead letter:** a topic holding failed messages with the reason.
- **Idempotency:** a repeat makes no second change. The envelope ID is the key; after a lost SAP reply, the retry's 409 is read back and committed once.
- **Acknowledge on receipt:** the message counts as delivered when read, not after commit; acknowledge-later failed in testing.

### Integration architecture
- **iPaaS hub:** one platform replaces point-to-point site interfaces; site two needed 0 of 85 components new or changed.
- **Runtime:** shared Boomi test cloud for the POV; in production, one per plant DMZ, outbound port 443 only.
- **Mapping:** maps reshape events for SAP and golden records for each site target.

### Data handling and quality
- **Master data:** one golden record per material. Base unit is a fixed list, so a bad unit is quarantined before any site.
- **Audit store:** append-only; database triggers refuse updates and deletes.

### Security
- **Gateway:** HTTPS only; no key, unknown key or wrong plan refused (7 of 7).
- **Secrets:** encrypted extensions; repository scan 0 real findings.
- **Data location:** Event Streams and audit store in the EU; runtime, Data Hub and agent in the US.

### Reliability, testing and monitoring
- **Harness:** bars set before each run. Order flow 18 of 18, gateway 7 of 7, material sync 9 of 9, burst 3 of 3.
- **Fault injection:** gated by a default-off switch: SAP host down, lost reply, stuck pending, resend, site down, bad master data.
- **Monitoring:** flow counters, Process Reporting logs, a flow-health endpoint.

### AI and LLMs
- **Agent:** an LLM calling tools toward a goal; here 3 read and 1 write tool via the gateway.
- **Guardrails:** answer only from tool data, quote fields verbatim, cite audit IDs; approval on the write.
- **Evals:** 4 triage, 3 attack, 1 approval case; scripts plus a fresh `claude -p` judge. Attacks 3 of 3 refused; root cause 3 of 4.

## Design decisions and trade-offs
- **Envelope batching:** fits free quotas. Cost: duplicates caught per envelope, not event.
- **Audit with reversal:** meets the Quality need. Cost: two audit writes per envelope.
- **Atom Queue kick:** the API had waited on posting and hit a 30-second edge timeout. A Platform API trigger needed a token and the last free licence.
- **One Data Hub channel:** keeps a new site at zero new components.
- **Cloud runtime:** no plant hardware to start. Cost: a shared start queue and data cap.

## Limits and what is not built
- No 30-day soak or full day at West's volume.
- A crash before the first audit row needs an MES resend.
- The shared runtime login bypasses the gateway. Fix: private runtime and OAuth.
- 9 of 30 burst sends got a cold-start 502; all committed.
- Agent plant scope: instructions only.
- Real SAP and MES, EU tenancy and DPA: **Next Phase**.

## Key numbers
- 15,000 events, 0 lost; at least 1,409 a minute.
- End-to-end p95 67 to 123 seconds; 136.9 under the burst. Not graded: no target set.
- Material sync 290 to 301 seconds.

## Sources
- /home/claude/portfolio/site/data/boomi-pov.js
- /home/claude/portfolio/docs/inventory.md section F
- boomi-go-to-market-project: systems/F-boomi/HISTORY.md, systems/F-boomi/agent/config, systems/F-boomi/tests/s6_testset.json, systems/F-boomi/components (file list)
- boomi-go-to-market-project: DECISIONS.md (D43 to D53), PROGRESS.md
- boomi-go-to-market-project: work/build-plan/BUILD-SPEC.md, work/security/SECURITY.md
- boomi-go-to-market-project: runs/F-s2/2026-12-02-8, F-s3/2026-12-02-2, F-s4/2026-12-02-3, F-s5/2026-12-03-1, F-s6/2026-12-03-3 (checks.json)
