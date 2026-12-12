# TDD
Write an acceptance case first. Run it against the existing implementation; verify the failure is for the expected behavior. Commit red, then implement, run and commit green. Refactor only when justified. Integration tests must use temporary on-disk SQLite databases. Test boundaries, rollback and concurrent requests.
