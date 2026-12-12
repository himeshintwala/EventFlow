# REST API contract
Base path `/api`; protected endpoints expect `Authorization: Bearer <token>`. Responses use JSON except DELETE (204). Validation failures are 422 with clear `detail`; unauthenticated 401, forbidden 403, unknown resource 404, conflicts 409. Swagger UI is available at `/docs` on the backend.

| Method | Path | Request / response |
|---|---|---|
| POST | /auth/register | `{name,email,password}` → public user (201) |
| POST | /auth/login | `{email,password}` → `{token,user}` |
| POST | /events | Event fields (admin) → event (201) |
| GET | /events | Upcoming event array; admin can use `includePast=true` |
| GET | /events/search | name, venue, category, dateFrom, dateTo, minPrice, maxPrice; filters combine with AND |
| PUT | /events/{id} | Partial event details except seatsAvailable (admin) |
| DELETE | /events/{id} | Archive event (admin) if no confirmed bookings; 204 |
| POST | /events/{id}/book | `{tickets:2}` → confirmed booking (201) |
| POST | /events/{id}/add-seats | `{seats:50}` (admin) → updated event |
| GET | /bookings/me | Current user's bookings, including cancelled records |
| POST | /bookings/{id}/cancel | Owner only, no body required → cancelled booking |

Event object: `{id,code,name,venue,category,startsAt,ticketPrice,seatsAvailable}`. Maximum total capacity is 1,000,000 seats (available plus confirmed). Prices are INR numbers with up to two decimal places, stored as integer paise. `startsAt`, `dateFrom`, `dateTo` are ISO-8601 with timezone (e.g. `2027-01-05T18:00:00+05:30`). Search text is case-insensitive substring match. Event codes are case-insensitive exact unique identifiers.

Booking object: `{id,userId,eventId,eventName,eventCode,venue,startsAt,tickets,ticketPrice,totalPrice,bookedAt,status}`. Status `confirmed` or `cancelled`. Price is immutable at booking time, event name/venue/date reflect current event. Server time and database transactions enforce eligibility. Invalid requests never change inventory.
