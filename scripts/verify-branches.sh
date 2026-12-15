#!/usr/bin/env bash
set -euo pipefail

ALLOW_DIRTY=false
if [[ "${1:-}" == "--allow-dirty" ]]; then
  ALLOW_DIRTY=true
  shift
fi

SLUG="$1"
shift

for repo in "$@"; do
  if [ -d "$repo/.git" ]; then
    BRANCH=$(git -C "$repo" branch --show-current)
    if [[ "$BRANCH" != "feat/$SLUG" && "$BRANCH" != "feature/$SLUG" && "$BRANCH" != "hotfix/$SLUG" ]]; then
      echo "ERROR: $repo is on '$BRANCH', expected 'feature/$SLUG' (or 'feat/$SLUG' / 'hotfix/$SLUG')" >&2
      exit 1
    fi
    if [[ "$ALLOW_DIRTY" == "false" && -n "$(git -C "$repo" status --porcelain)" ]]; then
      echo "ERROR: $repo has uncommitted changes (pass --allow-dirty to permit uncommitted changes)" >&2
      exit 1
    fi
  fi
done
echo "OK: All target Git repos verified for '$SLUG'"
