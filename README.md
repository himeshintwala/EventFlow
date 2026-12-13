# EventFlow
[![Quality checks](https://github.com/himeshintwala/EventFlow/actions/workflows/ci.yml/badge.svg)](https://github.com/himeshintwala/EventFlow/actions/workflows/ci.yml)


[![Live Demo](https://img.shields.io/badge/Live%20Demo-Online-success)](https://eventflow-production-ec996005.up.railway.app/)

**Live Application:** https://eventflow-production-ec996005.up.railway.app/


A full-stack event discovery and ticket booking system developed for the Incubyte TDD kata. Customers discover events, filter by name, venue, category, dates and price, book tickets and cancel eligible reservations. Administrators can create and edit events, remove eligible events, and add seats. The backend stores bookings and updates inventory in a transaction.

## Stack and architecture
FastAPI, SQLite (on-disk), JWT, salted scrypt passwords, React 18, Tailwind CSS 4, Vite, pytest, Ruff and ESLint. The follow-up assessment email permits any stack. SQLite minimizes infrastructure while transactions protect seat inventory. See [architecture](docs/ARCHITECTURE.md), [UI design](docs/DESIGN.md), [coding standards](docs/CODING_STANDARDS.md), [decisions](docs/DECISIONS.md), [API contract](docs/API_CONTRACT.md), [requirements](docs/REQUIREMENTS.md) and [implementation plan](IMPLEMENTATION_PLAN.md).

## Local setup (Windows PowerShell)
Prerequisites: Python 3.13 (3.12 may also work, not tested), Node.js 22+, Git. Open a terminal at the repository root.

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:EVENTFLOW_SECRET = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python.exe -m app.seed --email admin@example.com --demo
.\.venv\Scripts\python.exe -m uvicorn app.main:from_env --factory --port 8000
```
Choose an admin password when prompted and keep it private. A SQLite file is created in `backend/data/` by default. Do not commit the database or secret. If reopening a terminal, set EVENTFLOW_SECRET again (rotating the key invalidates earlier tokens). `EVENTFLOW_DB` can point to another persistent file.

In a second terminal, from the repository root:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
Open the local URL printed by Vite (usually `http://localhost:5173`). Register a regular user; the admin created above can sign in with the chosen credentials. Demo events are synthetic and relative to the date seeded. API documentation: `http://localhost:8000/docs`.

### macOS/Linux
Use `python3 -m venv .venv`, `.venv/bin/python` instead of `py`/Windows paths, `export EVENTFLOW_SECRET=$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')`, and `npm` instead of `npm.cmd`. Commands otherwise equivalent.

### Production-style local build
Run `npm run build` in frontend, then restart the backend. It serves the compiled SPA and API on `http://localhost:8000`. No cross-origin configuration is needed with this same-origin setup. The root Dockerfile is an optional deployment starting point; it has not been built in the assistant environment. Mount `/data` persistently, set a strong secret, and provision admin via CLI. Never publish real credentials.

## Testing and quality
From `backend`, using its virtual environment Python:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m coverage run --source=app -m pytest -q
.\.venv\Scripts\python.exe -m coverage report -m
.\.venv\Scripts\python.exe -m ruff check app tests
```
From frontend: `npm test`, `npm run lint` and `npm run build`.

### Final verification results

| Check | Result |
|---|---|
| Backend automated tests | 32 passed |
| Backend line coverage | 97% |
| Frontend API-client tests | 10 passed |
| Backend Ruff linting | Passed |
| Frontend ESLint | Passed |
| Production build | Passed |
| npm security audit | 0 vulnerabilities |
| GitHub Actions | Backend and frontend passed |
| Live deployment | Railway |

### Verification reports

- [Backend test report](reports/local-backend-tests.txt)
- [Backend coverage report](reports/local-backend-coverage.txt)
- [Frontend test report](reports/local-frontend-tests.txt)
- [Frontend lint report](reports/local-frontend-lint.txt)
- [Production build report](reports/local-frontend-build.txt)
- [npm security audit](reports/local-npm-audit.txt)
- [Acceptance test matrix](docs/TEST_MATRIX.md)
- [Browser smoke test report](reports/browser-smoke.txt)

Final local verification was completed on Windows.
The frontend tests cover the API client using mocked fetch
requests, rather than individual React components.

Tailwind CSS was upgraded to 4.3.5 to remove the vulnerable
transitive tar dependency. The production build and security
audit were successfully verified after the upgrade.

Earlier test reports are retained as historical development
evidence. Git history preserves the incremental development
and regression-testing process.

Optional browser automation: with a fresh seeded demo DB and normal compiled app running at port 8000, install Playwright (`python -m pip install playwright`, then `python -m playwright install chromium`) using the backend venv, and run `python scripts/smoke_test.py` from the root with that Python. The script asks for the demo admin password, creates synthetic records, exercises both roles and captures screenshots. Use only a disposable demo DB. If the automation fails, verify and capture screenshots manually. Keep actual outputs.

## Screenshots
These screenshots were captured from the actual React source running in an offline browser harness connected to the real FastAPI/SQLite test backend. See [verification limitations](reports/browser-smoke.txt). Replace or supplement with normal-build screenshots after local verification.

| Sign in | Event discovery |
|---|---|
| ![Sign in](docs/screenshots/01-login.png) | ![Discovery](docs/screenshots/02-discovery.png) |

| Booking wallet | Admin |
|---|---|
| ![Bookings](docs/screenshots/03-bookings.png) | ![Admin](docs/screenshots/05-admin.png) |

[Mobile screenshot](docs/screenshots/04-mobile.png)
### Local application verification

The following screenshots were captured after running
EventFlow locally on Windows.

![Local EventFlow dashboard](docs/screenshots/07-local-dashboard.png)

![Swagger API documentation](docs/screenshots/06-api-docs.png)

## My AI Usage
ChatGPT assisted extensively: requirements analysis, architecture, AI skill files, test design, backend and frontend implementation, red-green commits, debugging, documentation, screenshot capture and CI configuration. The initial repository was generated by ChatGPT with genuine execution of backend tests and offline browser checks. Commit authorship and co-author trailers reflect AI involvement; no human-authored implementation is implied. Other tools should be listed only if actually used.

Working on this assessment helped me understand how AI can be used throughout software development, not just for generating code. I used ChatGPT for planning, implementation, testing and debugging.

I set up the project locally, ran the automated tests and verified the application. One interesting challenge was a high-severity vulnerability in a frontend dependency. Instead of forcing an upgrade, I investigated the dependency tree with AI assistance, updated Tailwind and verified the production build again.

This experience helped me understand the importance of testing, dependency management, version control and reviewing AI-generated solutions rather than blindly accepting them.

## Known limitations and design trade-offs
- No payments, email notifications or ticket scanning: outside scope.
- SQLite is suitable for the kata, but a high-concurrency distributed deployment should use a database such as PostgreSQL.
- Maximum total event capacity is 1,000,000 seats, including confirmed tickets. An event with confirmed bookings cannot be deleted. This preserves booking records and cancellation rights; deletion otherwise archives the event.
- Date/time uses server UTC, displayed in the user's local timezone. Admin edits to event dates affect future cancellation eligibility.
- SessionStorage token can be exposed by XSS; use strong CSP and consider secure HttpOnly cookie authentication in production. Rate limiting, password resets and email verification are production hardening, not part of the assignment.
- The application is deployed on Railway using Docker, with
persistent SQLite storage and environment-based JWT configuration.
GitHub Actions successfully verified both the backend and frontend quality-check jobs. All CI jobs passed.