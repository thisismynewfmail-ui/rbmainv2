"""The lead's faster mapcheck (same reports, proven on a dozen maps), run as if
it were the worktree's own tools/mapcheck.py.  slot.sh uses it for worktrees
that have not rebased onto it yet."""
import os
import sys

path = os.path.abspath("tools/mapcheck.py")
with open("/home/user/rbmainv2/tools/mapcheck.py", encoding="utf-8") as fh:
    source = fh.read()
sys.argv = ["tools/mapcheck.py"] + sys.argv[1:]
sys.path.insert(0, os.path.dirname(path))
exec(compile(source, path, "exec"), {"__name__": "__main__", "__file__": path})
