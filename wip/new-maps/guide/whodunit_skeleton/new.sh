#!/bin/bash
# new.sh <id> <kind> "<Name>": the Whodunit skeleton as map <id>, in the worktree you are in.
set -e
[ $# -ge 3 ] || { echo 'new.sh <id> <kind> "<Your Place'"'"'s Name>"'; exit 2; }
top="$(git rev-parse --show-toplevel)"; here="$(cd "$(dirname "$0")" && pwd)"
[ "$top" != /home/user/rbmainv2 ] || { echo "run this from your own worktree"; exit 2; }
grep -q "\"$1\"" "$top/app/models/areas/__init__.py" || { echo "$1 is not one of the maps in app/models/areas/__init__.py"; exit 2; }
python3 - "$top" "$here" "$1" "$2" "$3" <<'PY'
import os, py_compile, subprocess, sys
top, here, area, kind, name = sys.argv[1:6]
bad = 0
for src, dst in (("data.py", "app/models/areas/whodunit/%s.py"), ("place.py", "app/game/maps/events/whodunit/%s.py"),
                 ("rules.py", "app/game/worlds/area_rules/whodunit/%s.py"), ("client.js", "static/js/worlds/whodunit/%s.js")):
    dst = dst % area
    path = os.path.join(top, dst)
    if os.path.exists(path):
        print(dst, "is there already: left alone")
        continue
    text = open(os.path.join(here, src), encoding="utf-8").read()
    if src.endswith(".js"):          # (a name with an apostrophe in it, in a script's quotes)
        text = text.replace("'The Clay House'", "'%s'" % name.replace("\\", "\\\\").replace("'", "\\'"))
        said = name
    else:
        said = name.replace("\\", "\\\\").replace('"', '\\"')
    text = text.replace("The Clay House", said).replace("MYPLACE", area).replace("MYTWIST", kind)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    ok = subprocess.run(["node", "--check", path]).returncode == 0 if src.endswith(".js") else True
    if src.endswith(".py"):
        try:
            compile(text, dst, "exec")
        except SyntaxError as err:
            ok = False
            print(err)
    bad += not ok
    print("wrote", dst, "" if ok else "-- BUT IT DOES NOT PARSE")
sys.exit(1 if bad else 0)
PY
echo "now: slot.sh python3 tools/eventtests.py whodunit --solo $1"
