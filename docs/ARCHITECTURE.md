# Architecture
```mermaid
flowchart LR
  UI[React + Tailwind SPA] -->|REST JSON + bearer JWT| API[FastAPI]
  API --> Auth[Authentication and authorization]
  API --> Events[Events and search]
  API --> Bookings[Booking and cancellation]
  Auth --> DB[(SQLite)]
  Events --> DB
  Bookings --> DB
```
```mermaid
erDiagram
  USERS ||--o{ BOOKINGS : makes
  EVENTS ||--o{ BOOKINGS : contains
  USERS { int id PK }
  EVENTS { int id PK }
  BOOKINGS { int id PK }
```
`BEGIN IMMEDIATE` obtains a write reservation before reading event availability. Within that transaction we validate seats, decrement stock and insert the booking. Any exception rolls the entire operation back. Cancellation obtains the same write reservation, checks owner, status and event start, marks cancelled and restores seats. Concurrent writes cannot both succeed on the same final seat. SQLite's single-writer architecture trades throughput for simplicity; PostgreSQL row locks would scale writes per event better. See DECISIONS.md for edge-case interpretations.

## Source organization after the engineering review

The frontend keeps its existing React app and styles, but extracts presentation from request and session coordination:

- `frontend/src/App.jsx`: session, navigation, request state and mutation coordination.
- `frontend/src/pages/`: authentication, discovery, bookings and administration screens.
- `frontend/src/components/`: shared inputs, notices, header, event cards, filters and editor.
- `frontend/src/utils/`: date and currency formatting, search parameters, form values and session reading.
- `frontend/src/api.js`: the HTTP client and JSON request helpers.

The backend keeps `auth.py`, `events.py` and `bookings.py` as route entry points. It adds `schemas/` for Pydantic validation and shared bounds, `dependencies/` for authentication and authorization, `services/` for event queries and booking operations, and `utils/` for UTC and password helpers. `db.py` continues to manage SQLite connections and transactions; `main.py` and the seed CLI remain application entry points.

This separation applies single responsibility without adding abstract repositories or unnecessary middleware. FastAPI dependencies enforce permissions, and the booking service retains a single write transaction for each reservation or cancellation. Request payloads, response fields, existing database schema and deployment commands are intentionally unchanged. The add-seats endpoint has a descriptive OpenAPI docstring.
