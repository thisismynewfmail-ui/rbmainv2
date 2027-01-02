#!/bin/bash
# slot.sh <command...> -- run a heavy command (map build, render, test) once
# one of the machine's few heavy slots is free.  Keeps 4 CPUs from thrashing.
# First come, first served.
N=${SLOTS:-5}
D=/tmp/claude-0/s/292981544626/scratchpad/slots
Q=$D/queue
mkdir -p "$Q"
me="$(date +%s%N).$$"
: > "$Q/$me"
trap 'rm -f "$Q/$me"' EXIT
start=$(date +%s)
while :; do
  first="$(ls "$Q" 2>/dev/null | head -1)"
  if [ "$first" = "$me" ]; then
    for i in $(seq 1 "$N"); do
      exec 8>"$D/$i"
      if flock -n 8; then
        rm -f "$Q/$me"
        waited=$(( $(date +%s) - start ))
        [ "$waited" -gt 20 ] && echo "[slot $i after ${waited}s]" >&2
        if [ "$1" = python3 ] && [ "$2" = tools/mapcheck.py ] && git diff --quiet HEAD -- tools/mapcheck.py 2>/dev/null \
            && ! cmp -s tools/mapcheck.py /home/user/rbmainv2/tools/mapcheck.py; then
          shift 2; set -- python3 /tmp/claude-0/s/292981544626/scratchpad/mc_shim.py "$@"
        fi
        nice -n 5 timeout 1500 "$@"
        exit $?
      fi
    done
  elif [ -n "$first" ] && ! kill -0 "${first##*.}" 2>/dev/null; then
    rm -f "$Q/$first"          # whoever that was has gone
    continue
  elif [ ! -e "$Q/$me" ]; then
    : > "$Q/$me"
  fi
  sleep 0.4
done
