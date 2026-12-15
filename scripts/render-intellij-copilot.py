#!/usr/bin/env python3
"""
Enterprise IntelliJ IDEA + GitHub Copilot Multi-Model Orchestration Renderer.
Compiles ~/.agent-factory/personas/*.md + ~/.agent-factory/config/models.yaml into:
  1. .github/copilot-instructions.md
  2. .github/instructions/*.instructions.md (path-scoped rules)
  3. .github/agents/*.agent.md (12 custom Copilot agents with configurable model routing)
  4. .github/prompts/*.prompt.md (11 slash-command workflow prompts for Copilot Chat)
  5. .idea/runConfigurations/Agent_*.xml (IntelliJ IDEA toolbar Run Configurations)

Zero external dependencies (Python 3.9+ stdlib only). Works on macOS, Linux, and Windows.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

FACTORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODELS_CFG = FACTORY_ROOT / "config" / "models.yaml"
PERSONAS_DIR = FACTORY_ROOT / "personas"

DEFAULT_TIERS = {
    "deep_reasoning": "Claude Opus 4.6",
    "frontier_code": "Claude Sonnet 4.6",
    "adversarial_review": "GPT-5.4",
    "fast_synthesis": "GPT-4.1",
}


def parse_models_config(cfg_path: Path) -> tuple[bool, dict[str, str]]:
    """Lightweight stdlib parser for config/models.yaml + env var overrides."""
    omit_model = False
    tiers = dict(DEFAULT_TIERS)
    if cfg_path.is_file():
        in_active = False
        for raw_line in cfg_path.read_text(encoding="utf-8").splitlines():
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("omit_model_frontmatter:"):
                val = stripped.split(":", 1)[1].split("#", 1)[0].strip().lower()
                omit_model = val in ("true", "yes", "1")
                in_active = False
                continue
            if stripped.startswith("active_tiers:"):
                in_active = True
                continue
            if not raw_line.startswith((" ", "\t")):
                in_active = False
            elif in_active and ":" in stripped:
                k, v = stripped.split(":", 1)
                k = k.strip()
                v = v.split("#", 1)[0].strip().strip('"').strip("'")
                if k in tiers and v:
                    tiers[k] = v

    for tier_key in list(tiers.keys()):
        env_val = os.environ.get(f"AGENT_MODEL_{tier_key.upper()}")
        if env_val and env_val.strip():
            tiers[tier_key] = env_val.strip()
    if os.environ.get("AGENT_OMIT_MODEL_FRONTMATTER", "").lower() in ("true", "1", "yes"):
        omit_model = True
    return omit_model, tiers


def update_models_config_tier(cfg_path: Path, updates: list[str]) -> None:
    text = cfg_path.read_text(encoding="utf-8")
    for item in updates:
        if "=" not in item:
            raise ValueError(f"Expected TIER=MODEL_NAME, got: {item}")
        key, val = item.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        pattern = re.compile(rf"^(\s*{re.escape(key)}\s*:\s*).*$", re.MULTILINE)
        if not pattern.search(text):
            raise ValueError(f"Unknown tier key '{key}' in {cfg_path}")
        text = pattern.sub(rf'\1"{val}"', text, count=1)
    cfg_path.write_text(text, encoding="utf-8")


def parse_persona(md_path: Path) -> tuple[dict[str, object], str]:
    content = md_path.read_text(encoding="utf-8")
    meta: dict[str, object] = {"id": md_path.stem}
    body = content
    if content.startswith("---\n"):
        end_idx = content.find("\n---\n", 4)
        if end_idx != -1:
            fm = content[4:end_idx]
            body = content[end_idx + 5 :].strip()
            for line in fm.splitlines():
                if ":" not in line:
                    continue
                k, v = line.split(":", 1)
                k = k.strip()
                v = v.strip()
                if v.startswith("[") and v.endswith("]"):
                    items = [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
                    meta[k] = items
                else:
                    meta[k] = v.strip('"').strip("'")
    return meta, body


def render_copilot_instructions(tiers: dict[str, str]) -> str:
    return f"""# Enterprise Principal Engineering Constitution (IntelliJ IDEA + GitHub Copilot)

You operate inside a state-driven Principal Engineering Organization modeled on **Google** (Design Docs & Readability), **Amazon** (Working Backwards, Ordered Tenets, Bar-Raiser, ORR), **Netflix** (Failure-Mode & Blast-Radius Isolation), and **Rubrik** (Zero-Trust Data Integrity, Idempotency & Determinism).

