#!/usr/bin/env bash
set -euo pipefail

# Agent Factory Cross-Unix Dispatcher (macOS / Linux)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$(uname -s)" in
  Darwin)
    exec "$SCRIPT_DIR/mac/setup.sh" "$@"
    ;;
  Linux)
    exec "$SCRIPT_DIR/linux/setup.sh" "$@"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    echo "Detected Windows shell. For native Windows PowerShell/CMD setup, run:"
    echo "  powershell -ExecutionPolicy Bypass -File .\\windows\\setup.ps1"
    echo "Or in WSL2, run: ./linux/setup.sh"
    exit 1
    ;;
  *)
    echo "Unsupported OS: $(uname -s). See mac/, linux/, or windows/ setup guides."
    exit 1
    ;;
esac
