# Claude Unattended Harness
Open-source template where a plain Python loop takes an approved spec to a tested pull request.

## What it is
After spec approval, `harness/loop.py` builds the project unattended. Scripts, not the model, decide when work is done.

## The business problem
Long agent sessions drift, wrap up early and grade their own work, so someone must watch or re-check every step.

## How it works, end to end
1. The `intake` skill writes `spec/requirements.json` with the user. Approval records its hash; a later change stops the run.
2. `preflight.sh` checks tools, secrets and git. A design session writes the design, milestones and project gate.
3. A plan session splits a milestone into tasks. The loop rejects it unless every check fails before the work.
4. A fresh work session does one task; the loop runs its check and the gates. A read-only verifier must end `VERDICT: PASS`.
5. The loop updates `ledger.jsonl`, commits and pushes; the first push opens a draft pull request.
6. When all milestones close, an audit session uses the product as a user would; gaps become fix milestones.
7. The loop adds `DELIVERY.md` and marks the pull request ready for the user to merge.

## Components
- **`harness/loop.py`:** the coordinator: `run`, `status`, `retry <id>`.
- **`checks/run_gates.sh`:** scope, progress, protected-file and project checks.

## Technical concepts
### Web services and APIs
- **Status codes:** 408, 409, 5xx, "overloaded" or `ECONNRESET` retry; 429 or "usage limit" waits; 401 or 403 stops for sign-in.

### Enterprise messaging and events
- **Retries:** provider errors retry after 30, 120, 300 and 900 seconds and never count as attempts.
- **Dead-letter equivalent:** after 3 failed attempts, an item becomes `blocked` with one question and a recommended answer; other work finishes.
- **Idempotency:** a run stopped by its budget and resumed in a new clone repeats no finished step (self-test).

### Integration architecture
- **Orchestration:** one script runs every session, check and push: same rules every time; the coordinator itself uses no model.

### Data handling and quality
- **Validation:** `spec.py check` requires EARS sentences and rejects untestable words such as "fast".

### Security
- **Authorization:** run sessions are denied `git push`, `gh`, `ssh`, reads of `.env` and credential folders, and `sudo` by default.
- **Guard hook:** blocks risky deletes, printing `.env`, history rewrites and leaving the run branch; a tripwire, not a wall.
- **Secrets:** a proxy-added network secret or git-ignored `.env`.

### Reliability, testing and monitoring
- **Watchdog and budgets:** steps are killed at their time limit; runs stop at 400 steps, 24 hours or 5 steps without progress.
- **Self-test and monitoring:** the real loop against a fake model, run by CI on each push. `status` shows state; stops go to a file.

### AI and LLMs
- **Models:** Opus for design, plan, work and audit; Sonnet for verify.
- **Structured output:** JSON from the CLI; from the model's text, the loop acts only on `VERDICT:`, `GAP:`, `QUESTION:` and `RECOMMENDED:` lines.

## Design decisions and trade-offs
- **Fresh session per step, separate verifier:** avoids context decay and self-grading; each task costs at least two sessions.

## Limits and what is not built
- A requirement is only as good as its check. Unobservable behaviour moves to `human_gates`.
- Cloud runs work in 1-hour parts. The run does not deploy, spend money, message people or merge.

## Key numbers
- 3 attempts per task; 3 planning rounds per milestone; 3 audits per run; up to 25 tasks per round.

## Sources
- /home/claude/jcallahanp/claude-unattended-harness: README.md, ARCHITECTURE.md, SECURITY.md, CLAUDE.md, harness/loop.py, harness/spec.py, harness/guard.sh, harness/run-settings.json, harness/mcp.json, harness/preflight.sh, harness/prompts/verify.md, harness/prompts/audit.md, harness/tests/selftest.sh, checks/*.sh, .github/workflows/gates.yml
- /home/claude/portfolio/docs/inventory.md section C (and "Audit fixes" line on `MAX_ATTEMPTS`)
- /home/claude/portfolio/site/data/projects.js entry id "harness"
