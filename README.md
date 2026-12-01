# Statement Sentinel

Upload a bank statement. Statement Sentinel parses it, shows where the money goes, flags unusual transactions and explains each flag in plain language.

> **Status:** planning complete, Phase 0 (foundations) not started. There is no runnable code yet. This README will gain real setup commands as the project is built.

## What it does

- Parses CSV bank statements (PDF later), cleans merchant names and removes duplicates.
- Shows spending by category, monthly trends and recurring payments.
- Flags unusual transactions with a rule-based baseline and an Isolation Forest model.
- Explains every flag with its reason, the source transactions and a short AI-written summary.
- Lets the user mark flags as expected or suspicious, and delete their data at any time.

It does not connect to banks, move money or give financial advice.

## Why this project

It is a single portfolio project covering nine engineering fields:

| Field | Examples in this project |
|---|---|
| Backend | FastAPI, PostgreSQL, background workers |
| Frontend and UI/UX | React, Figma design system, accessible dashboard |
| Data engineering | Statement parsing, merchant normalization, deduplication |
| Data analysis | Category breakdowns, trends, recurring payments |
| Data science and ML | Rule baseline, Isolation Forest, SHAP explanations |
| Generative AI | Grounded explanations, prompt-injection protection |
| Security | Row-level security, upload safety, threat model |
| Cloud and DevOps | Docker, AWS, Terraform, GitHub Actions |
| MLOps | MLflow tracking, model versions, drift monitoring |

## Tech stack (planned)

Python, FastAPI, PostgreSQL, Redis, Celery, React, TypeScript, Tailwind, Docker, MLflow, AWS, Terraform, GitHub Actions.

## Documentation

| Document | Purpose |
|---|---|
| [`docs/PRD.md`](docs/PRD.md) | What we are building and why |
| [`docs/SRS.md`](docs/SRS.md) | Numbered, testable requirements |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Components, data flow and diagram |
| [`docs/DESIGN.md`](docs/DESIGN.md) | Design tokens, screens and UX decisions |
| [`docs/PHASES.md`](docs/PHASES.md) | Build order with a "done when" for each phase |
| [`RULES.md`](RULES.md) | Working, security and clean-code rules |
| [`MEMORY.md`](MEMORY.md) | Current state and decision log |

## Security and privacy

- User data is isolated with PostgreSQL row-level security.
- Raw statements are deleted right after parsing.
- Development and demos use synthetic data. Real statements are used only with explicit consent.
- Never commit real statements, secrets or personal data. See `RULES.md` for the full checklist.

## Roadmap

Ten phases, from foundations to a hardened, deployed demo. See [`docs/PHASES.md`](docs/PHASES.md).

## Quick start

Coming in Phase 0. The goal is a working setup from a clean clone in under 10 minutes.

## License

Not decided yet.
