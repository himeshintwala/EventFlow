# Coding standards

- Keep functions focused and names descriptive. Prefer simple functions and modules to unnecessary classes or layers.
- Use Pydantic input models at the API boundary, explicit response fields and consistent HTTP statuses. Never expose passwords, hashes, tokens or raw sensitive validation inputs.
- Use parameterized SQL. Inventory reads and writes that must be atomic belong in the same transaction. Use integer paise and UTC timestamps internally.
- Keep React UI components focused on presentation, input and feedback. Treat the server as the source of truth, use accessible labels and keyboard controls, and show useful errors and empty/loading states.
- Prefer a failing behavior test before a change. Test boundary conditions, permissions, database persistence and concurrent operations. Refactor only with a passing suite.
- Run pytest, coverage, Ruff, npm test, ESLint and the production build before release. Commit real results, never estimated ones. Follow the AI co-author and complete-session rules in AGENTS.md.
