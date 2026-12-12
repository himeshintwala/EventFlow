# Final audit

Scope: the original Event Ticket Booking System kata, the follow-up email allowing any tech stack, the placement talk guidance on specifications, test-first development and AI transparency, and the project's coding standards and implementation plan.

| Area | Result / evidence |
|---|---|
| All 11 required routes | Implemented; see API_CONTRACT.md and backend tests |
| Required event and booking fields | Persistent SQLite schema and response serializers |
| Unique event codes | Create/update conflict tests |
| Ticket counts, inventory and start time | Invalid quantity, past event, concurrency and rollback tests |
| Booking owner, historical price, cancellation | Booking and cancellation tests |
| Admin authorization | Protected endpoint tests and seed tests |
| User and admin UI | Offline browser smoke report and screenshots; normal React/Vite verification pending |
| Git and TDD | Actual red/green commits, with AI co-author trailers |
| AI skills, specifications, design, coding standards | AGENTS.md, .ai/skills/, docs/, IMPLEMENTATION_PLAN.md |
| Test evidence | 31 backend tests, 97% backend line coverage; 5 frontend API-client tests; offline browser smoke pass |
| CI and live deployment | CI configured; hosted run and optional deployment not verified |
| Full AI histories and candidate reflection | Pending candidate action; mandatory before submitting |

## Regressions found and fixed during the audit
- Adding seats must consider both available and already-booked seats when enforcing total capacity.
- Resource IDs outside SQLite's integer range are validation errors, not server crashes.
- Network failures and non-JSON gateway errors need useful UI messages.
- Repeated admin provisioning must normalize the email before checking for an existing account.

These cases were tested before the fixes, then rerun. Commit history preserves the sequence. No fabricated tests or human authorship claims are included. The application is AI-assisted; the candidate must review it, understand it and disclose actual contributions. Bee was suggested in the talk but was not used in this repository. Do not claim otherwise.

## Remaining checks
The package registry was unreachable (DNS failure), and Ruff is unavailable in the development environment. Normal React 18/Vite build, ESLint, Ruff, dependency lockfile and hosted CI remain unverified. The offline browser harness used locally available React 16 with a compatibility shim and the real FastAPI TestClient; it is not a substitute for testing the normal HTTP deployment. The screenshots are labelled accordingly. Live deployment is optional. Complete chat histories and the personal reflection must be supplied by the candidate. No assessment submission has been made.
