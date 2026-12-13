# Spec-Distill (Call-to-Spec Model)
Qwen3 8B, fine-tuned to do Call-to-Spec's extraction step and measured against Claude on accuracy and cost.

## What it is
Call-to-Spec turns a discovery-call transcript into a requirements record: schema-bound JSON where every requirement carries a verbatim quote, speaker and timestamp. Spec-Distill trains Qwen3 8B with a LoRA adapter to write that record. One scorer compares it with Claude, its DeepSeek teacher and the untrained model on 50 locked test calls.

## The business problem
Call-to-Spec's extraction step runs on a hosted model. Every transcript, with customer systems, budgets and security details, goes to an outside provider, and the model changes on the vendor's schedule. Sonnet and Fable cost $73 to $205 per 1,000 calls. A self-hosted model keeps data in-house, changes only when retrained, and costs less.

## How it works, end to end
1. A seeded sampler draws a scenario: industry, system pair (such as Shopify to NetSuite), length, messiness and difficulty traits.
2. DeepSeek V4.1 Flash, through OpenRouter, writes a fictional transcript.
3. DeepSeek labels the transcript with Call-to-Spec's prompt and schema, returning JSON.
4. Call-to-Spec's deterministic checks test the label. Failures return to DeepSeek with the check output, up to 3 tries.
5. Passing records clear a near-duplicate filter and provenance check, then split into train, dev and locked test sets.
6. A TRL LoRA job on one A100 in Hugging Face Jobs trains the model and pushes the weights to Hugging Face.
7. vLLM loads the weights on a Hugging Face Jobs GPU and returns one JSON record per test call.
8. One scorer reads every model's raw outputs and writes the results table.
9. Claude reviewed the first model's mistakes and chose which calls to add; DeepSeek wrote 110 more, and the model was retrained.

## Components
- **Teacher (DeepSeek V4.1 Flash):** writes transcripts and labels.
- **Deterministic gate:** a copy of Call-to-Spec's checks (schema, quotes, IDs, topic coverage).
- **Provenance check:** blocks Claude-written text from training data.
- **Training and vLLM jobs:** LoRA fine-tune with TRL; batch inference and an OpenAI-compatible server.
- **Scorer:** one deterministic script for every model; no LLM judge.
- **Budget ledger:** one row per paid call or job, under a $60 cap.

## Technical concepts

### Web services and APIs
- **OpenAI-compatible API:** an HTTP API that copies OpenAI's chat request and response shape: JSON messages in, generated text out.
- vLLM serves the model this way in a Hugging Face Job on port 8000. Call-to-Spec's eval harness calls it with its `openai-compatible` provider.

### API design and API management
- **Contract:** Call-to-Spec's requirements schema (v2) and extraction prompt, identical for every model.
- The server pins thinking off and temperature 0 to match training.
- No gateway, keys or rate limits; enterprise scale would add an API gateway.

### Enterprise messaging and events
- Not used; batches run synchronously in one GPU job. Enterprise scale would queue transcripts to the model server, with a dead-letter path for repeated check failures.

### Integration architecture
- The model replaces Claude in the extraction step only. Checks, merge, review and Boomi steps stay unchanged.
- Call-to-Spec's engine has a model switch: Claude or an OpenAI-compatible endpoint.
- Merge mode (updating a record from a follow-up call) stays on Claude.
- **Status:** tested through Call-to-Spec's eval harness on a temporary endpoint; not in production.

### Data handling and quality
- **Deduplication:** a MinHash filter found 0 near-duplicates.
- **Locked test set:** a sha256 lock proves the test file never changed.
- Fable 5.2 wrote the 50 reference labels. Ten Claude-written hard calls (prompt injection, reversals) are test only.

### Security
- Keys stay out of the repo; the serving job gets its Hugging Face token as a job secret.
- Anthropic's terms bar training on Claude output, so the provenance check enforces it. DeepSeek's terms allow it.