## Mandatory Operating Rules
1. **Context Discipline:** Always read `.agents/context/00_PROJECT_GIST.md` first. When executing a phase for `<slug>`, read ONLY the listed `read_only_inputs` for your active agent and write artifacts directly to `.agents/state/<slug>/`.
2. **Code Exploration:** Prefer MCP symbol tools (`jcodemunch` if configured) or targeted symbol/grep lookups over reading entire large files.
3. **3 Execution Tracks (`00_STATE.json`):**
   - `T1 (FAST_PATH)`: Small bugfix/refactor (`<= 80 LOC`, 0 schema/API/auth/money changes) -> `/fast-path`.
   - `T2 (STANDARD)`: Feature / endpoint / UI workflow -> Phases `1 -> 9`.
   - `T3 (ARCH_CRITICAL)`: DB migration, billing/ledger, AuthN/AuthZ/tenancy, distributed state, or hot path -> Full RFC + Expand/Contract DB + Failure Modes + Kill-Switch.
4. **Adversarial Separation of Duties:** Code authors (`@07-backend-dev`, `@08-ui-dev`) NEVER self-approve. `@09-bar-raiser` (mapped to `{tiers['adversarial_review']}`) and `@10-sdet` must both pass before release.
5. **Hard Gates:** Run `python3 ~/.agent-factory/scripts/validate-gate.py <design|plan|bar-raiser|qa|pre-release> --slug <slug>`. Stop at **Human Gate 1** (post-Phase 3) and **Human Gate 2** (pre-Prod cutover).
6. **Git & Quiet Hours (`Asia/Kolkata`):** If the directory has `.git`, enforce Mon–Fri `09:00–19:00` IST Quiet Hours (work on a single `feature/*` branch with **zero commits** and **zero GitHub writes**; queue issue specs only; commit fresh & open 1 PR after `19:00` IST). Never use `--no-verify` or `git push --force`.
"""


def render_path_instructions() -> dict[str, str]:
    return {
        "backend.instructions.md": """---
applyTo: "**/*.{java,kt,py,go,rs}"
---
# Backend Principal Engineering Standards
- Match `.agents/state/<slug>/openapi.yaml` 1:1 (status codes, validation bounds, pagination caps, error codes).
- Enforce tenant isolation (`organizationId` from verified auth token) and explicit RBAC on every entry point.
- Never hold `@Transactional` / DB transactions open across external HTTP, GSP, payment, queue, or LLM calls.
- Zero N+1 queries and zero unbounded `findAll()` on multi-tenant tables; use scaled `BigDecimal` (`HALF_UP`) for money/tax.
- Set explicit connect/read timeouts on outbound calls and ensure mutations are idempotent on retry.
""",
        "frontend.instructions.md": """---
applyTo: "**/*.{ts,tsx,js,jsx,css}"
---
# Frontend Staff Engineering Standards
- Type all API payloads strictly against `openapi.yaml`; avoid `any` casts and guard nullable arrays/fields.
- Implement all 6 resilience UI states: `Loading Skeleton`, `Empty`, `Populated`, `Field Validation Error`, `Degraded Retry`, and `In-Flight Double-Submit Lock`.
- Reuse shared design-system components and semantic CSS tokens (dark/light safe; zero `!important` hacks).
- Attach exact `data-testid` attributes from `03_UX_FLOW.md` and satisfy WCAG 2.2 AA keyboard/focus semantics.
""",
        "db-migrations.instructions.md": """---
applyTo: "**/{db,migrations,changelog,sql}/**/*.{sql,yml,yaml,xml}"
---
# Zero-Downtime Expand/Contract Migration Standards
- Every migration MUST be backward-compatible with currently running `N-1` application pods.
- Use additive Expand changes first (new tables, nullable columns, non-blocking indexes). Defer `DROP`/`RENAME` to a separate Contract release.
- Always include explicit `CHECK` constraints, composite tenant-leading indexes, and tested rollback SQL.
""",
        "testing.instructions.md": """---
