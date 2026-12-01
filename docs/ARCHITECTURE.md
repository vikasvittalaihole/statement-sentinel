# Statement Sentinel: Architecture

Version 0.1. Read together with `PRD.md` and `RULES.md`.

## 1. Approach

A modular monolith with background workers. One repository, one API service, one worker service, one database. Microservices add work and no value at this stage. Modules keep clear boundaries so a part can be split out later.

## 2. System diagram

```mermaid
flowchart LR
    U["User browser<br/>React + TypeScript"] -->|"HTTPS, httpOnly cookie"| API["FastAPI API<br/>auth, uploads, queries"]
    API --> PG[("PostgreSQL<br/>row-level security")]
    API -->|"short-lived raw file"| S3[("Object storage<br/>S3 or MinIO")]
    API -->|"enqueue job"| Q[["Redis queue"]]
    Q --> W["Celery worker<br/>parse, clean, score, explain"]
    W --> S3
    W --> PG
    W -->|"text in, text out, no tools"| LLM["LLM API"]
    W -->|"log runs, load model"| ML["MLflow<br/>tracking and registry"]
    B["Celery beat<br/>scheduled jobs"] --> Q
    B -.->|"drift checks, retraining"| ML
    API -.->|"logs, metrics"| OBS["Monitoring"]
    W -.->|"logs, metrics"| OBS
```

## 3. Components

| Component | Responsibility | Tech |
|---|---|---|
| Frontend | Sign-in, upload, dashboard, review queue, explanation panel | React, TypeScript, Tailwind, Radix, TanStack Query |
| API | Authentication, authorization, upload intake, queries, feedback | FastAPI, SQLAlchemy, Pydantic |
| Worker | Parsing, cleaning, categorizing, anomaly scoring, explanation generation | Celery |
| Scheduler | Drift checks, scheduled retraining, retention cleanup | Celery beat |
| Database | All user data, flags, feedback, audit events | PostgreSQL with row-level security |
| Object storage | Raw statements, deleted after parsing | S3 (MinIO locally) |
| Queue | Job transport between API and workers | Redis |
| ML tracking | Experiments, model versions, predictions log | MLflow |
| LLM | Plain-language explanations only | Hosted LLM API, called from the worker |

## 4. Data flow: statement to flag

1. The user uploads a file. The API validates type by content and size, then writes it to object storage under a random name and creates a `statements` row.
2. The API enqueues a parse job and returns immediately with a status the UI can poll.
3. The worker reads the file, parses it, normalizes merchant names, deduplicates and categorizes transactions, and inserts them into `transactions`.
4. The worker deletes the raw file and marks the statement as parsed.
5. The worker computes features, runs the rule baseline and the model, and writes results to `flags` with a reason for each.
6. For each flag, the worker builds a prompt from that user's own transactions, calls the LLM for a plain-language explanation, and stores it with the source transaction IDs.
7. The UI shows flags in the review queue. The user marks each as expected or suspicious, which is stored in `flag_feedback` and later used as labels.

## 5. Data model (first draft)

| Table | Key columns |
|---|---|
| `users` | id, email, created_at |
| `statements` | id, user_id, status, uploaded_at, parsed_at |
| `transactions` | id, user_id, statement_id, date, amount, direction, raw_narration, merchant, category |
| `flags` | id, user_id, transaction_id, source (rule or model), score, reason, explanation, model_version |
| `flag_feedback` | id, user_id, flag_id, label (expected or suspicious), created_at |
| `prediction_log` | id, model_version, features_hash, score, created_at |
| `audit_events` | id, user_id, action, created_at, previous_hash, hash |

Every user-owned table carries `user_id`, and row-level security policies restrict reads and writes to the current user.

## 6. ML and MLOps flow

- **Baseline:** rule-based flags (for example, amount above 3 times the category median, a new merchant with a large amount, duplicate charges).
- **Model:** Isolation Forest on engineered features. Evaluated against the baseline using PR-AUC and calibration.
- **Explainability:** SHAP values for each model flag.
- **Tracking:** every training run, parameter set, metric and model version is logged in MLflow. Only registered versions are loaded by the worker.
- **Monitoring:** `prediction_log` feeds a scheduled drift check. Drift above a threshold raises an alert and can trigger retraining.
- **Feedback loop:** `flag_feedback` labels are used to evaluate, and later retrain, the model.

## 7. Security boundaries

- The browser talks only to the API. Workers, database, queue, storage and MLflow are never exposed publicly.
- The API runs under a database role subject to row-level security. Workers set the user context before every query.
- The LLM is called only from the worker, receives text only, has no tools, and returns text only.
- Secrets live in a secret manager. Containers run as non-root with minimal permissions.
- Logs and metrics never contain statement contents or personal data.
- Details of each control are in `RULES.md`. A threat model document will cover attackers, entry points and worst-case outcomes.

## 8. Deployment

- **Local:** Docker Compose runs API, worker, beat, PostgreSQL, Redis, MinIO and MLflow.
- **Cloud (AWS):** ECS Fargate for API and workers, RDS for PostgreSQL, S3 for storage, ElastiCache for Redis, CloudFront for the frontend, Secrets Manager for secrets. Infrastructure is defined in Terraform.
- **CI/CD:** GitHub Actions runs lint, tests, dependency audit and secrets scan, builds images and deploys on merge to main.

## 9. Key decisions

| Decision | Reason |
|---|---|
| Modular monolith | Fastest path for one builder, and easier to explain |
| Python everywhere | One language across API, data, ML and workers |
| Celery with Redis | Widely used in industry, supports scheduled jobs, one tool for both |
| PostgreSQL row-level security | Isolation holds even if application code has a bug |
| Delete raw files after parsing | Reduces privacy exposure and storage cost |
| LLM with no tools | Limits prompt-injection damage to a bad sentence, not an action |
| Rule baseline before ML | Proves whether the model adds value |

## 10. Open items

- Which two bank statement formats come first.
- Whether to add `pgvector` retrieval later, or keep explanation context in plain SQL.
- Final AWS region and account.
