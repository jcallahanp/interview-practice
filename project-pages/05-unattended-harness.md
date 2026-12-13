# Claude Unattended Harness
Open-source template where a plain Python loop takes an approved spec to a tested pull request through fresh Claude Code sessions, gate scripts and a read-only verifier.

## What it is
A Claude Code template. An intake skill writes a spec with the user; after approval, `harness/loop.py` builds the project unattended. Scripts, not the model, decide when work is done.

## The business problem
Long agent sessions drift, wrap up early and grade their own work. Anyone handing a build to an agent must watch every step or re-check it all.

## How it works, end to end
1. The `intake` skill interviews the user, one question at a time, and writes `spec/requirements.json`.
2. `spec.py approve` records the spec's SHA-256 hash. A spec changed after approval stops the run.
3. `preflight.sh` checks tools, secrets and git; one real session proves the rules load and the guard blocks.
4. On branch `build/<project>`, a design session writes the design, milestones and project gate.
5. A plan session splits a milestone into tasks. The loop rejects it unless every check fails before the work.
6. A fresh work session does one task. The loop undoes edits to protected files.
7. The loop runs the task check and `checks/run_gates.sh`.
8. A verify session without edit tools reads the diff; it must end `VERDICT: PASS`.
9. The loop updates `ledger.jsonl`, commits and pushes; the first push opens a draft pull request.
10. When a milestone's tasks are done, the loop runs its acceptance checks. On failure the milestone is re-planned, up to 3 rounds.
11. When all milestones close, the loop re-runs every acceptance check and the gates. An audit session then uses the product as a user would; gaps become fix milestones.
12. The loop puts `DELIVERY.md` in the pull request and marks it ready. The user merges.

## Components
- **`harness/loop.py`:** the coordinator: `run`, `status`, `retry <id>`.
- **`checks/run_gates.sh`:** scope, progress, protected-file and project checks plus user guards.
- **`.github/workflows/gates.yml`:** CI runs the self-test and gates on each push.

## Technical concepts
### Web services and APIs
- **Request and response:** a call and its structured reply. The loop calls the Claude Code CLI with `--output-format json`.
- **Status codes:** numbers that say how a call went. Errors are sorted by matching their text: 408, 409, 5xx, "overloaded" or `ECONNRESET` retry; 429 or "usage limit" waits; 401 or 403 stops for sign-in.
- **Webhooks:** calls a system makes when an event happens. Not used; an hourly wake-up continues cloud runs. At enterprise scale, events would trigger steps.

### API design and API management
- **Contracts:** fixed agreements on data shape between parts. Here: EARS requirements, plan JSONL, a `VERDICT:` line, exit codes 0, 1 and 3.
- **Gateways, keys, rate limits:** a front door that controls who calls what, how often. Not used; one settings file sets permissions. At enterprise scale, an AI gateway would hold agent keys, quotas and audit logs.

### Enterprise messaging and events
- **Queues:** stores that hold work until a consumer takes it. Not used; synchronous steps, with state in `ledger.jsonl` in git. At enterprise scale, a queue would hold task records.
- **Retries:** repeating a failed call after a pause. Provider errors retry after 30, 120, 300 and 900 seconds and never count as attempts.
- **Dead-letter equivalent:** a dead-letter topic parks messages that keep failing. After 3 failed attempts an item is `blocked` with one question and a recommended answer.
- **Idempotency:** doing it again has no further effect. A run stopped by its budget and resumed in a new clone repeats no finished step (self-test); a step that was cut off is discarded and redone.

### Integration architecture
- **Orchestration:** one central process directs every step, a hub rather than point-to-point links. Here, one script runs every session, check and push.
- **Connectors:** adapters to outside systems: Claude Code CLI, git, GitHub through `gh`, Playwright MCP.
- **iPaaS:** a hosted platform for connectors and runtimes. Not used; at enterprise scale it would host this orchestration.

### Data handling and quality
- **Validation:** rejecting bad input before use. `spec.py check` requires EARS sentences and rejects untestable words such as "fast".
- **Invariants:** rules that must always hold. `check_progress.sh` blocks "done" without a commit and a passed check; `PROGRESS.md` is append-only.

### Security
- **Authorization:** what an identity may do. Run sessions are denied `git push`, `gh`, `ssh`, reads of `.env` and credential folders, and `sudo` by default (`spec.py setup sudo=yes` removes it).
- **Command guard:** a hook that inspects commands first. It blocks risky deletes, printing `.env`, history rewrites and leaving the run branch. A tripwire, not a wall.
- **Secrets:** credentials kept out of code. The spec names them; values live in a proxy-added network secret or git-ignored `.env`.
- **Boundary:** the outer limit a run can touch. Recommended: a throwaway cloud machine, VM or container.

### Reliability, testing and monitoring
- **Watchdog:** a timer that ends stuck work. At a step's time limit the session tree is killed. Turns are capped by `--max-turns` in Claude Code; `error_max_turns` ends the step normally.
- **Budgets:** run caps: 400 steps or 24 hours; 5 steps without progress stop it.
- **Self-test:** the real loop against a fake model; proves delivery, recovery, resume and retry.
- **Monitoring:** watching run health. `status` shows state; stops go to a file and, with `gh` available and the branch pushed, a pull-request comment on a non-zero exit.

### AI and LLMs
- **Models:** the LLM per session. Opus for design, plan, work and audit; Sonnet for verify.
- **Structured output:** replies in a fixed, machine-readable form. From the model's text, the loop acts only on `VERDICT:`, `GAP:`, `QUESTION:` and `RECOMMENDED:` lines. It also reads JSON fields `is_error`, `num_turns` and `permission_denials`.
- **Evals:** tests that judge model output. Checks must fail before the work; a verifier and auditor judge it.
- **Agent governance:** rules for what agents may do. Enterprise agents need narrow permissions, script checks, a separate reviewer and a human merge.

## Design decisions and trade-offs
- **Script as coordinator:** same rules every time, no model usage.
- **Fresh session per step:** avoids context decay. Each step re-reads state from files.
- **Separate verifier:** the worker never grades itself. Each task costs at least two sessions.
- **Blocked items do not stop the run:** other work finishes; blocked items wait for the user.

## Limits and what is not built
- A requirement is only as good as its check. Unobservable behaviour moves to `human_gates`.
- Cloud runs work in 1-hour parts.
- The run does not deploy, spend money, message people or merge.

## Key numbers
- 3 attempts per task; 3 planning rounds per milestone; 3 audits per run.
- Up to 25 tasks per round; 12 milestones in the design.
- Self-test: about 40 seconds (README); CI 32 to 37 seconds (inventory).

## Sources
- /home/claude/jcallahanp/claude-unattended-harness: README.md, ARCHITECTURE.md, SECURITY.md, CLAUDE.md, harness/loop.py, harness/spec.py, harness/guard.sh, harness/run-settings.json, harness/mcp.json, harness/preflight.sh, harness/prompts/verify.md, harness/prompts/audit.md, harness/tests/selftest.sh, checks/*.sh, .github/workflows/gates.yml
- /home/claude/portfolio/docs/inventory.md section C (and "Audit fixes" line on `MAX_ATTEMPTS`)
- /home/claude/portfolio/site/data/projects.js entry id "harness"
