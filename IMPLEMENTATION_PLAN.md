# Implementation plan and delivery tracker

The initial specification and plan were committed before implementation. This tracker was expanded during the final audit to show the remaining work explicitly. See Git history for actual sequence and TDD evidence.

| Stage | Work | Verification | Status |
|---|---|---|---|
| 0 | Fresh repo, requirements, architecture, AI skills, Git rules | Initial specification commit | Done |
| 1 | Registration/login, password hashing, JWT, role checks | Auth tests | Done |
| 2 | Event CRUD, unique codes, search, add seats | Event API tests | Done |
| 3 | Book, price snapshot, own bookings, cancellation | Booking and concurrency tests | Done |
| 4 | Persistence, rollback, sensitive validation | Reliability tests | Done |
| 5 | React/Tailwind forms, discovery, booking wallet and admin | Offline browser smoke test | Done with normal-build verification pending |
| 6 | Capacity and resource-ID boundaries, network errors, seed repeatability | New red/green tests | Done |
| 7 | Documentation, screenshots, test evidence, CI and optional Docker | Repo audit | Done with listed limitations |

## Candidate handoff — mandatory before submission

- [ ] Clone the revised bundle into a fresh folder or update your existing clone without discarding local work.
- [ ] Read the specification, decisions, architecture, coding standards and the relevant source. Review the AI-authored commits and explain the booking transaction and cancellation rules.
- [ ] Install backend dependencies; run pytest, coverage and Ruff. Install frontend dependencies; run `npm test`, `npm run lint`, `npm run build`. Keep the lockfile.
- [ ] Run the normal app, exercise both roles and all filter types, verify sold-out/started-event behavior and inspect responsive layout. Replace/supplement offline screenshots with real normal-build screenshots and record actual output.
- [ ] Add every complete AI conversation in `prompts/` as permitted; redact only credentials, personal information and local paths. Complete the truthful personal reflection under `My AI Usage`.
- [ ] Commit actual changes and evidence with appropriate AI attribution. Verify the GitHub Actions run if pushing to GitHub.
- [ ] Optional: deploy with a persistent SQLite disk and private environment secret; verify public demo only if time permits.
- [ ] Submit a public repository or verified final bundle, any actual demo URL, resume and form answers. Verify reviewer access before the 13 December 2026, 10 PM IST deadline.
## Local verification — 12 December 2026

- Backend automated tests: 31 passed.
- Backend line coverage: 97%.
- Backend Ruff linting: passed.
- Frontend production build: passed.
- Tailwind CSS upgraded to 4.3.5.
- Vulnerable transitive tar dependency removed.
- npm security audit: zero vulnerabilities.
- Dependency lockfile generated and committed.
- Local application screenshots captured.
- README and AI usage reflection updated.

## Remaining delivery tasks

- Complete AI conversation history.
- GitHub publication.
- Hosted CI/CD verification.
- Live deployment (optional).
- Final assessment submission.
