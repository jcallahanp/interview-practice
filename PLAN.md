# PLAN

- [x] T1 Research the Boomi hiring-manager round and its depth | check: findings.md has round format, depth decision, sources | evidence: research/findings.md
- [x] T2 Read inputs (JD, résumé, cover letter, portfolio data) | check: portfolio has its own questions | evidence: question-bank.md "Your work"
- [x] T3 Write question bank (first draft, 114 questions) | check: tagged | evidence: superseded by T3b
- [x] T3b Cut bank to about 18 conceptual questions (John: 114 too many) | check: 18 tagged questions, 0 banned words | evidence: grep below
- [x] T4 Independent review against SPEC requirements 1–7 | check: reviewer verdict PASS | evidence: reviewer FAIL on 1 gap (strongest traits), Q15 overlap, Q15 tag; all 3 fixed
- [x] T5 Printable doc published | check: doc holds all 18 questions | evidence: Claude doc https://claude.ai/artifact/JyYLSr8tD2s8PsWDVfqvtB, 18 numbered items
- [x] T6 Rebuild as 1–2 page PDF, no source tags, add JD technical questions (John) | check: PDF 2 pages, 24 questions | evidence: build_pdf.py prints "24 questions"; pypdf 2 pages
- [x] T7 Consistent formatting: full-sentence questions, no box, ellipses or grey text (John) | check: 2 pages, 24 questions | evidence: build prints "24 questions"; pypdf 2 pages
- [x] T8 Add 2-page Boomi SE guide (deal team, steps, conventions, frameworks, tools, terms) | check: PDF 4 pages; fact-check PASS | evidence: pypdf 4 pages; reviewer FAIL 12 fixes → re-review PASS; sources research/se-guide-sources.md
- [x] T9 Write 7 project study pages per project-pages/WRITER.md | check: each 700–1,150 words, all sections | evidence: 7 files; West POV cap raised to 1,350 (1,350)
- [x] T10 Fact-check each page against its sources | check: reviewer PASS per page | evidence: all 7 FAIL→fix→recheck; final required fixes applied verbatim
- [x] T11 Build project-pages.pdf | check: each project 1–2 pages | evidence: 14 pages, each project 2 (pypdf)
- [x] T12 Condense 6 pages to 1 page (West POV 2), drop unused concepts, drop Spec-Distill (John) | check: page counts; reviewer: no new or changed claims | evidence: 7 pages total; reviewer 6 required fixes applied verbatim
