# Statement Sentinel: Product Requirements Document

Vikas · Version 0.1 · 1 December 2026 · Status: draft

## 1. Overview

Statement Sentinel lets a person upload a bank statement, then flags unusual transactions and explains each flag in plain language. It needs no bank integration, so it avoids the hardest part of fintech and can be built and demoed with synthetic data.

The project has two purposes: it is a useful tool, and it is a single portfolio project that shows nine engineering fields working together.

## 2. Problem

People rarely read their statements line by line. Duplicate charges, forgotten subscriptions, unfamiliar UPI payments and sudden spending spikes go unnoticed until the money is gone. Existing finance apps focus on budgeting, not on explaining what looks wrong and why.

## 3. Target user

**Primary:** a young salaried professional or student in India who pays mostly by UPI and card, and downloads a monthly statement as CSV or PDF.

**Secondary:** recruiters and interviewers who will read the repository and watch the demo. The project must be easy to run, easy to explain and visibly secure.

## 4. Goals and non-goals

**Goals**

- Turn a raw statement into a clean, categorized transaction list.
- Flag anomalies and give a plain-language reason for each one.
- Keep user financial data private by design.
- Ship a deployed demo with documentation, tests and a security review.

**Non-goals (version 1)**

- Live bank connections or account aggregation.
- Moving money, payments or any financial advice.
- Mobile apps.
- Multi-currency support beyond INR.

## 5. Core user flow

1. Sign in with a magic link.
2. Upload a statement (CSV first, PDF later).
3. The system parses, cleans and categorizes transactions in a background job.
4. The dashboard shows spending by category, monthly trends and recurring payments.
5. A review queue lists flagged transactions, each with a risk score and an explanation.
6. The user marks each flag as expected or suspicious. This feedback is stored as labels.
7. The user deletes the uploaded statement at any time.

## 6. Features

**P0 (must have)**

- Account sign-in and per-user data isolation.
- Secure CSV upload and parsing.
- Merchant normalization and deduplication.
- Category spending dashboard.
- Rule-based anomaly flags (baseline).
- Review queue with expected or suspicious feedback.

**P1 (should have)**

- Isolation Forest anomaly model compared against the baseline.
- SHAP explanations for each model flag.
- LLM-written plain-language explanations grounded in the user's own transactions.
- PDF statement parsing.
- Recurring-payment detection.

**P2 (nice to have)**

- Passkeys or TOTP multi-factor authentication.
- Model retraining from user feedback.
- Export of flagged items.

## 7. Fields covered

| # | Field | What we build |
|---|---|---|
| 1 | Backend | FastAPI, PostgreSQL, upload and parsing jobs, background workers |
| 2 | Frontend and UI/UX | React, TypeScript, Tailwind, Figma design system, dashboard, review queue |
| 3 | Data engineering | Statement parsers, merchant normalization, deduplication, cleaning pipeline |
| 4 | Data analysis | Category breakdowns, monthly trends, recurring payments |
| 5 | Data science and ML | Rule baseline, Isolation Forest, evaluation, SHAP |
| 6 | Generative AI | Grounded explanations for flags, prompt-injection protection |
| 7 | Security | Threat model, BOLA/IDOR checks, row-level security, upload safety, CSRF, XSS, rate limiting, secrets, clean logs |
| 8 | Cloud and DevOps | Docker, AWS deployment, GitHub Actions CI, dependency and security scans |
| 9 | MLOps | MLflow experiment tracking, model versioning, prediction logging, drift monitoring, scheduled retraining |

## 8. Success metrics

**Project**

- A deployed demo that runs from a README in under 10 minutes.
- The ML model beats the rule baseline on PR-AUC, or the write-up explains honestly why it does not.
- No high-severity findings in an OWASP ZAP scan and a dependency audit.
- Automated tests on parsing, authorization and the anomaly pipeline.
- A decision log and a short case study for each field.

**Product (on synthetic and volunteer data)**

- Parsing succeeds on at least 95% of test statements.
- A user can go from upload to first flag in under 2 minutes.
- At least 70% of flags that users review are marked useful.

## 9. Constraints and assumptions

- Training and demo data is synthetic. Real statements are used only with explicit volunteer consent.
- The first target is Indian bank CSV formats and UPI narrations.
- The builder works in free time, so every phase must end in something that runs.
- Code is written with AI assistance. Security-critical parts (authentication, encryption, file deletion, access control) are written or fully reviewed by hand.
- Running cost stays within free tiers during development.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Scope is too wide for one builder | Phased delivery; each phase is shippable on its own |
| Statement formats vary by bank | Start with one or two formats and add parsers one at a time |
| Few real anomalies in synthetic data | Inject labeled anomalies and document how |
| LLM invents facts in explanations | Ground every explanation in stored transaction data and show the source rows |
| Prompt injection through merchant names | Treat statement text as data and give the LLM no tools |
| Privacy breach of uploaded statements | Encrypt at rest, delete raw files after parsing, mask account numbers, keep logs clean |

## 11. Open questions

- Which two bank formats come first?
- Is Python the only backend language, or does any service stay in Node?
- Which cloud account and region will host the demo?

## 12. Related documents

- `SRS.md`: numbered, testable requirements.
- `ARCHITECTURE.md`: components, data flow and diagram.
- `DESIGN.md`: tokens, screens and the flag-explanation UX.
- `PHASES.md`: build order with a "done when" for each phase.
- `RULES.md`: working, security and clean-code rules.
- `MEMORY.md`: current state and decision log.
