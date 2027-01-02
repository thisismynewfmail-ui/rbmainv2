#!/bin/bash
# restore.sh <scratchpad folder> -- put the paused builders' guides, briefs,
# scripts and scratch work back where the prompts look for them.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; to="${1:?give the scratchpad folder}"
mkdir -p "$to/slots" "$to/work"
cp -rn "$here/guide" "$here/brief" "$to/"
cp -n "$here"/scripts/* "$to/"
[ -d "$here/scratch" ] && cp -rn "$here/scratch/." "$to/work/"
old=/tmp/claude-0/s/292981544626/scratchpad
if [ "$to" != "$old" ]; then
  grep -rlF "$old" "$to/guide" "$to/brief" "$to/work" "$to"/*.sh "$to"/*.js "$to"/*.py 2>/dev/null | xargs -r sed -i "s#$old#$to#g"
fi
chmod +x "$to"/*.sh
echo "restored to $to"
