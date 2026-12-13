# Call-to-Spec
A pipeline, run through Boomi, that turns a recorded discovery call into a requirements spec checked by code against the call.

## What it is
A recorded call is transcribed, and Claude fills a fixed JSON requirements record. Code then checks that every requirement quotes words said on the cited line, by the cited speaker. Approval opens a GitHub pull request with de-identified build instructions. Open source (MIT), alpha, tested on staged, fictional calls only.

## The business problem
After discovery calls, specs get written from memory. Numbers drift, gaps surface late, and sources get lost. An AI summary can invent a number, miss what nobody asked, hide contradictions and start over each call, with no approval step.

## How it works, end to end
1. **Twilio to Worker:** a call is recorded on two channels, one per speaker. Twilio's webhook reaches the Cloudflare Worker, which verifies the signature and answers 204.
2. **Worker to Boomi:** the Worker sends call ID, recording ID, duration and channels as JSON to the CTS Call Ingest listener, with Basic auth.
3. **Boomi to Worker:** Boomi validates the IDs and POSTs them to `/v1/calls/ingest` with a Bearer token.
4. **Worker to Twilio and Deepgram:** the Worker downloads the audio, Deepgram transcribes each channel, and the audio is deleted.
5. **Worker to Claude:** Claude extracts the record against a JSON Schema. Code checks it; failures go back once; a second failure flags human review.
6. **Worker to Boomi:** the Worker stores the spec privately and returns `passed`, counts and a signed review link. Boomi branches on `passed` and logs it.
7. **Reviewer to Worker to Boomi:** Approve posts to the Worker, which sends `{event: "approved", review_id}` to the CTS Build Kickoff listener with Basic auth.
8. **Boomi to GitHub:** Boomi POSTs the review ID to `/v1/github/pr`; the Worker opens a pull request with `BUILD-INSTRUCTIONS.md` in a private repo.
9. **GitHub Action:** Claude Code adds `BUILD-PLAN.md` (Boomi process design and test plan). Nothing deploys.

## Components
- **Twilio, Deepgram, Claude:** recording, transcription, extraction.
- **Cloudflare Worker:** webhooks, ingest, private storage, review pages, pull requests.
- **Boomi:** two processes, one HTTP Client connection, two listeners, two HTTP operations, one secret property.
- **Engine:** shared TypeScript core; a Python reference matches it.

## Technical concepts

### Web services and APIs
- **REST:** resources at URLs, standard HTTP methods, stateless, usually JSON; SOAP instead wraps calls in strict XML envelopes. Worker–Boomi hops and most API calls are JSON POSTs; Twilio webhooks are form-encoded POSTs; the recording download is a GET; Deepgram receives raw audio. No SOAP or OData.
- **Status codes:** numbers that report a request's outcome. Errors return `{"error": ...}` with codes such as 400, 401, 403, 409, 429 or 502.
- **Webhooks:** a system calls a URL when an event happens. Twilio calls the Worker this way.

### API design and API management
- **Contract:** an agreed request and response shape. The record follows a published JSON Schema that rejects extra fields.
- **Versioning:** a version label lets a contract change safely. API routes sit under `/v1/`.
- **Validation:** rejecting bad input early. Boomi's Groovy step rejects malformed IDs.
- **API management:** a gateway with keys, plans and rate limits. None here; enterprise scale would add one.

### Enterprise messaging and events
- **Sync vs async:** synchronous senders wait for the answer; asynchronous ones do not. Twilio gets 204 at once; Boomi waits on ingest, with a 5-minute timeout.
- **Retries:** trying a failure again. Each Boomi process retries its whole Try branch once, then ends in ERROR.
- **Idempotency:** a repeat has the effect of one. Only the build request is idempotent: it returns the existing pull request. A repeated ingest reuses the transcript but extracts again into a new review.
- **Dead-letter queue:** a holding place for messages that keep failing. None here; enterprise scale would add a queue with one.

