# Noble Custom Coatings
A paint shop's replacement site, whose quote form runs through Boomi to a job sheet, photo folder and two emails.

## What it is
The client is a custom paint shop for motorcycles and vehicles in Wilmington, NC. The project built an Astro and Tailwind static site of about 30 pages to replace its template site.

## The business problem
The old Wix template was still titled "HOME | My Site", with blurry sections, tiny thumbnails and no project stories. Its contact form asked for no job type, took no photos and sent no follow-up, so quotes arrived without what the shop needs to price the job.

## How it works, end to end
1. **Browser to Pages Function:** job type, description and up to 5 photos, sent as multipart form data.
2. **Function checks:** a honeypot and a minimum fill time reject spam; fields are validated; photos are encoded as base64.
3. **Function to Boomi:** JSON (contract v1.0) over HTTP to a Boomi API Service listener. Boomi rejects bad payloads.
4. **Boomi to adapter:** one HTTP call to a small Google Apps Script adapter.
5. **Adapter to Google:** skips duplicate IDs, files photos in Drive, adds a Sheet row (Status = New), emails shop and customer.
6. **Response:** returns to the browser. If Boomi takes over 20 seconds, the function returns "accepted" and Boomi keeps going.

## Components
- **Astro site:** portfolio with case pages, before/after slider, finishes, about, quote form.
- **Pages Function (TypeScript):** the server-side gate in front of Boomi.
- **Boomi listener and Apps Script adapter:** REST entry into Boomi; one HTTP endpoint writing to Drive, Sheets and email.

## Technical concepts

### Web services and APIs
- **REST:** resource URLs, HTTP methods, stateless requests, usually JSON. The function turns multipart uploads into JSON.

### API design and API management
- **Versioned contract:** fixes field names and types; v1.0 names the shape. A breaking change needs a new, agreed version.

### Enterprise messaging and events
- **Sync with an async fallback:** the browser waits for an answer; after 20 seconds Boomi finishes in the background.
- **Idempotency:** repeats have no extra effect. The adapter dedupes on submission ID, which must be unique and stable.

### Integration architecture
- **iPaaS:** a hosted integration platform; Boomi is the hub. One HTTP connector to the adapter replaces three Google connectors.

### Security
- **Credentials:** the adapter keeps any Google OAuth client and app password out of Boomi. The shared recipe keeps Boomi credentials in the function, not the browser, with HTTP Basic auth to the listener (sister-project notes).

### Reliability, testing and monitoring
- **Testing:** verified from the preview site (job row, photos, both emails); no broken links. Runs show in Boomi process reporting.

## Design decisions and trade-offs
- **Apps Script adapter:** no OAuth client in Boomi. Cost: a custom script to maintain outside Boomi.
- **Base64 photos in JSON:** one body carries the whole quote. Cost: photos become about a third larger.
- **20-second "accepted" fallback:** the visitor is not left waiting. Cost: "accepted" is not a final confirmation.

## Limits and what is not built
- The private GitHub repo holds only a README, not the code. Flow 1 of 5 is built; the others, including appointment confirmation, status updates and review requests, are designed only.
- The site is a pre-launch preview with a live form: a submission creates a real row and emails. Next Phase: move the domain off Wix.

## Key numbers
- Up to 5 photos; about 30 pages; 1 of 5 flows built; 1 HTTP connector instead of 3 Google connectors; 20-second threshold; Boomi test-cloud latency 3 to 33 seconds; Lighthouse mobile accessibility and best practices 100.

## Sources
- /home/claude/portfolio/docs/inventory.md section B (Client, Problem, Built, Quote flow, Why the adapter, Scope honesty, QA, Stack, Form detail, live-form note). DO NOT PUBLISH list honored.
- /home/claude/portfolio/site/data/projects.js entry id "noble" (story, problem, how, integrations, outcome, diagram steps, cue).
- /home/claude/lifesizedwellings-redo/boomi/README.md: used only for the shared recipe (server-side credentials, Basic auth on the listener). That README states it copied the Noble recipe and that the listener login is shared with Noble, so the pattern clearly matches. Marked "sister-project notes" on the page.
- github.com/jcallahanp/noble-customs-website-redo: private; holds only README.md (verified by clone and GitHub API); supports the Limits bullet.
