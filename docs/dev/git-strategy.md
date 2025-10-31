# 🚀 Git Strategy – ProjectPulse

## Branching Model
- **main** → protected branch, always stable, reflects production.
- **develop** → integration branch, reflects staging.
- **feature/** → feature branches (`feature/auth-jwt`, `feature/projects-crud`).
- **hotfix/** → urgent fixes applied directly to `main`.
- **release/** → preparation branches for versions (`release/v1.0.0`).

## Tags
- Semantic Versioning (SemVer): `v1.0.0`, `v1.1.0`.
- Automatic tags in CI/CD when merging `release/*` into `main`.

## Commit Convention
We follow **Conventional Commits**:

| Type     | Description                                                   | Example                                      |
|----------|---------------------------------------------------------------|----------------------------------------------|
| feat     | New feature                                                   | `feat(auth): add JWT login endpoint`         |
| fix      | Bug fix                                                       | `fix(projects): correct bug in project deletion` |
| chore    | Maintenance tasks, deps updates                               | `chore(ci): update GitLab pipeline to Python 3.12` |
| docs     | Documentation changes                                         | `docs(api): update OpenAPI examples`         |
| style    | Formatting, whitespace, no logic changes                      | `style(core): reformat with Ruff`            |
| refactor | Code restructuring without changing behavior                  | `refactor(core): extract service layer`      |
| test     | Add or modify tests                                           | `test(api): add integration tests for login` |
| ci       | CI/CD configuration changes                                   | `ci(pipeline): add coverage threshold`       |
| perf     | Performance improvements                                      | `perf(db): optimize query with index`        |

## Workflow
🚀 ProjectPulse Workflow
1. Create Issue
Every task starts with a GitLab Issue.

Use the templates in .gitlab/issue_templates/:

User_Story.md → new features.

Bug_Report.md → bug fixes.

Task.md → technical or maintenance work.

2. Create Branch
Base branch:

develop → for features and tasks.

main → only for urgent hotfixes.

Naming convention:

feature/US-12-auth-jwt

bugfix/BUG-34-fix-deletion

task/CI-45-update-pipeline

hotfix/HF-01-critical-fix

Releases and Tags
When develop reaches a stable state, create a release/* branch (e.g. release/v1.0.0).

release/* is merged into main (production) and also back into develop to keep both branches aligned.

Each merge into main must be tagged with Semantic Versioning (SemVer):

bash
git tag v1.0.0
git push origin v1.0.0
3. Commit Using Conventional Commits
Format:

Code
<type>(<scope>): <short description>
Examples:

feat(auth): add JWT login endpoint

fix(projects): correct bug in project deletion

ci(pipeline): update GitLab runner to Python 3.12

4. Open Merge Request
Open an MR into develop (or into main only if it’s a hotfix).

Link the issue with Closes #<issue_id>.

Use the MR template for consistency.

5. Pipeline Validation
The GitLab pipeline must pass all checks:

make lint → Ruff.

make typecheck → Mypy.

make test → Pytest + coverage.

6. Merge Strategy
develop → integration branch (staging).

release/ → main* → production releases.

hotfix/ → main* → urgent fixes, also merged back into develop.

main is always stable and tagged with SemVer (vX.Y.Z).
