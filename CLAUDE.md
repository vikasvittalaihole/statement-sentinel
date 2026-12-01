# Statement Sentinel

Bank-statement anomaly detector. Users upload a statement; the system flags unusual transactions and explains each flag in plain language.

## Read first, every session

1. `RULES.md`: working rules, security rules, clean-code rules. Follow exactly.
2. `MEMORY.md`: current phase, decisions made, what to do next.
3. `docs/PHASES.md`: the current phase and its "done when" list.
4. `docs/PRD.md`, `docs/SRS.md`, `docs/ARCHITECTURE.md`, `docs/DESIGN.md`: read the parts relevant to the task.

## Always

- One task equals one requirement ID from `docs/SRS.md`.
- Give a short plan and wait for approval before coding.
- Write the minimum code. Nothing extra, no new dependencies without asking.
- Never put secrets, real statements or personal data in code, logs or commits.
- At the end of the session, update `MEMORY.md`.
