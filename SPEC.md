# SPEC: Boomi hiring-manager round question bank

## Goal
A printable question bank for round 2 of the Boomi Presales Solutions Engineer process (hiring manager, about 45 minutes).
John answers each question on his own, from his own sources. The bank holds questions only, no answers.

## Persona (definition of done)
I am John, preparing for the Boomi hiring-manager round. I print the question bank and answer each question from my résumé, cover letter, portfolio and project repos. I trust it to cover every question the hiring manager is likely to ask, at the depth this round goes. I never have to guess what they will ask or over-study detail that belongs to the later demo round.

## Inputs
- Interview-format note from the interviewer side (paraphrased in `research/findings.md`).
- Job description: `sources/job-description.md`.
- Résumé and cover letter (not committed: this repo is public and they hold contact details).
- Portfolio: johncallahan.dev/boomi (content read from repo `jcallahanp/portfolio`, `site/data/`).
- Web research on Boomi's interview process: `research/findings.md`.

## Requirements
1. About 24 conceptual questions: what a 45-minute round can hold (12 to 15 asked) plus a small margin. Mostly "tell me about a time when".
2. Depth matches the research: hiring-manager round = experience, fit, behavioral. No technical drills; that belongs to the demo round.
3. The portfolio, above all the Boomi presales build (West POV), gets its own questions.
4. Includes "tell me about your experience" questions on the JD's core technical requirements (APIs, web services, API management, messaging, iPaaS, LLMs, prompt engineering, LLM platform APIs). No source tags on the page.
5. Covers the five story types in the interviewer note: technical challenge, conflict, mistake, fast learn, persuasion.
6. Includes questions to prepare for the interviewer and a feedback ask.
7. Deliverable is a PDF: 2 pages of questions plus a 2-page Boomi SE guide: plain headings, numbered questions, no answers. Built by `build_pdf.py`; no markdown copy.

## Out of scope
Answers, mock-interview scripts, round 3 demo prep.
