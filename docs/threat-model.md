# Statement Sentinel: Threat Model

Version 0.1. Short on purpose. Review it at the end of each phase.

## 1. What we protect

| Asset | Why it matters |
|---|---|
| Uploaded statements and parsed transactions | Financial and personal data |
| User sessions and magic links | Account access |
| Secrets (database, S3, LLM keys) | Full system access |
| Model and prediction logs | Integrity of flags |
| LLM budget | Abuse costs money |

## 2. Who attacks

| Attacker | Goal |
|---|---|
| Other signed-in user | Read or change another user's data |
| Anonymous internet user | Take over accounts, abuse uploads, run up cost |
| Malicious statement file | Crash parsers, run code, inject text into the LLM |
| Compromised dependency or leaked secret | Gain access to systems |
| Curious insider or careless developer (me) | Real data or secrets leaking through logs or commits |

## 3. Entry points

Magic-link sign-in, file upload, API endpoints, statement text sent to the LLM, CSV export, container and cloud configuration, CI pipeline, dependencies.

## 4. Threats and mitigations

| # | Threat | Mitigation | Phase |
|---|---|---|---|
| T1 | User A reads user B's data (BOLA/IDOR) | Ownership check on every request, PostgreSQL row-level security, cross-user tests | 1 |
| T2 | Magic link stolen or reused | Single-use, 15-minute expiry, stored hashed, rate limited | 1 |
| T3 | Session theft (XSS, CSRF) | httpOnly Secure SameSite cookies, CSRF token, strict CSP | 1, 3 |
| T4 | Malicious or oversized upload | Content-type check, size limit, parse in worker with timeout, random storage name, reject archives and macros | 1, 2 |
| T5 | SQL injection | Parameterized queries or ORM only | 1 |
| T6 | Prompt injection through merchant names | Statement text treated as data, LLM has no tools, text-only output, explanations must cite source rows | 6 |
| T7 | Statement data left behind | Raw file deleted after parsing, deletion on request, retention period | 2 |
| T8 | Secrets leaked in code, logs or git | Env vars only, secrets scan in CI, `.env` ignored, no personal data in logs | 0 onward |
| T9 | Vulnerable dependency | Lockfiles, `pip-audit` and `npm audit` in CI, Dependabot | 0 onward |
| T10 | Brute force, scraping, LLM cost abuse | Rate limits, LLM spend cap, budget alert | 1, 6, 8 |
| T11 | CSV formula injection in exports | Prefix `=`, `+`, `-`, `@` cells | 9 |
| T12 | Poisoned feedback skews the model | Feedback only from the account owner, retrain only if the new model beats the current one | 7 |
| T13 | Internal services exposed | Only the API is public, database, Redis and MLflow stay private, non-root containers | 0, 8 |

## 5. Worst outcomes

1. One user's statements exposed to another user. Protected by T1.
2. Real statements leaked through logs, backups or git. Protected by T7 and T8.
3. A cloud account compromised through a leaked secret. Protected by T8 and T13.

## 6. Out of scope for version 1

Nation-state attackers, physical access to servers, and compromise of the user's own device or email account.

## 7. Review log

| Date | Change |
|---|---|
| 2026-12 | First version |