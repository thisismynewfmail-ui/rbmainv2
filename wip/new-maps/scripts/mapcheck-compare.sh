#!/bin/bash
# cmp.sh <tree> <map> <area> : old and new checker, same report?
V=/tmp/claude-0/s/292981544626/scratchpad/work/lead/mcv; L=/home/user/rbmainv2/.claude/worktrees/lead
t=$1; n=$2-$3
for k in old new; do x=$V/$n-$k; mkdir -p $x/tools; ln -sfn $t/app $x/app; ln -sfn $t/static $x/static; for f in $t/tools/*.py; do ln -sf $f $x/tools/; done; rm -f $x/tools/mapcheck.py; done
cp /tmp/claude-0/s/292981544626/scratchpad/work/lead/mapcheck_old.py $V/$n-old/tools/mapcheck.py; cp $L/tools/mapcheck.py $V/$n-new/tools/mapcheck.py
for k in old new; do s=$(date +%s.%N); (cd $V/$n-$k && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 python3 tools/mapcheck.py $2 --area $3 > $V/$n-$k.txt 2>&1); e=$(date +%s.%N); eval "$k=$(echo "$e - $s" | bc)"; done
if cmp -s $V/$n-old.txt $V/$n-new.txt; then r=SAME; else r=DIFFERENT; fi
echo "$r $n old ${old%.*}s new ${new%.*}s; $(grep -c . $V/$n-new.txt) lines, $(tail -1 $V/$n-new.txt)"
