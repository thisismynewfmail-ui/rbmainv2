"""Save every paused agent's unsaved work: a patch and a note for each."""
import glob, json, os, re, subprocess, sys
MAIN = "/home/user/rbmainv2"; BR = "claude/peaceful-davinci-qg5a5h"; OUT = sys.argv[1]; RUNS = sys.argv[2].split(",")
SESS = "/root/.claude/projects/-home-user-rbmainv2/a30927c4-469f-5c75-b2e1-dbf67129efbb/subagents"
def git(t, *a): return subprocess.run(["git", "-C", t, *a], capture_output=True, text=True)
rows = []
for run in RUNS:
    for f in sorted(glob.glob("%s/workflows/%s/agent-*.jsonl" % (SESS, run)), key=os.path.getmtime):
        name = role = None; cwd = ""; said = []; last = []; n = 0
        for line in open(f, encoding="utf-8"):
            if name is None:
                m = re.search(r'brief/(\w+)/(\w+)\.md', line)
                if m: name = "%s-%s" % m.groups()
            if role is None:
                role = "film" if "You are the film-maker" in line else "playtest" if "You are an independent playtester" in line else "art" if "You are the art director" in line else "build" if "You are the designer and builder" in line else None
            try: d = json.loads(line)
            except ValueError: continue
            cwd = d.get("cwd") or cwd
            m = d.get("message") or {}; c = m.get("content")
            if m.get("role") == "assistant" and isinstance(c, list):
                n += 1
                for b in c:
                    if b.get("type") == "text" and b.get("text", "").strip(): said.append(b["text"].strip())
                    if b.get("type") == "tool_use":
                        i = b.get("input") or {}; last.append("%s: %s" % (b.get("name"), str(i.get("description") or i.get("file_path") or i.get("command") or "")[:200]))
        m = re.match(r"(%s/\.claude/worktrees/[^/]+)" % re.escape(MAIN), cwd); tree = m.group(1) if m else ""
        tag = name + ("" if role == "build" else "-" + (role or "x"))
        open("%s/notes/%s.md" % (OUT, tag), "w", encoding="utf-8").write("# %s (%s): its agent's words, and the last things it did, when it was paused (after %d steps)\n\n%s\n\n## Last steps\n\n%s\n" % (name, role, n, "\n\n".join(said), "\n".join("- " + x.replace("\n", " ") for x in last[-16:])))
        if not tree or not os.path.isdir(tree): rows.append((tag, "no worktree", 0)); continue
        git(tree, "add", "-A"); base = git(tree, "merge-base", "HEAD", BR).stdout.strip()
        patch = subprocess.run(["git", "-C", tree, "diff", "--cached", "--binary", base, "--", ".", ":(exclude)wip"], capture_output=True).stdout
        files = [l.split("\t") for l in git(tree, "diff", "--cached", "--numstat", base, "--", ".", ":(exclude)wip").stdout.strip().splitlines()]
        if patch: open("%s/patches/%s.patch" % (OUT, tag), "wb").write(patch)
        rows.append((tag, "%d files +%d, on %s, ahead %s" % (len(files), sum(int(x[0]) for x in files if x[0].isdigit()), base[:7], git(tree, "rev-list", "--count", BR + "..HEAD").stdout.strip()), n))
        odd = [x[2] for x in files if name.split("-", 1)[1] not in x[2]]
        if odd: rows.append(("   also touched", ", ".join(odd)[:200], ""))
for r in rows: print("%-30s %s  %s" % r)
