# Acceptance test traceability
| Behavior | Evidence |
|---|---|
| Registration, login, duplicate email, no privilege elevation | tests/test_auth.py |
| Protected APIs, admin-only management, unique code on create and update | tests/test_events.py |
| Upcoming events, text/category/price/date filters, invalid range | tests/test_events.py, tests/test_reliability.py |
| Update, add seats, delete, invalid input | tests/test_events.py |
| Valid booking, stored price, inventory | tests/test_bookings.py |
| Zero, negative, fractional, boolean, string, null, excessive tickets | tests/test_bookings.py |
| Past event, owner-only cancellation, repeat cancellation, restore seats | tests/test_bookings.py |
| Concurrent bookings and cancellations | tests/test_bookings.py |
| Persistent database restart, rollback, password redaction | tests/test_reliability.py |
| Total capacity and oversized identifiers | tests/test_reliability.py |
| Administrator provisioning and repeatable seed | tests/test_seed.py |
| Frontend API client: token/body, conflict, empty response, network and gateway errors | frontend/tests/api.test.js |
| UI registration/login, filter, book, history, cancel, mobile, admin CRUD and add seats | reports/browser-smoke.txt, scripts/smoke_test.py (normal build needs local rerun) |
