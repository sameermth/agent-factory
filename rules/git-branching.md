# Multi-Repo & Monorepo Branching Rules
1. Check `.agents/context/00_PROJECT_GIST.md` for all target repositories/directories.
2. Every touched repository MUST use the identical branch name: `feat/<slug>` (from `dev`) or `hotfix/<slug>` (from `main`).
3. If working in a single monorepo, Team Lead creates isolated worktrees under `.worktrees/<slug>-be`, `.worktrees/<slug>-fe`, `.worktrees/<slug>-infra`. If separate repo directories exist, each role works directly in its repo on `feat/<slug>`.
4. Promotion order: `infra` -> `backend` -> `frontend` across `dev` -> `uat` -> `main` (with identical release tag `vX.Y.Z`).
5. Never run `git push --force`, `git reset --hard`, or `--no-verify`.
