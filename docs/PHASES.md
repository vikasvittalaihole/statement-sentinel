# Statement Sentinel: Build Phases

Version 0.1. Read together with `PRD.md`, `RULES.md` and `ARCHITECTURE.md`.

## How to use this file

- Work on one phase at a time. Do not start the next until the current phase meets its "done when" list.
- No fixed dates. A phase is a set of small sessions done in free time, and each session should finish one testable piece.
- At the end of each phase: tag the commit (`phase-N`), update `MEMORY.md`, and write a short case-study note on what you built and decided.
- Every phase leaves the project in a runnable state.

## Overview

| Phase | Name | Main fields |
|---|---|---|
| 0 | Foundations | DevOps, Security, UX |
| 1 | Backend core and security | Backend, Security |
| 2 | Data pipeline | Data engineering |
| 3 | Dashboard and analysis | Frontend, Data analysis |
| 4 | Rule baseline and review queue | Backend, Frontend, Data science |
| 5 | Machine learning | Data science, ML |
| 6 | Explanations with GenAI | Generative AI, Security |
| 7 | MLOps | MLOps |
| 8 | Cloud deployment | Cloud and DevOps |
| 9 | Hardening and portfolio | Security, all fields |

## Phase 0: Foundations

**Goal:** a repository where every later phase can start cleanly.

- Repository layout, Docker Compose (API, worker, PostgreSQL, Redis, MinIO), environment-variable config.
- GitHub Actions running lint, tests, dependency audit and secrets scan.
- One-page threat model.
- Synthetic statement generator with labeled injected anomalies.
- Figma file with design tokens and the first sketches of the dashboard and review queue.
- `MEMORY.md` started.

**Done when:** `docker compose up` starts everything, CI is green on an empty test, and the generator produces a realistic CSV statement.

## Phase 1: Backend core and security

**Goal:** a secure API with isolated user data.

- Magic-link sign-in with server-side sessions in httpOnly cookies.
- Database schema and migrations for `users`, `statements` and `audit_events`.
- PostgreSQL row-level security on every user-owned table.
- Upload endpoint with content checks, size limits and random storage names.
- Rate limiting, CORS and CSRF protection.

**Done when:** tests prove user A cannot read or modify user B's data even when application checks are bypassed, and hostile uploads (wrong type, oversized, malformed) are rejected.

## Phase 2: Data pipeline

**Goal:** turn a raw statement into clean, categorized transactions.

- CSV parser for the first two bank formats.
- Merchant-name normalization and UPI narration handling.
- Deduplication and categorization.
- Background job with status tracking and retries.
- Raw file deleted after successful parsing.

**Done when:** at least 95% of test statements parse correctly, re-uploading the same statement creates no duplicates, and the raw file is gone after parsing.

## Phase 3: Dashboard and analysis

**Goal:** the user can see where their money goes.

- React app shell using the design system.
- Spending by category, monthly trends and recurring-payment detection.
- Loading, empty and error states.
- Accessibility checks (axe-core, keyboard navigation).

**Done when:** a user can sign in, upload a statement and see an accurate dashboard, with no critical accessibility violations.

## Phase 4: Rule baseline and review queue

**Goal:** first working flags, with user feedback.

- Rule-based anomaly detection (spikes, duplicates, new large merchants).
- `flags` and `flag_feedback` tables.
- Review queue UI with reasons and source transactions.
- Expected or suspicious feedback stored as labels.

**Done when:** injected anomalies in synthetic data are flagged at a measured precision and recall, and feedback is saved and visible.

## Phase 5: Machine learning

**Goal:** a model that is measured against the baseline.

- Feature engineering with a time-based or user-based split.
- Isolation Forest, then one supervised model once feedback labels exist.
- Evaluation with PR-AUC, precision, recall and calibration.
- SHAP explanations for each model flag.
- Honest write-up of where the model beats the baseline, and where it does not.

**Done when:** a notebook and report compare model and baseline on the same held-out data, and model flags appear in the review queue with reasons.

## Phase 6: Explanations with GenAI

**Goal:** plain-language explanations that do not invent facts.

- Worker step that builds a prompt from the user's own transactions and calls the LLM.
- Output stored with the IDs of the source transactions, and shown next to them in the UI.
- Prompt-injection tests using hostile merchant names.
- LLM called with no tools and text-only output, rate limited and cost capped.

**Done when:** every explanation cites its source rows, injection tests pass, and a failed LLM call falls back to the rule or SHAP reason.

## Phase 7: MLOps

**Goal:** the model is tracked, versioned and monitored.

- MLflow for experiments and a model registry.
- Worker loads only registered model versions.
- `prediction_log` and a scheduled drift check.
- Retraining job that registers a new version only if it beats the current one.
- Simple internal page showing model version, prediction volume and drift status.

**Done when:** a retraining run produces a new registered version, a drift alert fires on deliberately shifted data, and the model version appears on each flag.

## Phase 8: Cloud deployment

**Goal:** a live demo anyone can open.

- Terraform for the AWS resources (ECS Fargate, RDS, S3, ElastiCache, CloudFront, Secrets Manager).
- CI/CD that builds images and deploys on merge to main.
- Monitoring, log aggregation and alerts.
- Budget alert to protect against surprise cost.

**Done when:** the demo is live at a public URL, deploys happen from CI, and tearing down and recreating the infrastructure works from Terraform.

## Phase 9: Hardening and portfolio

**Goal:** the project is defensible and easy to present.

- OWASP ZAP scan and dependency audit, with high-severity findings fixed.
- Optional extras: PDF parsing, passkeys or TOTP, CSV export with formula-injection protection.
- README with quick start and architecture diagram.
- Demo video of two to three minutes.
- Case study per field, and a short decision log.

**Done when:** a stranger can run the project from the README in under 10 minutes, and you can explain every major decision in an interview.

## Scope control

If a phase takes much longer than planned, cut from its extras, not from its "done when" list. P2 features from the PRD wait until Phase 9.
