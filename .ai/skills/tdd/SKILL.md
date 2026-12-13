# Test-driven development

## Red, green, refactor
- Translate a requirement into an observable acceptance case before writing new behavior.
- Write a small failing test, run it, and verify the failure is caused by the missing behavior rather than broken setup.
- Implement the minimum useful change to satisfy the test. Run the focused test and then the relevant suite.
- Refactor only while the suite is green. For a pure extraction, characterize existing behavior first; do not intentionally break working code to fabricate a red phase.
- Keep tests independent, deterministic and readable; never weaken an assertion simply to pass.

## Backend cases
- Use temporary on-disk SQLite databases and the actual FastAPI application factory, not an in-memory replacement for transaction integration tests.
- Check unauthorized requests, admin-only operations, ownership, invalid IDs and quantities, and expired tokens.
- Verify exact public user fields and safe validation errors.
- For competing bookings assert both HTTP outcomes, remaining inventory and actual booking ownership. For concurrent cancellation assert restoration happens only once.
- Exercise rollback after an insert failure, historical prices after an edit, capacity limits including reserved seats, and persistence across application restart.

## Frontend cases
- Mock fetch for API-client tests. Verify bearer headers, JSON bodies, status codes, errors and empty responses.
- Test pure helpers directly, including inclusive date bounds, zero price and local date conversion.
- Exercise user and admin workflows against a normal browser build separately. Test mobile responsiveness and unavailable actions.

## Evidence and completion
- Run pytest, coverage and Ruff, then frontend tests, ESLint and build as appropriate. Rerun after a refactor.
- Capture real output in the reports folder and identify the revision/environment tested. Clearly mark unavailable checks.
- Commit meaningful test-first changes and actual refactors with appropriate AI co-authorship. Preserve complete history.