### Reliability, testing and monitoring
- `make eval` rescores every model from stored outputs with no paid calls; `make checks` runs data, provenance and test-lock checks.
- The serving job auto-stops at 60 minutes.
- Calls with many requirements can trigger a repetition loop (2 of 50).
- Call-to-Spec's one retry lifts full-record check pass from 44% to 72%.

### AI and LLMs
- **Fine-tuning:** further training of a pre-trained model on task examples. Here: 410 transcript-to-record pairs, 3 epochs.
- **LoRA:** trains small added matrices while the 8 billion base weights stay frozen, so one GPU is enough. Here: rank 32 on attention and MLP layers, merged into the base afterwards.
- **Distillation:** a stronger teacher model writes the answers a smaller student learns from. DeepSeek teaches; Qwen3 8B learns.
- **Structured output:** the model must return JSON that passes schema validation. Output that does not parse as JSON counts as zero predictions; schema-invalid JSON fails the valid-JSON metric.
- **Precision, recall, F1:** precision is the share of predicted requirements that match a reference. Recall is the share of references found. F1 combines both and is high only when both are. Items are paired one-to-one on quote, timestamp and statement similarity.
- **Invented quote:** a quote or timestamp not found in the transcript.
- **Cost per 1,000 calls:** for the student, GPU dollars per hour divided by calls per hour, times 1,000 ($2.50 / 658 × 1,000 ≈ $3.80). For Claude, tokens times Batch API price (half of list).

## Design decisions and trade-offs
- **DeepSeek as only teacher:** its terms allow distillation. Cost: as a model, DeepSeek scores below Fable on the same test (F1 0.83 against 0.89).
- **Fable labels for scoring:** a second reference exposes the student's home advantage on DeepSeek labels. Cost: references are model-written, not human.
- **8B model with LoRA:** one A100, cheapest to run. Cost: lower accuracy.
- **Improvement round from test-set errors:** F1 rose from 0.70 to 0.80. Cost: it flatters the second model slightly; hard-case F1 did not improve.
- **Batch pricing for every model:** fair comparison. One call at a time, the student costs about $36 per 1,000.

## Limits and what is not built
- All calls are synthetic; real calls will be messier.
- Fable, Sonnet and the teacher remain more accurate. Records need checks and human review.
- First-try full-record check pass is 44%, against Claude Haiku's 66%.
- Not built: merge-mode training, retry training (no retry examples in training; on the hosted sample the retry returned the same record), production endpoint.

## Key numbers
- 550 DeepSeek-written calls: 410 training, 50 dev, 50 locked test, 39 spare (1 failed checks); plus 10 Claude-written adversarial test calls.
- Requirement F1: Fable 0.89, Sonnet 0.86, DeepSeek 0.83, fine-tuned 0.80, Haiku 0.79, untrained 0.59.
- Valid JSON: 56% to 92%. Invented quotes per call: 0.96 to 0.06.
- Per 1,000 calls: Fable $205, Sonnet $73, DeepSeek $9.74, Haiku $6.20, fine-tuned $3.80.
- Total project spend: $40.11.

## Sources
- /home/claude/jcallahanp/spec-distill/README.md
- /home/claude/jcallahanp/spec-distill/docs/CASE-STUDY.md
- /home/claude/jcallahanp/spec-distill/docs/MODEL_CARD.md, docs/ARCHITECTURE.md, docs/INTEGRATION.md, docs/DEMO.md
- /home/claude/jcallahanp/spec-distill/PROGRESS.md (chunks 1 to 11, reframe entry)
- /home/claude/jcallahanp/spec-distill/results/v3/table.md, results/v3/qwen3-8b-ft-v2.meta.json, results/cost.md, results/ledger.jsonl
- /home/claude/jcallahanp/spec-distill/train/train_lora.py, eval/score.py, eval/prompt.py, eval/prices.py, eval/student_infer.py, eval/serve_job.py
- /home/claude/portfolio/site/data/projects.js, entry id "spec-model"
- /home/claude/portfolio/docs/inventory.md, "Model (published)" line
