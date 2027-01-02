#!/bin/bash
# land.sh "<commit message>" -- commit everything in THIS worktree and land it
# on the shared branch (rebase, sanity checks, fast-forward).  Run it from
# inside your own worktree.  Exit 3 = a conflict to resolve (see below).
set -uo pipefail
MAIN=/home/user/rbmainv2
BRANCH=claude/peaceful-davinci-qg5a5h
SP=/tmp/claude-0/s/292981544626/scratchpad
top="$(git rev-parse --show-toplevel)" || exit 2
cd "$top"
if [ "$top" = "$MAIN" ]; then echo "land.sh: run this from your own worktree, not the main checkout"; exit 2; fi
msg="${1:-}"
git add -A
if ! git diff --cached --quiet; then
  if [ -z "$msg" ]; then echo "land.sh: give a commit message"; exit 2; fi
  printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKKdCE2mj6XGnc4ZPfQ\n' "$msg" | git commit -q -F - || exit 2
fi
exec 9>"$SP/land.lock"
flock 9
for try in 1 2 3; do
  if ! git rebase -q "$BRANCH"; then
    git status --short | grep -E '^(UU|AA|DU|UD|AU|UA)' || true
    git rebase --abort
    echo "land.sh: CONFLICT with what landed meanwhile. Run: git rebase $BRANCH, fix the files, git add them, git rebase --continue, then land.sh again."
    exit 3
  fi
  changed=$(git diff --name-only "$BRANCH"...HEAD)
  py=$(echo "$changed" | grep '\.py$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)
  js=$(echo "$changed" | grep '\.js$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)
  if [ -n "$py" ]; then python3 -m py_compile $py || { echo "land.sh: a python file does not compile"; exit 4; }; fi
  for f in $js; do node --check "$f" || { echo "land.sh: $f does not parse"; exit 4; }; done
  python3 -c "from app.models import worlds, badges" || { echo "land.sh: the world registry no longer imports"; exit 4; }
  sha=$(git rev-parse HEAD)
  if (cd "$MAIN" && git merge -q --ff-only "$sha"); then
    echo "land.sh: landed $(git log -1 --format='%h %s')"
    exit 0
  fi
  sleep 1
done
echo "land.sh: could not fast-forward the main checkout (its working tree may have edits to the same files). Wait a minute and try again."
exit 5
