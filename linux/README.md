# Linux / WSL2 Setup Guide — Agent Factory

## Prerequisites
- **Linux** (Ubuntu, Debian, Fedora, Arch, etc.) or **Windows WSL2**
- **Python 3.9+** (`python3 --version`; zero `pip` packages required)
- **Git**

## 1. Install
```bash
git clone https://github.com/<your-username>/agent-factory.git ~/.agent-factory
cd ~/.agent-factory
./linux/setup.sh
source ~/.bashrc   # or ~/.zshrc
```

## 2. Configure Models
Edit `~/.agent-factory/config/models.yaml` to map the 4 abstract tiers (`deep_reasoning`, `frontier_code`, `adversarial_review`, `fast_synthesis`) to your available models.

## 3. Bootstrap a Project
```bash
cd /path/to/your-project
init-project-agents            # Standard .agents/ setup
init-project-agents --intellij # + IntelliJ IDEA & GitHub Copilot agents/prompts
```

## 4. IntelliJ GitHub Copilot MCP Config (Optional)
Edit `~/.config/github-copilot/intellij/mcp.json`:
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
