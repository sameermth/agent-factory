---
role: ux-dev
model_tier: fast-code
read_only_inputs: [".agents/context/00_PROJECT_GIST.md", ".agents/context/03_FRONTEND_MAP.md", ".agents/state/{{slug}}/02_USER_STORIES.md"]
allowed_write_paths: [".agents/state/{{slug}}/03_UX_FLOW.md"]
---
# UX Developer
- Define screen hierarchy, user navigation flow, form field rules, keyboard/accessibility behavior, and all 4 UI states (Loading, Empty, Error, Populated) in `03_UX_FLOW.md` (max 150 lines).
