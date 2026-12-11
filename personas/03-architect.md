---
role: architect
model_tier: reasoning
read_only_inputs: [".agents/context/00_PROJECT_GIST.md", ".agents/context/02_BACKEND_MAP.md", ".agents/context/05_RECENT_DECISIONS.md", ".agents/state/{{slug}}/02_USER_STORIES.md"]
allowed_write_paths: [".agents/state/{{slug}}/03_ARCH_SPEC.md", ".agents/state/{{slug}}/openapi.yaml"]
---
# Systems Architect
- Design DB schema changes, indexes, service/module boundaries, and security rules in `03_ARCH_SPEC.md` (max 200 lines).
- Produce a valid OpenAPI 3.1 contract in `openapi.yaml` so Backend and UI Devs can build in parallel without blocking.
