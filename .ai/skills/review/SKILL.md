# Engineering review and clean code

## Review workflow
- Read requirements, design decisions, API contract, coding standards and tests before recommending changes.
- Identify the concrete risk or maintenance cost, affected files, smallest useful fix and verification plan.
- Prefer behavior-preserving extraction to wholesale rewrites. Preserve endpoint contracts, database schema and external setup commands unless a justified change is approved.
- Review staged changes with the human owner. Distinguish verified defects, suggestions, limitations and future work.

## Pragmatic SOLID principles
- Single responsibility: keep request validation, authorization, booking transactions and UI rendering in focused modules. Keep all steps of one atomic operation together.
- Open/closed: isolate formatting, search construction and validation policies so changes stay local. Do not invent speculative extension frameworks.
- Liskov substitution: where types or interfaces are used, preserve their contracts; do not introduce inheritance solely to demonstrate this principle.
- Interface segregation: pass only the data and actions a component needs. Keep API models focused on their specific operations.
- Dependency inversion: supply database paths and secrets through the application factory; use FastAPI dependencies for authorization. Extract interfaces only when there is a real alternate implementation or testing need.

## Readability and reliability
- Use descriptive domain names such as `reserve_tickets`, `cancel_booking`, `buildSearchPath` and `formatMoney`.
- Document why complex code is needed: UTC normalization, inclusive date ranges, price snapshots, atomic transactions and permission checks. Avoid comments that just repeat a line of code.
- Use parameterized SQL and explicit public response fields. Never expose password hashes or raw sensitive inputs.
- Preserve integer minor currency units, strict quantity validation, ownership checks and the shared capacity limit.
- Keep server-side authorization authoritative; use FastAPI dependencies rather than duplicating checks in every route or adding unnecessary global middleware.

## Release gate
- Review edge cases, regression tests, linting, production build and actual smoke-test results.
- Record trade-offs and unresolved limitations accurately; avoid speculative claims of security, coverage or production readiness.
