# Portfolio claims that differ from the code (found during fact-checks, 2026-12-13)

The study pages follow the code. Fix the portfolio, or be ready to explain the difference.

| Project | Portfolio says | Code / build files say |
|---|---|---|
| Call-to-Spec | "Boomi runs the pipeline: transcript, requirements, then a check" | Boomi orchestrates (validates IDs, calls the Worker, branches, logs); the Cloudflare Worker does transcription, extraction and checks |
| Call-to-Spec | Same call, three runs, same requirements | README Limitations: results vary a little between runs |
| Call-to-Spec | Approval to PR in 18 s | docs/boomi.md: 21 s run, "about 20 s" |
| West POV | 7 of 7 fault cases | A selection; last order-flow re-run scored 17 of 18 (cold-start 502, envelope still committed) |
| West POV | inventory "57/57 checks" | Not reproducible from graded runs (18 + 7 + 9 + 3 = 37; agent 4 of 5) |
| West POV | Post Events to SAP: "5 retries with back-off" | 1 immediate retry, then requeue up to 5 attempts about 2 minutes apart; no growing back-off |
| West POV | Gateway "no key, unknown key or wrong plan refused (7 of 7)" | 3 refusal checks, all 403; 7 of 7 is the whole gateway run |
| Open Health | "Every log tool takes an entry ID, so a retried call never adds a duplicate" | entry_id is optional and created by the server; reuse it only to retry |
| Open Health | Single `/ingest` endpoint | `/ingest/apple-health` and `/ingest/health-connect` |
| Harness | "A self-test runs the gates in about 35 seconds" | Self-test and gates are separate CI steps; README says about 40 s, CI 32–37 s |