### Integration architecture
- **iPaaS:** a hosted platform that connects systems through connectors and runtimes. Boomi runs both processes on a Boomi-hosted cloud runtime.
- **Hub-and-spoke:** one central system talks to all others. The Worker is the hub for Twilio, Deepgram, Claude and GitHub, with one point-to-point link to Boomi (one licence).
- **Orchestration:** one system directs steps across others. Boomi's shapes run Listener, Try/Catch, Groovy, HTTP connector, Decision, Notify; `import.py` creates the 8 components through the Platform API; its deploy option: untested.

### Data handling and quality
- **Schema validation:** checking data against a formal shape. It runs first; failure skips other checks.
- **Evidence check:** matching data to its source. Each normalized quote must sit on the cited speaker's line and timestamp.
- **Completeness:** nothing required missing. Every "must" has acceptance criteria; every topic not fully covered has an open question.
- **Data minimization:** moving only what is needed. Boomi sees only IDs and a summary.

### Security
- **Signatures:** an HMAC proves who sent a message, unchanged. Twilio webhooks use HMAC-SHA1; review links are HMAC-SHA256 signed and expire in 14 days.
- **Tokens:** header secrets that prove identity. Boomi holds the Worker's Bearer secret as an encrypted environment extension.
- **De-identification:** removing what identifies people. Before GitHub, names, phone numbers and call timestamps are replaced; text repeating 6+ transcript words is reworded or masked; a final gate fails closed.
- **TLS:** encryption in transit. Every hop uses HTTPS; no security audit.

### Reliability, testing and monitoring
- **Retry layers:** recovery at two levels. The model retries once with the failure list; Boomi retries the whole Try branch once.
- **Automated tests:** code that checks code. Engine, API, Python and Boomi pack tests run in CI.
- **Monitoring:** watching runs. Boomi Process Reporting shows COMPLETE or ERROR.

### AI and LLMs
- **Structured output:** forcing a reply into a JSON shape. The reply is constrained to the schema; code still validates it and handles refusals, truncation and invalid JSON.
- **Guardrail:** a control outside the model. The model writes; code checks.
- **Agent:** a model acting with tools. The build-plan Action gets file tools, no credentials.

## Design decisions and trade-offs
- **Code checks, not self-review:** code proves a quote exists. Cost: not its meaning.
- **One retry:** then a person looks. Cost: some runs end in review.
- **Boomi talks only to the Worker:** one licence, no call content in Boomi. Cost: an extra hop.
- **Instructions only in GitHub:** no customer data in repos. Cost: the gate can block a build.

## Limits and what is not built
- Alpha; three staged, fictional calls; English only.
- Build step writes a plan only; no Boomi build is generated.
- No queue, dead-letter or public hosted API.

## Key numbers
- 47 s: staged call through CTS Call Ingest.
- 18 s approval to pull request (portfolio); the Boomi guide records 21 s.
- About 2.5 minutes to the build plan.
- 8 Boomi components, 1 connection licence.

## Sources
- /home/claude/jcallahanp/call-to-spec: README.md, SECURITY.md, CHANGELOG.md, docs/architecture.md, docs/boomi.md, docs/calls.md, docs/checks.md, docs/api.md, docs/models.md, docs/schema.md, docs/examples/build-plan.yml
- call-to-spec source: api/src/worker.ts, api/src/calls.ts, api/src/store.ts, api/src/build.ts, api/src/github.ts, api/wrangler.toml, engine/src/extract.ts, engine/src/pipeline.ts, prompts/extract.md
- call-to-spec Boomi pack: boomi/README.md, boomi/manifest.json, boomi/components/01-cts-gateway.xml, 05-cts-call-ingest.xml, 08-cts-build-kickoff.xml, boomi/test_pack.py
- call-to-spec tests and CI: .github/workflows/ci.yml, engine/test, api/test, python/tests
- /home/claude/portfolio/docs/inventory.md section E
- /home/claude/portfolio/docs/call-to-spec-design.md
- /home/claude/portfolio/site/data/projects.js entry "call-to-spec"
