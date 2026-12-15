# Agent Factory — Enterprise 12-Agent SDLC Orchestration

A state-driven, multi-agent Principal Engineering SDLC workflow modeled on **Google** (Design Docs, Readability, Atomic Diffs), **Amazon** (Working Backwards, Tenets, Bar-Raiser, Operational Readiness Review), **Netflix** (Paved-Road Resilience, Blast-Radius Isolation), and **Rubrik** (Zero-Trust Data Integrity, Idempotency, Concurrency Invariants).

Works with **Antigravity**, **GitHub Copilot (IntelliJ IDEA / VS Code)**, **Cursor**, and CLI agents — using **Python 3.9+ standard library only** (zero `pip` dependencies, corporate-firewall friendly).

---

## Architecture & State Machine

Every task is triaged into one of three execution tracks (`T1`, `T2`, `T3`) and progresses through explicit, machine-validated gates in `.agents/state/<slug>/`:

```
0. Orchestrator (00-orchestrator.md) ──▶ Triage: T1: FAST_PATH | T2: STANDARD | T3: ARCH_CRITICAL
1. Product Owner (01-po.md)          ──▶ 01_PRD.md (Working Backwards, Tenets, SLIs/SLOs)
2. Domain Analyst / BA (02-ba.md)    ──▶ 02_USER_STORIES.md + 02_ACCEPTANCE.feature (@SC-xxx)
3. Design Trio (Parallel):
   ├── Architect (03-architect.md)   ──▶ 03_ARCH_SPEC.md + openapi.yaml
   ├── UX Architect (04-ux-dev.md)   ──▶ 03_UX_FLOW.md (6 UI states, WCAG 2.2 AA, data-testid)
   └── SRE / PE (05-pe.md)           ──▶ 03_INFRA_SPEC.md (Golden Signals, Kill-Switch, <5m Rollback)
   ──[ HUMAN GATE 1: validate-gate.py design --slug <slug> ]──
4. Tech Lead (06-team-lead.md)       ──▶ 04_TASK_BOARD.json (100% @SC-xxx traceability DAG)
5. Build Squad (Parallel):
   ├── Backend Dev (07-backend-dev.md)
   ├── UI Dev (08-ui-dev.md)
   └── SRE / PE (05-pe.md)
6. Bar-Raiser & Security (09-bar-raiser.md) ──▶ 05_BAR_RAISER_REVIEW.json (cross-vendor model; 0 blockers)
7. Staff SDET (10-sdet.md)                  ──▶ 06_QA_REPORT.json (100% @SC-xxx + adversarial tests)
8. Release Manager (11-rm.md)               ──▶ 07_RELEASE_NOTES.md + 07_DEPLOY_AUDIT.json
   ──[ HUMAN GATE 2: validate-gate.py pre-release --slug <slug> ]──
9. PO Closure (01-po.md)                    ──▶ 08_STORY_CLOSURE.md + context map updates
```

---

## Quick Start (macOS, Linux, Windows)

Choose your platform directory for complete setup instructions, or run the installer directly:

| Platform | Setup Directory | Quick Install Command |
|---|---|---|
| **macOS** | [`mac/`](./mac/README.md) | `./mac/setup.sh` (or `./setup.sh`) |
| **Linux / WSL2** | [`linux/`](./linux/README.md) | `./linux/setup.sh` (or `./setup.sh`) |
| **Windows (PowerShell/CMD)** | [`windows/`](./windows/README.md) | `powershell -ExecutionPolicy Bypass -File .\windows\setup.ps1` |

### 1. Fork & Clone
```bash
# macOS / Linux
git clone https://github.com/<your-username>/agent-factory.git ~/.agent-factory
cd ~/.agent-factory && ./setup.sh
```
```powershell
# Windows (PowerShell)
git clone https://github.com/<your-username>/agent-factory.git "$env:USERPROFILE\.agent-factory"
cd "$env:USERPROFILE\.agent-factory"
powershell -ExecutionPolicy Bypass -File .\windows\setup.ps1
```

### 2. Configure Multi-Model Routing (`config/models.yaml`)
Personas declare abstract capability tiers (`deep_reasoning`, `frontier_code`, `adversarial_review`, `fast_synthesis`) instead of hardcoded model names. Edit `config/models.yaml` to match the models available in your environment:

- **Cross-Vendor Adversarial Rule:** Keep `adversarial_review` (Bar-Raiser `09`) on a **different model family/vendor** than `frontier_code` (Build Squad) to eliminate correlated blind spots.

### 3. Bootstrap Any Project Repository
From the root of your project (single repo or multi-repo workspace):

```bash
cd /path/to/your-project
init-project-agents
```

Or include **IntelliJ IDEA + GitHub Copilot** custom agents, slash prompts, and path-scoped instructions:

```bash
init-project-agents --intellij
```

This scaffolds:
- `.agents/context/00_PROJECT_GIST.md` (+ `01..05` context maps)
- `.agents/state/` & `.agents/scripts/` (`validate-gate.py`, `verify-branches.sh`)
- `.antigravityignore` & `.cursorignore`
- *(With `--intellij`)* `.github/copilot-instructions.md`, `.github/agents/*.agent.md`, `.github/prompts/*.prompt.md`, and `.github/instructions/*.instructions.md`

---

## Repository Structure

```
.
├── AGENTS.md                  # Global Principal Engineering constitution & state machine
├── setup.sh                   # OS-detecting Unix installer (dispatches to mac/ or linux/)
├── mac/                       # Complete macOS setup (setup.sh + README.md)
├── linux/                     # Complete Linux / WSL2 setup (setup.sh + README.md)
├── windows/                   # Complete Windows setup (setup.ps1, bin/, README.md)
├── bin/
│   └── init-project-agents    # macOS/Linux project bootstrap CLI
├── config/
│   └── models.yaml            # Abstract tier -> concrete LLM model mapping
├── docs/
│   └── INTELLIJ_COPILOT_WORK_MACHINE_SETUP.md
├── personas/                  # 12 role definitions (00-orchestrator .. 11-rm)
├── rules/
│   └── git-branching.md       # Expand/contract zero-downtime branching rules
├── scripts/
│   ├── validate-gate.py       # Hard gate validator (design, pre-release, etc.)
│   ├── render-intellij-copilot.py
│   └── verify-branches.sh
└── templates/                 # JSON/MCP templates for state artifacts
```

---

## Gate Validation

Run the gate validator between phases to enforce contract completeness before advancing:

```bash
python3 ~/.agent-factory/scripts/validate-gate.py design --slug <feature-slug>
python3 ~/.agent-factory/scripts/validate-gate.py pre-release --slug <feature-slug>
```
