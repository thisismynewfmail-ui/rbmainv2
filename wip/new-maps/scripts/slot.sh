#!/bin/bash
# slot.sh <command...> -- run a heavy command (map build, render, test) once
# one of the machine's few heavy slots is free.  Keeps 4 CPUs from thrashing.
N=${SLOTS:-5}
DIR=/tmp/claude-0/s/292981544626/scratchpad/slots
start=$(date +%s)
while :; do
  for i in $(seq 1 "$N"); do
    exec 8>"$DIR/$i"
    if flock -n 8; then
      waited=$(( $(date +%s) - start ))
      [ "$waited" -gt 20 ] && echo "[slot $i after ${waited}s]" >&2
      nice -n 5 timeout 1500 "$@"
      exit $?
    fi
  done
  sleep 0.7
done
