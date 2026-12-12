# UI design

EventFlow is a small, responsive ticket-booking application. The green and neutral palette, category artwork, clear event prices and prominent availability indicators help users identify an event quickly without external images or unnecessary dependencies.

| Screen | Main interactions |
|---|---|
| Sign in / register | Labelled fields, password requirements, clear errors |
| Explore | Upcoming events, name/venue/category/date/price filters, choose ticket count, confirm booking |
| My bookings | Current and cancelled reservations, historical totals, cancel eligible tickets |
| Admin | Create/edit events, add seats, delete eligible events, view past events |

The interface refreshes data after mutations. It disables unavailable booking actions; the server also enforces eligibility if inventory or time changes after rendering. On smaller screens the event cards and forms wrap rather than requiring horizontal scrolling. Synthetic demo data is for testing only. The actual screenshots are under `docs/screenshots/`.
