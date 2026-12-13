# Call-to-Spec
A Boomi-orchestrated pipeline that turns a recorded discovery call into a spec checked against the call.

## What it is
Claude fills a fixed JSON requirements record from a call transcript. Code checks each requirement's quote against the call. Approval opens a GitHub pull request with de-identified build instructions.

## The business problem
Specs written from memory drift on numbers and lose sources; an AI summary can invent a number and hide contradictions.

## How it works, end to end
1. **Twilio to Worker:** a form-encoded webhook for a two-channel recording; the Worker verifies the signature and answers 204.
2. **Worker to Boomi and back:** IDs go as JSON, with Basic auth, to the CTS Call Ingest listener; Groovy validates them; Boomi POSTs them to `/v1/calls/ingest` with a Bearer token.
3. **Worker to Twilio and Deepgram:** the audio is downloaded, transcribed per channel, then deleted.
4. **Worker to Claude:** extraction against a JSON Schema; failed checks go back once; a second failure flags human review.
5. **Worker to Boomi:** Boomi gets `passed`, counts and a signed review link, and branches on `passed`.
6. **Reviewer to Worker to Boomi:** Approve sends `{event: "approved", review_id}` to the CTS Build Kickoff listener.
7. **Boomi to GitHub:** via `/v1/github/pr`, the Worker opens a private-repo pull request with `BUILD-INSTRUCTIONS.md`; a GitHub Action runs Claude Code to add `BUILD-PLAN.md`. Nothing deploys.

## Technical concepts

### Web services and APIs
- **REST and webhooks:** REST exposes resources at URLs with standard HTTP methods and stateless calls; a webhook is a URL a system calls when an event happens. Worker–Boomi hops and most API calls are JSON POSTs; Twilio's webhooks are form-encoded POSTs.

### API design and API management
- **Contract and versioning:** the record follows a published JSON Schema that rejects extra fields; API routes sit under `/v1/`.

### Enterprise messaging and events
- **Sync, retries, idempotency:** Boomi waits on ingest (5-minute timeout); each Boomi process retries its whole Try branch once, then ends in ERROR. Only the build request is idempotent; it returns the existing pull request.

### Integration architecture
- **Hub-and-spoke:** one central system links to each other system. The Worker is the hub for Twilio, Deepgram, Claude and GitHub, with one point-to-point link to Boomi (two processes, two listeners, one HTTP Client connection). `import.py` creates the 8 components through the Platform API; its deploy option: untested.

### Data handling and quality
- **Checks:** schema first, then each normalized quote against the cited speaker's line and timestamp; every "must" needs acceptance criteria.

### Security
- **Signatures, TLS, secrets:** HMAC-signed webhooks; HMAC-signed review links expire in 14 days; HTTPS on every hop; the Bearer secret is an encrypted Boomi environment extension. No security audit.
- **De-identification:** names, phone numbers and call timestamps are replaced before GitHub; a final gate fails closed.

### Reliability, testing and monitoring
- **Tests and monitoring:** CI runs engine, API, Python and Boomi pack tests; Process Reporting shows COMPLETE or ERROR.

### AI and LLMs
- **Structured output and agent:** schema-constrained reply, validated by code; build-plan Action has file tools, no credentials.

## Design decisions and trade-offs
- **Code checks, one retry:** code proves a quote exists, not its meaning; after one retry a person looks. **Boomi talks only to the Worker:** one licence; Boomi sees only IDs and a summary. Cost: an extra hop.

## Limits and what is not built
- Alpha; three staged, fictional calls; English only. No Boomi build is generated.

## Key numbers
- 47 s staged call through ingest; 18 s approval to pull request (portfolio; Boomi guide: 21 s); about 2.5 minutes to build plan.

## Sources
- /home/claude/jcallahanp/call-to-spec: README.md, SECURITY.md, CHANGELOG.md, docs/architecture.md, docs/boomi.md, docs/calls.md, docs/checks.md, docs/api.md, docs/models.md, docs/schema.md, docs/examples/build-plan.yml
- call-to-spec source: api/src/worker.ts, api/src/calls.ts, api/src/store.ts, api/src/build.ts, api/src/github.ts, api/wrangler.toml, engine/src/extract.ts, engine/src/pipeline.ts, prompts/extract.md
- call-to-spec Boomi pack: boomi/README.md, boomi/manifest.json, boomi/components/01-cts-gateway.xml, 05-cts-call-ingest.xml, 08-cts-build-kickoff.xml, boomi/test_pack.py
- call-to-spec tests and CI: .github/workflows/ci.yml, engine/test, api/test, python/tests
- /home/claude/portfolio/docs/inventory.md section E
- /home/claude/portfolio/docs/call-to-spec-design.md
- /home/claude/portfolio/site/data/projects.js entry "call-to-spec"
