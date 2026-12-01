# Statement Sentinel: Software Requirements Specification

Version 0.1. Read together with `PRD.md`, `ARCHITECTURE.md`, `RULES.md` and `PHASES.md`.

## 1. Introduction

**Purpose:** define what the system shall do, in numbered requirements that can each be tested.

**Scope:** a web application where a user uploads a bank statement, and the system parses it, shows spending analysis, flags unusual transactions and explains each flag. No bank connections, payments or financial advice.

**Conventions:** "shall" means mandatory. Priority follows the PRD (P0 must, P1 should, P2 nice to have). Numeric targets are initial and will be revised after measurement.

**Definitions**

| Term | Meaning |
|---|---|
| Statement | A bank statement file uploaded by a user |
| Transaction | One debit or credit line parsed from a statement |
| Flag | A transaction marked as unusual, with a reason |
| Baseline | The rule-based detector used to judge the ML model |

## 2. Overall description

- **Users:** one role, the signed-in individual who owns their data. An internal operator view exists only for model monitoring.
- **Environment:** modern web browser; backend runs in Docker locally and on AWS.
- **Assumptions:** Indian bank CSV formats first; INR only; synthetic data by default.
- **Constraints:** one builder, free-tier infrastructure during development, security rules in `RULES.md` apply to all requirements.

## 3. Functional requirements

### 3.1 Accounts and access

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-01 | The system shall let a user sign in with an emailed magic link that is single-use and expires within 15 minutes. | P0 | 1 |
| FR-02 | The system shall keep sessions server-side in httpOnly cookies, expire them after inactivity, and let the user sign out. | P0 | 1 |
| FR-03 | The system shall ensure a user can read and modify only their own data. | P0 | 1 |
| FR-04 | The system shall support passkeys or TOTP as a second factor. | P2 | 9 |

### 3.2 Upload and ingestion

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-05 | The system shall accept CSV statements up to 5 MB. | P0 | 1 |
| FR-06 | The system shall validate file type by content, not extension, and reject invalid, oversized or malformed files with a clear message. | P0 | 1 |
| FR-07 | The system shall show each statement's processing status (uploaded, parsing, parsed, failed). | P0 | 2 |
| FR-08 | The system shall accept PDF statements. | P1 | 9 |
| FR-09 | The system shall delete a statement and all data derived from it when the user requests. | P0 | 2 |

### 3.3 Parsing and cleaning

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-10 | The system shall parse the two supported bank CSV formats into transactions with date, amount, direction and narration. | P0 | 2 |
| FR-11 | The system shall normalize merchant names, including UPI narrations, into a consistent merchant field. | P0 | 2 |
| FR-12 | The system shall not create duplicate transactions when the same statement or overlapping periods are uploaded again. | P0 | 2 |
| FR-13 | The system shall assign each transaction a category. | P0 | 2 |
| FR-14 | The system shall delete the raw uploaded file after successful parsing. | P0 | 2 |
| FR-15 | The system shall report rows it could not parse, with the reason, without failing the whole statement. | P0 | 2 |

### 3.4 Dashboard and analysis

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-16 | The system shall show spending by category for a chosen period. | P0 | 3 |
| FR-17 | The system shall show monthly spending trends. | P0 | 3 |
| FR-18 | The system shall detect and list recurring payments. | P1 | 3 |

### 3.5 Flags and review

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-19 | The system shall flag unusual transactions using rule-based detection (spending spikes, duplicate charges, new large merchants). | P0 | 4 |
| FR-20 | The system shall show, for every flag, its reason and the source transactions it is based on. | P0 | 4 |
| FR-21 | The system shall let the user mark each flag as expected or suspicious and store that label. | P0 | 4 |
| FR-22 | The system shall flag transactions using an Isolation Forest model alongside the baseline. | P1 | 5 |
| FR-23 | The system shall show SHAP-based reasons for each model flag. | P1 | 5 |
| FR-24 | The system shall generate a plain-language explanation for each flag using only that user's stored transactions, and show the source rows beside it. | P1 | 6 |
| FR-25 | The system shall fall back to the rule or SHAP reason if explanation generation fails. | P1 | 6 |
| FR-26 | The system shall let the user export their flagged items as CSV, with formula-injection protection. | P2 | 9 |

