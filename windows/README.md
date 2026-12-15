# Windows Setup Guide — Agent Factory

## Prerequisites
- **Windows 10 / 11** (PowerShell 5.1+ or Windows Terminal / CMD)
- **Python 3.9+** (`python --version`; zero `pip` packages required)
- **Git for Windows**

*(If you use WSL2, follow [../linux/README.md](../linux/README.md) instead.)*

## 1. Install (PowerShell)
```powershell
git clone https://github.com/<your-username>/agent-factory.git "$env:USERPROFILE\.agent-factory"
cd "$env:USERPROFILE\.agent-factory"
powershell -ExecutionPolicy Bypass -File .\windows\setup.ps1
```
Open a **new** PowerShell or CMD window so the updated `PATH` and `AGENT_FACTORY_HOME` take effect.

## 2. Configure Models
Edit `%USERPROFILE%\.agent-factory\config\models.yaml` to map the 4 abstract tiers (`deep_reasoning`, `frontier_code`, `adversarial_review`, `fast_synthesis`) to your available models.

## 3. Bootstrap a Project
From PowerShell or CMD inside any repository:
```powershell
cd C:\path\to\your-project
init-project-agents            # Standard .agents\ setup
init-project-agents --intellij # + IntelliJ IDEA & GitHub Copilot agents/prompts
```

## 4. IntelliJ GitHub Copilot MCP Config (Optional)
Edit `%APPDATA%\github-copilot\intellij\mcp.json`:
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
