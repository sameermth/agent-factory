#!/usr/bin/env bash
set -euo pipefail

# Agent Factory Installer
# Sets up ~/.agent-factory and adds bin/ to your shell PATH.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${AGENT_FACTORY_HOME:-$HOME/.agent-factory}"
MODIFY_RC=true

for arg in "$@"; do
  case "$arg" in
    --no-rc)
      MODIFY_RC=false
      ;;
    --help|-h)
      cat << 'USAGE'
Usage: ./setup.sh [--no-rc]

Installs Agent Factory to ~/.agent-factory (or $AGENT_FACTORY_HOME):
  1. Symlinks ~/.agent-factory to this repo if cloned elsewhere
  2. Marks bin/ and scripts/ executable
  3. Adds AGENT_FACTORY_HOME and PATH to ~/.zshrc / ~/.bashrc (skip with --no-rc)
  4. Verifies Python 3.9+ is available (zero pip dependencies required)
USAGE
      exit 0
      ;;
  esac
done

echo "==> Setting up Agent Factory..."

# 1. Link or verify target directory
if [ "$SCRIPT_DIR" != "$TARGET_DIR" ]; then
  if [ -e "$TARGET_DIR" ] && [ ! -L "$TARGET_DIR" ]; then
    echo "Error: $TARGET_DIR already exists and is not a symlink."
    echo "Back it up or remove it, then re-run ./setup.sh."
    exit 1
  fi
  ln -sfn "$SCRIPT_DIR" "$TARGET_DIR"
  echo "  Linked $TARGET_DIR -> $SCRIPT_DIR"
else
  echo "  Using existing directory: $TARGET_DIR"
fi

# 2. Ensure scripts & bin are executable and local state dir exists
chmod +x "$TARGET_DIR/bin/init-project-agents"
chmod +x "$TARGET_DIR/scripts/"*.sh "$TARGET_DIR/scripts/"*.py 2>/dev/null || true
mkdir -p "$TARGET_DIR/state"

# 3. Verify Python 3.9+
if ! command -v python3 >/dev/null 2>&1; then
  echo "Warning: python3 not found. Python 3.9+ is required for validate-gate.py and render-intellij-copilot.py."
else
  PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  echo "  Python detected: $PY_VER (stdlib only, zero pip packages required)"
fi

# 4. Update shell rc files idempotently
if [ "$MODIFY_RC" = true ]; then
  EXPORT_BLOCK=$(cat << 'RC'

# >>> agent-factory >>>
export AGENT_FACTORY_HOME="$HOME/.agent-factory"
export PATH="$AGENT_FACTORY_HOME/bin:$PATH"
# <<< agent-factory <<<
RC
)
  for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
    if [ -f "$rc" ]; then
      if ! grep -q ">>> agent-factory >>>" "$rc"; then
        printf "%s\n" "$EXPORT_BLOCK" >> "$rc"
        echo "  Updated $rc"
      else
        echo "  Already configured in $rc"
      fi
    fi
  done
fi

cat << 'DONE'

Setup complete! Next steps:
  1. Reload your shell (e.g., `source ~/.zshrc`)
  2. Customize model routing if needed:
       ~/.agent-factory/config/models.yaml
  3. Bootstrap any project repository:
       cd /path/to/your-project
       init-project-agents            # Standard .agents/ setup
       init-project-agents --intellij # + GitHub Copilot / IntelliJ IDEA agents & instructions

See README.md or docs/INTELLIJ_COPILOT_WORK_MACHINE_SETUP.md for full details.
DONE
