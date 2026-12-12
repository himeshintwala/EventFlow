# Test evidence
- backend-tests.txt: actual pytest output from the final coverage run.
- backend-coverage.txt: actual line coverage (includes seed CLI).
- frontend-tests.txt: actual Node test output for five API-client tests (mocked fetch, no React component coverage).
- browser-smoke.txt: actual browser interaction checks, with limitations explicitly noted.
- `python -m compileall -q app tests` completed successfully. Ruff and npm lint/build were not executed because required packages are not installed and network downloads are blocked in the assistant environment. GitHub Actions is configured, but no remote pipeline run is claimed.
