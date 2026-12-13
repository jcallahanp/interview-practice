# Noble Custom Coatings
A replacement website for a custom paint shop, with a guided quote form whose submissions run through Boomi into a job sheet, a photo folder and two emails.

## What it is
The client is a custom paint shop for motorcycles and vehicles in Wilmington, NC. The project built a replacement for its template site: an Astro and Tailwind static site of about 30 pages, now a pre-launch preview while the domain is still on Wix. Its guided quote form accepts up to 5 photos and runs each submission through a Cloudflare Pages Function and Boomi into Google Drive, Sheets and email.

## The business problem
The old site was a Wix template still titled "HOME | My Site", with blurry sections, tiny thumbnails and no project stories. Its contact form asked for no job type, took no photos and sent no follow-up. Quote requests arrived without the job type and photos the shop needs to price the job.

## How it works, end to end
1. **Browser to Pages Function:** the customer picks a job type, describes the work and attaches up to 5 photos. The form sends multipart form data.
2. **Pages Function checks:** the function rejects spam with a honeypot field and a minimum fill time, validates the fields, and encodes the photos as base64.
3. **Pages Function to Boomi:** the function sends JSON in a versioned contract (v1.0) to a Boomi API Service listener over HTTP.
4. **Boomi validate step:** Boomi checks the payload. Bad payloads are rejected; good ones continue.
5. **Boomi to Google adapter:** Boomi makes one HTTP call to a small Google Apps Script adapter.
6. **Adapter to Google:** the adapter skips duplicate submission IDs, files the photos in a Drive folder, adds a Sheet row with Status = New, and sends a shop alert and a customer auto-reply.
7. **Response:** the result returns to the function and the browser. If Boomi takes over 20 seconds, the function returns "accepted" and Boomi keeps going.

## Components
- **Astro site:** about 30 pages: portfolio with case pages, before/after slider, finishes, about, quote form.
- **Pages Function (TypeScript):** the server-side gate: spam checks, validation, photo encoding, the call to Boomi.
- **JSON contract v1.0:** the agreed shape of a quote, with a version number.
- **Boomi API Service listener:** the REST entry point into Boomi.
- **Google Apps Script adapter:** one HTTP endpoint that writes to Drive, Sheets and email.

## Technical concepts

### Web services and APIs
- **REST:** an API style built on resources at URLs, standard HTTP methods (GET, POST, PUT, DELETE) and stateless requests, usually carrying JSON. SOAP instead wraps XML in envelopes, sends everything to one endpoint and defines the contract in a WSDL. Here the function sends JSON to the Boomi listener over HTTP, and Boomi calls the adapter over HTTP.
- **Multipart vs JSON:** multipart carries browser file uploads. The function converts it to one JSON body, photos as base64.

### API design and API management
- **Contract and versioning:** a contract fixes field names and types; a version number names which shape a message follows. This contract is v1.0.
- **Two validation layers:** the function before sending, Boomi on receipt.
- **Gateway and rate limits:** the function calls the Boomi listener directly over synchronous HTTP, with no gateway. At enterprise scale, an API gateway would add keys, plans and rate limits.

### Enterprise messaging and events
- **Sync with an async fallback:** the browser waits for an answer. After 20 seconds the function answers "accepted" and Boomi finishes in the background.
- **Idempotency:** handling a message twice has the same effect as once. The adapter dedupes on submission ID.
- **Queues and dead-letter:** direct synchronous HTTP to the Boomi listener, no queue. At enterprise scale, a queue would hold submissions and park failures for replay.

### Integration architecture
- **iPaaS:** a hosted integration platform. Boomi is the hub between website and Google.
- **Adapter pattern:** one small service translates between two systems. One HTTP connector replaces three Google connectors.

### Data handling and quality
- **Deduplication:** on submission ID, in the adapter.
- **Storage:** photos go to a Drive folder; each job becomes one Sheet row with Status = New.

### Security
- **Spam control:** a honeypot field and a minimum fill time filter simple bots before Boomi is called.
- **No OAuth client in Boomi:** the adapter keeps any Google OAuth client and app password out of Boomi.
- **Server-side credentials:** the shared recipe keeps Boomi credentials in the function, not the browser, and uses HTTP Basic auth to the listener (sister-project notes).

### Reliability, testing and monitoring
- **End-to-end test:** verified from the preview site: job row, photo folder, both emails.
- **Latency:** Boomi's test cloud took 3 to 33 seconds per call. The function returns "accepted" after 20 seconds.
- **Monitoring:** each run shows in Boomi process reporting.
- **Site QA:** no broken links; Lighthouse mobile accessibility and best practices 100.

### AI and LLMs
- **Not used:** the flow is rule-based validation and routing. At enterprise scale, a model could classify job type or read photos; not built.

## Design decisions and trade-offs
- **Apps Script adapter instead of Google connectors:** one HTTP connector, no OAuth client in Boomi. Cost: a custom script to maintain outside Boomi.
- **Versioned JSON contract (v1.0):** one agreed shape between the website and Boomi. Cost: a breaking change needs a new version that both sides agree on.
- **Multipart photos converted to base64 in JSON:** one JSON body carries the whole quote. Cost: base64 makes the photos about a third larger than the raw files.
- **20-second "accepted" fallback:** the visitor is not left waiting. Cost: "accepted" is not a final confirmation.
- **Dedupe on submission ID:** duplicate deliveries of the same submission ID are dropped. Cost: the submission ID must be unique and stable.

## Limits and what is not built
- The project's GitHub repo is private and holds only a README; the code is not in it.
- Flow 1 of 5 is built. The others, including appointment confirmation, status updates and review requests, are designed only.
- The site is a pre-launch preview. Next Phase: move the real domain, still on Wix, to the new site.
- The preview form is live: a submission creates a real row and emails.
- No queue, gateway, rate limiting or dead-letter handling.

## Key numbers
- Up to 5 photos per quote.
- About 30 pages.
- Contract version 1.0.
- 20-second threshold before the function returns "accepted".
- Boomi test-cloud latency: 3 to 33 seconds.
- 1 of 5 flows built.
- 1 HTTP connector instead of 3 Google connectors.
- Lighthouse mobile: accessibility 100, best practices 100.

## Sources
- /home/claude/portfolio/docs/inventory.md section B (Client, Problem, Built, Quote flow, Why the adapter, Scope honesty, QA, Stack, Form detail, live-form note). DO NOT PUBLISH list honored.
- /home/claude/portfolio/site/data/projects.js entry id "noble" (story, problem, how, integrations, outcome, diagram steps, cue).
- /home/claude/lifesizedwellings-redo/boomi/README.md: used only for the shared recipe (server-side credentials, Basic auth on the listener). That README states it copied the Noble recipe and that the listener login is shared with Noble, so the pattern clearly matches. Marked "sister-project notes" on the page.
- github.com/jcallahanp/noble-customs-website-redo: private; holds only README.md (verified by clone and GitHub API); supports the Limits bullet.
