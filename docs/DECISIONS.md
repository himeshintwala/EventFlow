# Architecture and decisions
- Modular FastAPI application: auth, event, booking routes and database/security utilities. SQLite persists on disk and uses BEGIN IMMEDIATE transactions to serialize inventory changes. This is appropriate for the kata; a high-traffic multi-instance production service would use PostgreSQL.
- Integer paise internally; API price in INR with max two decimal places. Times are normalized to UTC. The server clock decides when an event has started.
- Event code trimmed and uppercased, globally unique including archived events. Delete archives events without confirmed bookings; reject deletion if confirmed bookings exist to preserve cancellation rights. Admin edits cannot change inventory; use add-seats. Total capacity (available plus confirmed seats) is capped at 1,000,000. Positive resource IDs must fit SQLite integers. Admins can see past events in management via includePast=true. Public discovery is authenticated. These are explicit interpretations of unspecified behavior.
- Registration always creates USER. Admin is provisioned by CLI; no public role elevation. Passwords use salted scrypt, JWT uses HS256 with a secret provided by environment, expires in 2 hours. In browser, token lives in sessionStorage; XSS risk remains and a production design should consider HttpOnly cookie/CSRF strategy.
- No payments, seat selection, microservices, or external services: outside assignment scope. UI uses INR based on local context.
- AI assistant generates initial repository and runs its tests; candidate must review, run on their machine, explain choices and add their own truthful reflections. Do not represent AI-authored work as manually written.
## Authentication timing trade-off

During an AI-assisted security review, I identified that failed
login attempts perform different amounts of work depending on
whether the email exists.

I decided to retain the current implementation because the
registration endpoint already reveals duplicate email addresses.

Consistent authentication responses and timing mitigation can
be considered together in a future security improvement.