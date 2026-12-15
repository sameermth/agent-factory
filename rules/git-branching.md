# Enterprise Multi-Repo, Monorepo & Zero-Downtime Branching Rules

1. **Repository Discovery:** Read `.agents/context/00_PROJECT_GIST.md` to identify all target repositories/directories and protected base branches (`main`, `sat`, `uat`, `dev` / `develop`).
2. **Branch Naming & Base:**
   - Standard work: `feature/<slug>` (or `feat/<slug>` per repo convention) cut from latest `origin/develop` (or `origin/dev`) — NEVER from `main`.
   - Urgent production hotfix: `hotfix/<slug>` cut from active `origin/release/*` or `origin/main`, back-merged to `develop` after production health verification.
   - During **Quiet Hours (Mon–Fri 09:00–19:00 IST)**: Reuse the single active `feature/*` branch in each touched Git repo and keep changes **uncommitted** until the evening/weekend flush.
3. **Parallel Worktree Isolation (Monorepo):** When multiple Build Squad agents edit disjoint modules simultaneously outside quiet hours in a monorepo, Tech Lead may provision isolated worktrees under `.worktrees/<slug>-be`, `.worktrees/<slug>-fe`, `.worktrees/<slug>-infra`.
4. **Zero-Downtime Promotion Order (Expand -> Code -> Contract):**
   - Never couple destructive schema changes (`DROP COLUMN`, `RENAME`, tightening `NOT NULL` without default) with application rollout in the same release.
   - Promote strictly in order: `infra` -> `backend (with additive DB expand migration)` -> `frontend` -> `(follow-up release: DB contract migration)` across `dev -> uat -> sat -> main` with immutable artifact digests (zero rebuild between UAT and Prod).
5. **Hard Safety Prohibitions:** Never run `git push --force`, `git reset --hard` on shared/uncommitted work, or `--no-verify`. Every change to protected branches lands via CI-verified Pull Request.
