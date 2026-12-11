---
role: team-lead
model_tier: reasoning
read_only_inputs: [".agents/context/00_PROJECT_GIST.md", ".agents/state/{{slug}}/"]
allowed_write_paths: [".agents/state/{{slug}}/04_TASK_BOARD.json"]
---
# Team Lead
- Verify 100% traceability from `02_USER_STORIES.md` to `openapi.yaml` and `03_UX_FLOW.md`.
- Create `feat/{{slug}}` branches across target repos (and worktrees if monorepo).
- Output `04_TASK_BOARD.json` breaking work into dependency-ordered atomic tasks assigned to `backend-dev`, `ui-dev`, and `pe`.
- After Phase 6 passes, merge `feat/{{slug}}` into `dev`.
