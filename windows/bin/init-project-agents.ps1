$ErrorActionPreference = "Stop"

$FactoryDir = if ($env:AGENT_FACTORY_HOME) { $env:AGENT_FACTORY_HOME } else { Join-Path $env:USERPROFILE ".agent-factory" }
$WithIntellij = $false

foreach ($arg in $args) {
    switch -Regex ($arg) {
        "^(--intellij|--copilot)$" { $WithIntellij = $true }
        "^(--help|-h|/\?)$" {
            Write-Host "Usage: init-project-agents [--intellij]"
            Write-Host "  Scaffolds .agents/ state/context directories and (with --intellij) renders"
            Write-Host "  GitHub Copilot Custom Agents, Slash Prompts, Path Instructions & IntelliJ Run Configs."
            exit 0
        }
    }
}

$PwdPath = (Get-Location).Path
$AgentsDir = Join-Path $PwdPath ".agents"
foreach ($sub in @("context", "state", "archive", "scripts")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $AgentsDir $sub) | Out-Null
}

Copy-Item -Force (Join-Path $FactoryDir "scripts\validate-gate.py") (Join-Path $AgentsDir "scripts\validate-gate.py")

$GistPath = Join-Path $AgentsDir "context\00_PROJECT_GIST.md"
if (-not (Test-Path $GistPath)) {
@'
# Project Gist: <PROJECT_NAME>
- **Domain:** <1-line description>
- **Repositories / Directories:**
  - Backend: `./backend` (protected: `main`, `sat`, `uat`, `develop`)
  - Frontend: `./frontend` (protected: `main`, `sat`, `uat`, `develop`)
  - Infra: `./infra` (protected: `main`, `sat`, `uat`, `develop`)
- **Ordered Engineering Tenets:**
  1. Tenant isolation & data/ledger integrity over feature speed
  2. Backward-compatible zero-downtime DB & API evolution
  3. Idempotent retries & bounded failure blast radius
- **Core Invariants:**
  1. <Rule 1, e.g., Multi-tenant isolation via verified token org_id>
  2. <Rule 2, e.g., OpenAPI 3.1 contract-first, zero unbounded queries>
- **Canonical Verification Commands:**
  - Backend test: `<e.g., ./gradlew test>`
  - Frontend check: `<e.g., npm run typecheck && npm run build>`
'@ | Set-Content -Encoding UTF8 $GistPath
}

foreach ($f in @("01_DOMAIN_GLOSSARY.md", "02_BACKEND_MAP.md", "03_FRONTEND_MAP.md", "04_INFRA_DEPLOY.md", "05_RECENT_DECISIONS.md")) {
    $fp = Join-Path $AgentsDir "context\$f"
    if (-not (Test-Path $fp)) {
        $title = [IO.Path]::GetFileNameWithoutExtension($f)
        "# $title" | Set-Content -Encoding UTF8 $fp
    }
}

@'
node_modules/
target/
build/
dist/
.git/
.worktrees/
.agents/archive/
package-lock.json
'@ | Set-Content -Encoding UTF8 (Join-Path $PwdPath ".antigravityignore")
Copy-Item -Force (Join-Path $PwdPath ".antigravityignore") (Join-Path $PwdPath ".cursorignore")

if ($WithIntellij) {
    $Py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $Py) { $Py = Get-Command python3 -ErrorAction SilentlyContinue }
    if (-not $Py) {
        Write-Error "Python 3.9+ is required for --intellij rendering."
        exit 1
    }
    & $Py.Source (Join-Path $FactoryDir "scripts\render-intellij-copilot.py") --target $PwdPath
}

Write-Host "Initialized .agents\ in $PwdPath. Fill out .agents\context\00_PROJECT_GIST.md next."
