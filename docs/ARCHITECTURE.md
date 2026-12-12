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