applyTo: "**/{test,tests,cypress,e2e,playwright}/**"
---
# Staff SDET Verification Standards
- Map tests explicitly to `@SC-xxx` tags from `02_ACCEPTANCE.feature`.
- Include happy-path math assertions, cross-tenant `403/404` negative tests, idempotency duplicate-submit tests, and boundary validation tests.
- Never use arbitrary `sleep()` timers in E2E tests; await deterministic network aliases or DOM predicates.
- Never modify production code while operating in SDET mode.
""",
    }


def render_agent_file(meta: dict[str, object], body: str, omit_model: bool, tiers: dict[str, str]) -> str:
    agent_id = str(meta.get("id", "agent"))
    display_name = str(meta.get("display_name", agent_id))
    description = str(meta.get("description", "Enterprise specialist agent."))
    tier_key = str(meta.get("model_tier", "frontier_code"))
    resolved_model = tiers.get(tier_key, tiers["frontier_code"])
    tools = meta.get("copilot_tools", ["read", "edit", "search"])
    ro_inputs = meta.get("read_only_inputs", [])
    rw_paths = meta.get("allowed_write_paths", [])

    tools_yaml = ", ".join(f'"{t}"' for t in tools) if isinstance(tools, list) else '"read", "search"'
    lines = [
        "---",
        f'name: "{display_name}"',
        f'description: "{description}"',
        f"tools: [{tools_yaml}]",
    ]
    if not omit_model:
        lines.append(f'model: "{resolved_model}"')
    lines.append("---")
    lines.append("")
    lines.append(f"<!-- Capability Tier: {tier_key} | Configured Model: {resolved_model} -->")
    lines.append("")
    lines.append("## Context & Write-Boundary Contract")
    lines.append(f"- **Read-Only Inputs:** `{', '.join(ro_inputs) if isinstance(ro_inputs, list) else ro_inputs}`")
    lines.append(f"- **Allowed Write Paths:** `{', '.join(rw_paths) if isinstance(rw_paths, list) else rw_paths}`")
    lines.append("- **Output Discipline:** Write artifacts directly to `.agents/state/<slug>/` and reply in chat with a max 4-line status summary.")
    lines.append("")
    lines.append(body)
    lines.append("")
    return "\n".join(lines)


def render_prompts() -> dict[str, str]:
    return {
        "00-triage-brief.prompt.md": """---
description: "Triage a new feature/bug brief into T1/T2/T3 and initialize .agents/state/<slug>/00_STATE.json"
---
Act as `@00-orchestrator` (read `~/.agent-factory/personas/00-orchestrator.md` and `.agents/context/00_PROJECT_GIST.md`).
1. Derive a concise kebab-case `<slug>` from the user's brief and classify complexity into `T1` (`FAST_PATH`), `T2` (`STANDARD`), or `T3` (`ARCH_CRITICAL`).
2. Run `python3 ~/.agent-factory/scripts/validate-gate.py init --slug <slug> --track <T1|T2|T3> --title "<Title>"`.
3. Output a 4-line summary stating `<slug>`, chosen track + rationale, Quiet-Hours status, and the exact next agent/slash-prompt to invoke.
""",
        "01-po-prd.prompt.md": """---
description: "Phase 1: Generate Working-Backwards 01_PRD.md with Ordered Tenets & AC-xx criteria"
---
Act as `@01-po` (follow `.github/agents/01-po.agent.md`). Read `.agents/context/00_PROJECT_GIST.md` and `.agents/context/01_DOMAIN_GLOSSARY.md`.
Write `.agents/state/<slug>/01_PRD.md` for the active `<slug>` including Working-Backwards outcome, Ordered Tenets, Non-Goals, SLIs/SLOs, and `AC-01..AC-NN`. Return a max 4-line summary.
""",
        "02-ba-stories.prompt.md": """---
description: "Phase 2: Generate formal domain invariants, state matrix & @SC-xxx Gherkin scenarios"
---
Act as `@02-ba` (follow `.github/agents/02-ba.agent.md`). Read `01_PRD.md` for the active `<slug>`.
Write `.agents/state/<slug>/02_USER_STORIES.md` (with `INV-xx` invariants, state-transition table, RBAC/tenant matrix) and `.agents/state/<slug>/02_ACCEPTANCE.feature` (with `@SC-001..@SC-NNN` covering happy, cross-tenant negative, idempotency, and boundary cases). Return a max 4-line summary.
""",
        "03-design-trio.prompt.md": """---