### 3.6 Model operations

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-27 | The system shall log every training run, parameters, metrics and model version. | P1 | 7 |
| FR-28 | The system shall load only registered model versions for scoring, and record the version on each flag. | P1 | 7 |
| FR-29 | The system shall log predictions and run a scheduled drift check that raises an alert above a threshold. | P1 | 7 |
| FR-30 | The system shall retrain on a schedule and register a new version only if it beats the current one on held-out data. | P2 | 7 |
| FR-31 | The system shall provide an internal page showing model version, prediction volume and drift status. | P1 | 7 |

## 4. Non-functional requirements

### 4.1 Performance

| ID | Requirement |
|---|---|
| NFR-01 | A statement of up to 5,000 transactions shall go from upload to first flags in under 2 minutes. |
| NFR-02 | Dashboard pages shall load in under 2 seconds at the 95th percentile for up to 10,000 transactions. |
| NFR-03 | Non-upload API requests shall respond in under 500 ms at the 95th percentile. |

### 4.2 Security

| ID | Requirement |
|---|---|
| NFR-04 | All controls in `RULES.md` section 4 shall be implemented and tested. |
| NFR-05 | Per-user isolation shall be enforced in the database by row-level security, independent of application code. |
| NFR-06 | Authentication, access control, file handling and encryption shall be covered by automated tests, including attempted cross-user access. |
| NFR-07 | The released system shall have no high-severity findings in an OWASP ZAP scan or a dependency audit. |
| NFR-08 | Statement text shall be treated as data. The LLM shall receive no tools and return text only. |

### 4.3 Privacy and data protection

| ID | Requirement |
|---|---|
| NFR-09 | Raw statements shall be deleted within 5 minutes of successful parsing, and immediately on user deletion. |
| NFR-10 | Stored data shall be encrypted at rest, and all traffic encrypted in transit. |
| NFR-11 | Logs, metrics and error reports shall contain no statement contents, account numbers, tokens or passwords. |
| NFR-12 | Real statements shall be used only with explicit consent from the volunteer. |

### 4.4 Usability and accessibility

| ID | Requirement |
|---|---|
| NFR-13 | The interface shall meet WCAG 2.2 AA, including keyboard navigation, visible focus and reduced-motion support. |
| NFR-14 | A new user shall reach their first flagged transaction in no more than 5 steps from sign-in. |
| NFR-15 | A flag shall never be shown without its explanation and source transactions. |

### 4.5 Reliability and maintainability

| ID | Requirement |
|---|---|
| NFR-16 | Background jobs shall be idempotent and retry up to 3 times with backoff before marking failure. |
| NFR-17 | Parsing, authorization and anomaly-pipeline modules shall have at least 80% test coverage. |
| NFR-18 | CI shall run lint, tests, dependency audit and secrets scan on every pull request. |
| NFR-19 | The whole system shall run locally with `docker compose up` and a README quick start. |

### 4.6 Observability and cost

| ID | Requirement |
|---|---|
| NFR-20 | API and workers shall emit structured logs and basic metrics (request rate, errors, job duration, queue depth). |
| NFR-21 | LLM usage shall be rate limited and capped, and cloud spending shall have a budget alert. |

## 5. Machine learning requirements

| ID | Requirement |
|---|---|
| ML-01 | Train and test data shall be split by time or by user before any feature engineering. |
| ML-02 | The model shall be evaluated against the baseline on the same held-out data using PR-AUC, precision and recall. |
| ML-03 | The model shall be used in the product only if it beats the baseline, or the write-up explains why it is kept. |
| ML-04 | The method for injecting synthetic anomalies shall be documented, along with what the model cannot detect. |

## 6. External interfaces

| Interface | Requirement |
|---|---|
| Browser | HTTPS only, with a strict Content Security Policy |
| Email provider | Sends magic links only |
| LLM API | Called from the worker, text in and text out |
| Object storage | S3 or MinIO, private, short-lived objects |
| MLflow | Internal only, never public |

## 7. Acceptance and traceability

- Each requirement maps to a phase in `PHASES.md`. A phase is complete when its requirements pass their tests.
- Each requirement gets at least one automated test, or a documented manual check for UX and accessibility items.
- Requirement IDs are used in commit messages and test names so changes can be traced back.

## 8. Open items

- Final category list for transactions.
- Which two bank formats are supported first.
- Retention period for derived transactions and flags.
