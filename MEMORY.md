# Statement Sentinel: Memory

The running log of this project. Read it at the start of every session. Update it at the end of every session.

**How to keep it useful:** keep it under about 150 lines. Add new session entries at the top of the log. When the log grows, merge old entries into a short summary and keep only the recent ones. Decisions never get deleted; mark them as changed instead.

## 1. Current state

| Item | Value |
|---|---|
| Current phase | Phase 0 complete, Phase 1 next |
| Last updated | 2026-12-02 |
| Last session | Phase 0 closed |
| Next task | Phase 1: database setup and users table |

## 2. Project in one paragraph

Statement Sentinel is a web app where a user uploads a bank statement. The system parses and cleans it, shows spending analysis, flags unusual transactions with a rule baseline and an Isolation Forest model, and explains each flag in plain language. It is one portfolio project covering nine fields: backend, frontend and UI/UX, data engineering, data analysis, data science and ML, generative AI, security, cloud and DevOps, and MLOps. It is built with AI-assisted (vibe) coding under strict rules.

## 3. Decisions

| # | Decision | Reason | Status |
|---|---|---|---|
| 1 | Build Statement Sentinel as the single placement project | Covers all nine fields without needing real customers | Active |
| 2 | Promise Keeper shelved | Narrower fit for the multi-field goal | Shelved |
| 3 | Modular monolith with background workers | Fastest for one builder, easiest to explain | Active |
| 4 | Python for API, workers, data and ML | One language across all fields | Active |
| 5 | Celery with Redis for jobs and scheduling | Widely used, one tool for both | Active |
| 6 | PostgreSQL row-level security for user isolation | Holds even if application code has a bug | Active |
| 7 | Delete raw statements right after parsing | Reduces privacy exposure | Active |
| 8 | Rule baseline before ML, model must beat it | Proves the model adds value | Active |
| 9 | LLM gets no tools and returns text only | Limits prompt-injection damage | Active |
| 10 | Flags use amber, not red, and wording stays calm | Product handles money and worry | Active |
| 11 | Synthetic data by default; real statements only from consenting volunteers | Privacy and consent | Active |
| 12 | Security-critical code written or fully reviewed by hand | Generated code often skips security details | Active |
| 13 | Planning docs live in `docs/`; rules, memory and pointer file in the root | AI tools read the root first | Active |
| 14 | Local S3 uses adobe/s3mock, pinned by digest | Quay (MinIO images) was blocked on my network | Active |

## 4. Open questions

- Which two bank statement formats come first?
- Final transaction category list.
- Retention period for derived transactions and flags.
- AWS account and region for the demo.
- Whether to add `pgvector` retrieval later, or keep explanation context in plain SQL.

## 5. Known risks to watch

- Scope is wide for one builder. If a phase drags, cut its extras, not its "done when" list.
- Generated code can grow too large. Check `git diff --stat` after every task.
- Synthetic anomalies may be easier than real ones. Record how they were injected.

## 6. Session log

Newest first. Copy this template for each session.

```
### YYYY-MM-DD: short title
- Phase / requirement IDs:
- What changed:
- Decisions made (and why):
- Tests and checks run:
- Problems or surprises:
- Next:
```

### 2026-12-01: Planning documents
- Phase / requirement IDs: pre-Phase 0
- What changed: wrote PRD, SRS, ARCHITECTURE, RULES (including clean-code rules and task prompt template), PHASES, DESIGN, CLAUDE and this file.
- Decisions made: see section 3, decisions 1 to 13.
- Tests and checks run: none yet.
- Problems or surprises: none.
- Next: create the repository, commit the documents, then start Phase 0

### 2026-12-02: Phase 0 complete
- What changed: repo layout and env config, Docker Compose stack, CI (lint, tests, pip-audit, gitleaks), synthetic statement generator with 7 labeled anomalies, threat model
- Decisions: local S3 uses adobe/s3mock because Quay was blocked on my network; Figma starter moved to the start of Phase 3
- Checks: docker compose up works, /health returns ok, pytest passes, CI green
- Problems: coding tool created empty files, caught by git diff --cached --stat
- Next: Phase 1, database setup and users table