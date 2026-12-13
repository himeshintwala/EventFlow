# Frontend development

## Before editing
- Read the requirements, API contract and UI design. Confirm which roles and screens are affected.
- Preserve existing visible behavior, responsive layout, endpoint paths and payload keys during refactors.
- Prefer existing React and Tailwind facilities. Explain the need before adding dependencies.

## Responsibilities and structure
- `src/App.jsx` coordinates session, navigation, requests and shared feedback.
- `src/pages/` contains screen-level composition; `src/components/` contains reusable UI and focused forms.
- `src/utils/` contains pure formatting, date conversion and query construction, plus guarded session access.
- Keep `src/api.js` as the single HTTP client. Pass data and callbacks explicitly into components.
- Name components after what they display and handlers after the user's action. Extract a helper when it makes a complex transformation independently understandable or testable.

## Behavior and accessibility
- Treat backend inventory, prices and authorization as authoritative. Refresh after mutations; do not silently invent results or trust client validation alone.
- Keep loading, empty, error and success states distinguishable. Disable impossible or duplicate actions while requests are pending.
- Label form controls, preserve keyboard access and announce meaningful feedback using appropriate roles.
- Check narrow mobile layouts and desktop layouts; avoid horizontal overflow and inaccessible controls.
- Never log or expose credentials, JWTs or sensitive form inputs. Use synthetic demo data only.

## Verification
- Write tests for changed behavior; preserve existing tests during extraction. Cover empty filters, encoded search values, zero prices and local date boundaries.
- Run `npm test`, `npm run lint` and `npm run build`. Use `npm ci` with the committed lockfile for a clean installation.
- Smoke-test registration, login, search, booking, cancellation, admin actions and mobile layout against the normal build.
- Record actual outcomes, including any checks unavailable in the current environment. Do not call API-client tests full UI coverage.