description: "Phase 3: Produce Architecture RFC + OpenAPI 3.1 + UX Flow + SRE ORR and validate Human Gate 1"
---
Execute Phase 3 Design Trio sequentially with strict role boundaries for `<slug>`:
1. As `@03-architect`: write `03_ARCH_SPEC.md` (Alternatives, Zero-Downtime Expand/Contract DB, Idempotency/Transactions, Failure-Mode Table, STRIDE) and `openapi.yaml`.
2. As `@04-ux-dev`: write `03_UX_FLOW.md` (Component hierarchy, 6 UI resilience states, WCAG 2.2 AA, `data-testid` contract table).
3. As `@05-pe`: write `03_INFRA_SPEC.md` (Kill-switch/flags, Golden Signals observability, IAM/secrets, <5m rollback runbook).
4. Run `python3 ~/.agent-factory/scripts/validate-gate.py design --slug <slug>` and fix any missing sections until `GATE PASSED`.
5. **HUMAN GATE 1:** Present a 6-bullet executive summary and STOP for user approval before Phase 4.
""",
        "04-tech-lead-plan.prompt.md": """---
description: "Phase 4: Audit 100% @SC-xxx traceability, prepare working branch, and emit 04_TASK_BOARD.json"
---
Act as `@06-team-lead` (follow `.github/agents/06-team-lead.agent.md`) for `<slug>`.
1. Verify Human Gate 1 was approved by the user.
2. Audit 100% traceability across `01_PRD.md` -> `02_ACCEPTANCE.feature` -> `openapi.yaml` -> `03_UX_FLOW.md`.
3. Prepare the working `feature/*` branch per `~/.agent-factory/rules/git-branching.md` and Quiet-Hours rules.
4. Write `.agents/state/<slug>/04_TASK_BOARD.json` with disjoint `target_files` per wave, then run `python3 ~/.agent-factory/scripts/validate-gate.py plan --slug <slug>`.
""",
        "05-build-wave.prompt.md": """---
description: "Phase 5: Execute Backend, Frontend, and SRE tasks from 04_TASK_BOARD.json"
---
Execute Phase 5 Build tasks from `.agents/state/<slug>/04_TASK_BOARD.json` for `<slug>` (or the specific task ID requested by the user):
- Follow `.github/agents/07-backend-dev.agent.md` for backend tasks, `.github/agents/08-ui-dev.agent.md` for UI tasks, and `.github/agents/05-pe.agent.md` for infra tasks.
- Run each task's `verification_cmd` locally until green and update task status in `04_TASK_BOARD.json`. Do NOT `git commit` during Mon–Fri `09:00–19:00` IST Quiet Hours.
""",
        "06-bar-raiser-audit.prompt.md": """---
description: "Phase 6: Run Adversarial Cross-Model Security & Principal Code Review (05_BAR_RAISER_REVIEW.json)"
---
IMPORTANT: Switch the Copilot model picker to your **Adversarial Review** model (different vendor from Build Squad) or invoke `@09-bar-raiser`.
Inspect `git status` and `git diff` against `03_ARCH_SPEC.md`, `openapi.yaml`, and `03_UX_FLOW.md` using the 10-point Bar-Raiser checklist.
Do NOT edit source code. Write `.agents/state/<slug>/05_BAR_RAISER_REVIEW.json` and run `python3 ~/.agent-factory/scripts/validate-gate.py bar-raiser --slug <slug>`.
""",
        "07-sdet-verify.prompt.md": """---
description: "Phase 7: Write & execute @SC-xxx automated tests and validate 06_QA_REPORT.json"
---
Act as `@10-sdet` (follow `.github/agents/10-sdet.agent.md`) for `<slug>`.
1. Confirm `validate-gate.py bar-raiser --slug <slug>` passed.
2. Write/update automated tests covering 100% of `@SC-xxx` scenarios in `02_ACCEPTANCE.feature` (happy, cross-tenant 403/404, idempotency, boundary). Never edit production code.
3. Execute test suites, write `.agents/state/<slug>/06_QA_REPORT.json`, and run `python3 ~/.agent-factory/scripts/validate-gate.py qa --slug <slug>`.
""",
        "08-release-prep.prompt.md": """---
description: "Phase 8: Run pre-release gate, enforce Quiet-Hours policy, write 07_RELEASE_NOTES.md, and stop at Human Gate 2"
---
Act as `@11-rm` (follow `.github/agents/11-rm.agent.md`) for `<slug>`.
1. Run `python3 ~/.agent-factory/scripts/validate-gate.py pre-release --slug <slug>`.
2. Write `.agents/state/<slug>/07_RELEASE_NOTES.md` and `.agents/state/<slug>/07_DEPLOY_AUDIT.json`.
3. If Quiet Hours are active, queue the issue spec for the 19:00 IST flush and stop. Otherwise promote `dev -> uat -> sat` and STOP at **Human Gate 2** before `main` cutover.
""",
        "09-po-closure.prompt.md": """---
