# Git and delivery

## Before a change
- Check `git status` and recent commits. Work from the existing repository, preserving its genuine history.
- Read the specification and plan; separate unrelated changes into reviewable commits. Prefer a branch for risky refactors.
- Do not reset, force-push, squash or rewrite shared history to hide errors or fabricate development evidence.

## Commit discipline
- For new behavior or a defect, observe a failing test before the implementation when feasible; commit meaningful red and green steps with accurate descriptions.
- For a behavior-preserving refactor, start from green tests, keep behavior stable and rerun the suite. A passing characterization test is not a fabricated red phase.
- Use descriptive subjects such as `test:`, `fix:`, `refactor:`, `docs:` and `ci:`. Explain the reason and verification in the body.
- Include the actual AI tool as co-author for every AI-assisted commit; follow the assessment's two-empty-line separator before the trailer.
- Inspect `git diff --cached` before committing. Never commit secrets, local databases, virtual environments or installed dependency directories.

## Delivery
- Preserve dependency lockfiles, genuine test reports and full assessment-related AI conversation records in their required format, with only permitted privacy redactions or documented organizer approval for alternatives.
- Verify the remote branch, GitHub Actions, live demo and repository access after publication. Use a full verified Git bundle if that submission method is chosen.
- Do not report a successful deployment, test run or reviewer approval until the evidence exists.
