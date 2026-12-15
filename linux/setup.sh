#!/usr/bin/env bash
set -euo pipefail

# Agent Factory — Linux / WSL2 Installer
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TARGET_DIR="${AGENT_FACTORY_HOME:-$HOME/.agent-factory}"
MODIFY_RC=true

for arg in "$@"; do
  case "$arg" in
    --no-rc) MODIFY_RC=false ;;
    --help|-h)
      echo "Usage: ./linux/setup.sh [--no-rc]"
      echo "Installs Agent Factory on Linux/WSL2 (~/.agent-factory + bash/zsh PATH)."
      exit 0
      ;;
  esac
done

echo "==> Setting up Agent Factory for Linux..."

if [ "$REPO_ROOT" != "$TARGET_DIR" ]; then
  if [ -e "$TARGET_DIR" ] && [ ! -L "$TARGET_DIR" ]; then
    echo "Error: $TARGET_DIR already exists and is not a symlink. Back it up or remove it first."
    exit 1
  fi
  ln -sfn "$REPO_ROOT" "$TARGET_DIR"
  echo "  Linked $TARGET_DIR -> $REPO_ROOT"
else
  echo "  Using existing directory: $TARGET_DIR"
fi

chmod +x "$TARGET_DIR/bin/init-project-agents"
chmod +x "$TARGET_DIR/scripts/"*.sh "$TARGET_DIR/scripts/"*.py "$TARGET_DIR/linux/setup.sh" 2>/dev/null || true
mkdir -p "$TARGET_DIR/state"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Warning: python3 not found. Install Python 3.9+ via your distro package manager (e.g. apt/dnf)."
else
  PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  echo "  Python detected: $PY_VER (stdlib only)"
fi

if [ "$MODIFY_RC" = true ]; then
  EXPORT_BLOCK=$(cat << 'RC'

# >>> agent-factory >>>
export AGENT_FACTORY_HOME="$HOME/.agent-factory"
export PATH="$AGENT_FACTORY_HOME/bin:$PATH"
# <<< agent-factory <<<
RC
)
  for rc in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.profile"; do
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

echo "Done! Reload your shell (\`source ~/.bashrc\`) and run \`init-project-agents\` in any repo."