description: "Phase 9: Audit production delivery vs PRD, refresh .agents/context maps, and write 08_STORY_CLOSURE.md"
---
Act as `@01-po` (Phase 9 Closure in `.github/agents/01-po.agent.md`) for `<slug>`.
Verify `07_DEPLOY_AUDIT.json` and `06_QA_REPORT.json` against every `AC-xx` in `01_PRD.md`, update `.agents/context/` maps if architecture/routes changed, and write `.agents/state/<slug>/08_STORY_CLOSURE.md`.
""",
        "fast-path.prompt.md": """---
description: "Track T1 Fast-Path for small bugfixes/refactors (<= 80 LOC, no DB/OpenAPI/Auth/Money changes)"
---
Execute Track `T1 (FAST_PATH)` for `<slug>`:
1. Initialize `00_STATE.json` (`--track T1`) and write concise `01_PRD.md` (`AC-01` + tenets), `02_USER_STORIES.md` (`INV-01`), and `02_ACCEPTANCE.feature` (`@SC-001` regression + negative case).
2. Implement the minimal fix on the active `feature/*` branch (uncommitted if Quiet Hours) and run local build + unit tests.
3. Stop and prompt the user to run `/06-bar-raiser-audit` (on the adversarial model) followed by `/07-sdet-verify`.
""",
    }


def render_intellij_run_configs() -> dict[str, str]:
    factory_scripts = "~/.agent-factory/scripts"
    return {
        "Agent__1_Status_Dashboard.xml": f"""<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="Agent: 1 · Story Status &amp; Quiet-Hours Check" type="ShConfigurationType">
    <option name="SCRIPT_TEXT" value="python3 {factory_scripts}/validate-gate.py status --slug &quot;$AGENT_SLUG&quot;" />
    <option name="INDEPENDENT_SCRIPT_PATH" value="true" />
    <option name="SCRIPT_PATH" value="" />
    <option name="SCRIPT_OPTIONS" value="" />
    <option name="INDEPENDENT_SCRIPT_WORKING_DIRECTORY" value="true" />
    <option name="SCRIPT_WORKING_DIRECTORY" value="$PROJECT_DIR$" />
    <option name="EXECUTE_IN_TERMINAL" value="true" />
    <option name="EXECUTE_SCRIPT_FILE" value="false" />
    <envs>
      <env name="AGENT_SLUG" value="replace-with-story-slug" />
    </envs>
    <method v="2" />
  </configuration>
</component>
""",
        "Agent__2_Validate_Design_Gate.xml": f"""<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="Agent: 2 · Validate Design Gate (Human Gate 1)" type="ShConfigurationType">
    <option name="SCRIPT_TEXT" value="python3 {factory_scripts}/validate-gate.py design --slug &quot;$AGENT_SLUG&quot;" />
    <option name="INDEPENDENT_SCRIPT_PATH" value="true" />
    <option name="SCRIPT_PATH" value="" />
    <option name="SCRIPT_OPTIONS" value="" />
    <option name="INDEPENDENT_SCRIPT_WORKING_DIRECTORY" value="true" />
    <option name="SCRIPT_WORKING_DIRECTORY" value="$PROJECT_DIR$" />
    <option name="EXECUTE_IN_TERMINAL" value="true" />
    <option name="EXECUTE_SCRIPT_FILE" value="false" />
    <envs>
      <env name="AGENT_SLUG" value="replace-with-story-slug" />
    </envs>
    <method v="2" />
  </configuration>
</component>
""",
        "Agent__3_Validate_Pre_Release_Gate.xml": f"""<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="Agent: 3 · Validate Bar-Raiser + QA + Pre-Release Gate" type="ShConfigurationType">
    <option name="SCRIPT_TEXT" value="python3 {factory_scripts}/validate-gate.py pre-release --slug &quot;$AGENT_SLUG&quot;" />
    <option name="INDEPENDENT_SCRIPT_PATH" value="true" />
    <option name="SCRIPT_PATH" value="" />
    <option name="SCRIPT_OPTIONS" value="" />
    <option name="INDEPENDENT_SCRIPT_WORKING_DIRECTORY" value="true" />
    <option name="SCRIPT_WORKING_DIRECTORY" value="$PROJECT_DIR$" />
    <option name="EXECUTE_IN_TERMINAL" value="true" />
    <option name="EXECUTE_SCRIPT_FILE" value="false" />
    <envs>
      <env name="AGENT_SLUG" value="replace-with-story-slug" />
    </envs>
    <method v="2" />
  </configuration>
