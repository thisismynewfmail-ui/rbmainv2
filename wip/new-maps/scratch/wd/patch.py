"""patch.py <file> <edits.py>: exact, once-only replacements (edits = [(old, new), ...])."""
import sys, runpy
path, edits = sys.argv[1], runpy.run_path(sys.argv[2])["edits"]
text = open(path).read()
for i, e in enumerate(edits):
    old, new = e[0], e[1]
    want = e[2] if len(e) > 2 else 1
    n = text.count(old)
    if n != want:
        sys.exit("edit %d: found %d times, wanted %d:\n%s" % (i, n, want, old[:300]))
    text = text.replace(old, new)
open(path, "w").write(text)
print("applied", len(edits), "edits to", path)
