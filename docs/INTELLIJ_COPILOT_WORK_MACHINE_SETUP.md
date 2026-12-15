# Work-Machine Setup Guide: Enterprise 12-Agent Orchestration in IntelliJ IDEA + GitHub Copilot

This guide walks through setting up the **Google / Amazon / Netflix / Rubrik-grade Principal Engineering Orchestration** natively inside **IntelliJ IDEA** using **GitHub Copilot Agent Mode** and configurable multi-model routing.

---

## 1. Install `~/.agent-factory` on Your Work Machine

Copy or clone `~/.agent-factory` to `$HOME/.agent-factory` (macOS/Linux) or `%USERPROFILE%\.agent-factory` (Windows), and add `bin/` to `PATH`:

```bash
# macOS / Linux (~/.zshrc or ~/.bashrc)
export AGENT_FACTORY_HOME="$HOME/.agent-factory"
export PATH="$AGENT_FACTORY_HOME/bin:$PATH"
```

Zero external Python packages (`pip`) are required — both `validate-gate.py` and `render-intellij-copilot.py` use **Python 3.9+ standard library only** so they run cleanly behind corporate firewalls/proxies.

---

## 2. Configure Your GitHub Copilot Models (`~/.agent-factory/config/models.yaml`)

Because GitHub Copilot adds and retires models frequently, **personas never hardcode model names**. Instead, edit `~/.agent-factory/config/models.yaml`:

```yaml
omit_model_frontmatter: false

active_tiers:
  deep_reasoning: "Claude Opus 4.6"      # Orchestrator (00), BA (02), Architect (03), Tech Lead (06)
  frontier_code: "Claude Sonnet 4.6"     # UX (04), SRE/PE (05), Backend (07), UI (08), SDET (10)
  adversarial_review: "GPT-5.4"          # Bar-Raiser (09) — MUST differ in vendor from frontier_code!
  fast_synthesis: "GPT-4.1"              # Product Owner (01), Release Manager (11)
```

- **When Copilot releases a new model:** Either edit `models.yaml` or run:
  ```bash
  python3 ~/.agent-factory/scripts/render-intellij-copilot.py \
    --set-tier frontier_code="Claude Sonnet 4.7" \
    --set-tier adversarial_review="o4" \
    --target /path/to/work-repo
  ```
- **If corporate Copilot policy forbids pinning `model:` in `.agent.md`:** Set `omit_model_frontmatter: true` in `models.yaml` (each `.agent.md` still embeds a `<!-- Capability Tier -->` header telling you which model tier to pick in the Copilot Chat dropdown).

---

## 3. Configure JetBrains GitHub Copilot MCP Servers

IntelliJ GitHub Copilot reads global MCP servers from:
- **macOS / Linux:** `~/.config/github-copilot/intellij/mcp.json`
- **Windows:** `%APPDATA%\github-copilot\intellij\mcp.json`

> **Important:** Unlike VS Code (`mcpServers`), JetBrains Copilot uses a top-level **`"servers"`** key:

```json
{
  "servers": {
    "jcodemunch": {
      "command": "uvx",
      "args": ["jcodemunch-mcp"]
    }
  }
}
```
*(You can also open this file in IntelliJ via **GitHub Copilot Chat → Tools/MCP icon → Configure MCP Servers**.)*

---

## 4. Bootstrap Any Work Repository (Single Repo or Multi-Repo Root)

From the root of your IntelliJ project (for multi-repo microservices, open a **parent workspace directory** in IntelliJ that contains `./backend`, `./frontend`, `./infra` as attached IntelliJ modules):

```bash
cd /path/to/work-project
init-project-agents --intellij
```

This generates:
1. `.agents/context/00_PROJECT_GIST.md` (+ `01..05` context maps) & `.agents/state/`
2. `.github/copilot-instructions.md` — Always-on Principal Engineering constitution
3. `.github/instructions/*.instructions.md` — Path-scoped rules (`backend`, `frontend`, `db-migrations`, `testing`) loaded only when touching matching file extensions
4. `.github/agents/00-orchestrator.agent.md` .. `11-rm.agent.md` — 12 Custom Agents selectable in IntelliJ Copilot Chat (**Agent mode dropdown**)
5. `.github/prompts/*.prompt.md` — 11 `/slash-commands` invokable in IntelliJ Copilot Chat
6. `.idea/runConfigurations/Agent__*.xml` — 4 one-click actions in IntelliJ's top Run toolbar (`Status`, `Validate Design Gate`, `Validate Pre-Release Gate`, `Re-Sync Copilot Models`)

> **Tip for Corporate Repos Where You Don't Want to Commit `.github/agents`:** Add `.github/agents/`, `.github/prompts/`, `.github/instructions/`, and `.agents/` to `.git/info/exclude` (local-only Git exclude — never touches the team's shared `.gitignore`!).

---

## 5. Day-to-Day Execution Flow Inside IntelliJ IDEA Copilot Chat

Switch GitHub Copilot Chat to **Agent** mode:

1. **Triage Brief:** Type `/00-triage-brief` + your feature/bug description -> classifies `T1` (`FAST_PATH`), `T2` (`STANDARD`), or `T3` (`ARCH_CRITICAL`) and initializes `.agents/state/<slug>/00_STATE.json`.
   - *(If `T1` small fix `<= 80 LOC`, simply run `/fast-path`, then `/06-bar-raiser-audit`, then `/07-sdet-verify`!)*
2. **Product & Domain Invariants:** Run `/01-po-prd` -> `/02-ba-stories` (`@SC-001..@SC-NNN` tagged Gherkin + `INV-xx` invariants).
3. **Design & Operational Readiness:** Run `/03-design-trio` -> generates `03_ARCH_SPEC.md`, `openapi.yaml`, `03_UX_FLOW.md`, `03_INFRA_SPEC.md`, runs `validate-gate.py design`, and stops at **Human Gate 1**.
4. **Tech Lead Task DAG:** Approve Gate 1, then run `/04-tech-lead-plan` -> validates 100% `@SC-xxx` traceability & disjoint parallel file ownership in `04_TASK_BOARD.json`.
5. **Parallel / Wave Build:** Run `/05-build-wave` (or select `@07-backend-dev` / `@08-ui-dev` directly in separate Copilot Chat tabs for parallel backend + frontend execution!).
6. **Adversarial Cross-Vendor Bar-Raiser:** Run `/06-bar-raiser-audit` (on `@09-bar-raiser`, which uses a **different model vendor** than Build Squad) -> produces `05_BAR_RAISER_REVIEW.json`. Must pass with `0` blocking findings.
7. **SDET Automated Verification:** Run `/07-sdet-verify` (`@10-sdet`) -> executes all `@SC-xxx` + tenant-isolation/idempotency tests -> `06_QA_REPORT.json` (`validate-gate.py qa`).
8. **Release & Closure:** Run `/08-release-prep` (stops at **Human Gate 2** before Prod) -> `/09-po-closure`.