</component>
""",
        "Agent__4_Re_Sync_Copilot_Models.xml": f"""<component name="ProjectRunConfigurationManager">
  <configuration default="false" name="Agent: 4 · Re-Sync Copilot Models from models.yaml" type="ShConfigurationType">
    <option name="SCRIPT_TEXT" value="python3 {factory_scripts}/render-intellij-copilot.py --target &quot;$PROJECT_DIR$&quot;" />
    <option name="INDEPENDENT_SCRIPT_PATH" value="true" />
    <option name="SCRIPT_PATH" value="" />
    <option name="SCRIPT_OPTIONS" value="" />
    <option name="INDEPENDENT_SCRIPT_WORKING_DIRECTORY" value="true" />
    <option name="SCRIPT_WORKING_DIRECTORY" value="$PROJECT_DIR$" />
    <option name="EXECUTE_IN_TERMINAL" value="true" />
    <option name="EXECUTE_SCRIPT_FILE" value="false" />
    <envs />
    <method v="2" />
  </configuration>
</component>
""",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render IntelliJ IDEA + GitHub Copilot Multi-Model Orchestration")
    parser.add_argument("--target", help="Target repository/workspace root directory")
    parser.add_argument("--models-config", default=str(DEFAULT_MODELS_CFG), help="Path to models.yaml")
    parser.add_argument(
        "--set-tier",
        action="append",
        default=[],
        help='Update a tier in models.yaml before rendering, e.g. --set-tier adversarial_review="o3"',
    )
    parser.add_argument("--show-models", action="store_true", help="Print resolved model tier table and exit")
    parser.add_argument("--skip-idea-runs", action="store_true", help="Skip generating .idea/runConfigurations XMLs")
    args = parser.parse_args()

    cfg_path = Path(args.models_config).expanduser().resolve()
    if args.set_tier:
        update_models_config_tier(cfg_path, args.set_tier)
        print(f"Updated model tiers in {cfg_path}")

    omit_model, tiers = parse_models_config(cfg_path)
    if args.show_models or not args.target:
        print(f"=== Resolved Model Routing ({cfg_path}) ===")
        print(f"  omit_model_frontmatter : {omit_model}")
        for k, v in tiers.items():
            print(f"  {k:<22} : {v}")
        if not args.target:
            return 0

    target = Path(args.target).expanduser().resolve()
    gh_dir = target / ".github"
    instr_dir = gh_dir / "instructions"
    agents_dir = gh_dir / "agents"
    prompts_dir = gh_dir / "prompts"
    for d in (instr_dir, agents_dir, prompts_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Always-on Copilot instructions
    (gh_dir / "copilot-instructions.md").write_text(render_copilot_instructions(tiers), encoding="utf-8")

    # 2. Path-scoped instructions
    for fname, text in render_path_instructions().items():
        (instr_dir / fname).write_text(text, encoding="utf-8")

    # 3. 12 Custom Copilot Agents compiled from personas/*.md
    persona_files = sorted(PERSONAS_DIR.glob("*.md"))
    for pfile in persona_files:
        meta, body = parse_persona(pfile)
        agent_fname = f"{pfile.stem}.agent.md"
        (agents_dir / agent_fname).write_text(render_agent_file(meta, body, omit_model, tiers), encoding="utf-8")

    # 4. 11 Slash-command Prompts
    for fname, text in render_prompts().items():
        (prompts_dir / fname).write_text(text, encoding="utf-8")

    # 5. IntelliJ Run Configurations
    if not args.skip_idea_runs:
        run_cfg_dir = target / ".idea" / "runConfigurations"
        run_cfg_dir.mkdir(parents=True, exist_ok=True)
        for fname, xml_text in render_intellij_run_configs().items():
            (run_cfg_dir / fname).write_text(xml_text, encoding="utf-8")

    print(
        f"OK: Rendered IntelliJ + GitHub Copilot orchestration into {target}\n"
        f"  - .github/copilot-instructions.md\n"
        f"  - .github/instructions/ (4 path-scoped rules)\n"
        f"  - .github/agents/ ({len(persona_files)} custom agents)\n"
        f"  - .github/prompts/ (11 slash commands)\n"
        + ("" if args.skip_idea_runs else "  - .idea/runConfigurations/ (4 IntelliJ toolbar actions)\n")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
