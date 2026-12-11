#!/usr/bin/env bash
set -euo pipefail
SLUG="$1"
shift
for repo in "$@"; do
  if [ -d "$repo/.git" ]; then
    BRANCH=$(git -C "$repo" branch --show-current)
    if [[ "$BRANCH" != "feat/$SLUG" && "$BRANCH" != "hotfix/$SLUG" ]]; then
      echo "ERROR: $repo is on '$BRANCH', expected 'feat/$SLUG'" >&2
      exit 1
    fi
    if [[ -n "$(git -C "$repo" status --porcelain)" ]]; then
      echo "ERROR: $repo has uncommitted changes" >&2
      exit 1
    fi
  fi
done
echo "OK: All repos verified on $SLUG"
