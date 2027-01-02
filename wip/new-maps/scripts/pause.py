"""pause.py <run id> [<run id>...]: after the agents are stopped -- end the jobs
they left queued, and put every one's unsaved work into wip/new-maps/."""
import glob, json, os, re, shutil, signal, subprocess, sys, time
MAIN = "/home/user/rbmainv2"; BR = "claude/peaceful-davinci-qg5a5h"; SP = "/tmp/claude-0/s/292981544626/scratchpad"; W = MAIN + "/wip/new-maps"; WT = MAIN + "/.claude/worktrees/"
SESS = glob.glob("/root/.claude/projects/-home-user-rbmainv2/*/subagents")[0]
def git(t, *a): return subprocess.run(["git", "-C", t, *a], capture_output=True, text=True)
def table():
    out = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try: out[int(d)] = (os.readlink("/proc/%s/cwd" % d), open("/proc/%s/cmdline" % d, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace"), int(open("/proc/%s/stat" % d).read().rsplit(")", 1)[1].split()[1]))
            except (OSError, IndexError): pass
    return out
keep, t, p = set(), table(), os.getpid()
while p in t: keep.add(p); p = t[p][2]
left = [pid for pid, v in t.items() if pid not in keep and v[1] and "claude-code/bin/claude" not in v[1] and (v[0].startswith(WT) or v[0].startswith(SP) or SP in v[1] or WT in v[1])]
for sig in (signal.SIGTERM, signal.SIGKILL):
    for pid in left:
        try: os.kill(pid, sig)
        except OSError: pass
    time.sleep(1.5)
print("ended", len(left), "left-over jobs")
for f in glob.glob(SP + "/slots/queue/*"): os.unlink(f)
landed = set(git(MAIN, "ls-files", "app/models/areas").stdout.split())
rows = []; bad = []
for run in sys.argv[1:]:
    for f in sorted(glob.glob("%s/workflows/%s/agent-*.jsonl" % (SESS, run)), key=os.path.getmtime):
        name = None; role = None; cwd = ""; said = []; last = []; n = 0
        for line in open(f, encoding="utf-8"):
            if name is None:
                m = re.search(r'brief/(\w+)/(\w+)\.md', line); name = "%s-%s" % m.groups() if m else None
            if role is None: role = next((r for r, k in (("film", "You are the film-maker"), ("playtest", "You are an independent playtester"), ("art", "You are the art director"), ("build", "You are the designer and builder")) if k in line), None)
            try: d = json.loads(line)
            except ValueError: continue
            cwd = d.get("cwd") or cwd; m = d.get("message") or {}; c = m.get("content")
            if m.get("role") == "assistant" and isinstance(c, list):
                n += 1
                for b in c:
                    if b.get("type") == "text" and b.get("text", "").strip(): said.append(b["text"].strip())
                    if b.get("type") == "tool_use": i = b.get("input") or {}; last.append("%s: %s" % (b.get("name"), str(i.get("description") or i.get("file_path") or i.get("command") or "")[:200]))
        tag = name + ("" if role == "build" else "-" + str(role)); m = re.match(r"(%s[^/]+)" % re.escape(WT), cwd)
        note = "%s/notes/%s.md" % (W, tag); old = open(note, encoding="utf-8").read() if os.path.exists(note) else ""
        if said or last:
            open(note, "w", encoding="utf-8").write("# %s (%s): what its agent said, and the last things it did, when it was paused (after %d steps)\n\n%s\n\n## Last steps\n\n%s\n%s" % (name, role, n, "\n\n".join(said), "\n".join("- " + x.replace("\n", " ") for x in last[-16:]), ("\n---- before the pause before ----\n\n" + old) if old else ""))
        if not m or not os.path.isdir(m.group(1)): rows.append((tag, n, "no worktree")); continue
        t = m.group(1); git(t, "add", "-A"); base = git(t, "merge-base", "HEAD", BR).stdout.strip()
        st = [l.split("\t") for l in git(t, "diff", "--cached", "--name-status", base, "--", ".", ":(exclude)wip").stdout.strip().splitlines()]
        new = [l[1] for l in st if l[0].startswith("A")]; changed = [l[-1] for l in st if not l[0].startswith("A")]
        home = "%s/files/%s" % (W, tag); diff = 0
        if new:
            # only ever a fuller copy over an emptier one
            had = sum(os.path.getsize(p) for p in glob.glob(home + "/**/*.*", recursive=True) if os.path.isfile(p)); now = sum(os.path.getsize(os.path.join(t, p)) for p in new)
            if now < had * 0.8: rows.append((tag, n, "KEPT the earlier copy (%d bytes, this one %d)" % (had, now))); continue
            for p in new:
                q = os.path.join(home, p); os.makedirs(os.path.dirname(q), exist_ok=True)
                if not os.path.exists(q) or open(q, "rb").read() != open(os.path.join(t, p), "rb").read(): diff += 1; shutil.copy2(os.path.join(t, p), q)
                r = subprocess.run(["node", "--check", q], capture_output=True, text=True).returncode if p.endswith(".js") else 0
                if p.endswith(".py"):
                    try: compile(open(q, encoding="utf-8").read(), q, "exec")
                    except SyntaxError as e: bad.append((tag, p, str(e)))
                if r: bad.append((tag, p, "js"))
        if changed: open("%s/patches/%s.patch" % (W, tag), "wb").write(subprocess.run(["git", "-C", t, "diff", "--cached", "--binary", base, "--", *changed], capture_output=True).stdout)
        rows.append((tag, n, "%d new files, %d of them changed since the last save; shared: %s; ahead %s" % (len(new), diff, [c.split("/")[-1] for c in changed], git(t, "rev-list", "--count", BR + "..HEAD").stdout.strip())))
for tag in sorted(os.listdir(W + "/files")):
    w, i = tag.split("-")[:2]
    if "app/models/areas/%s/%s.py" % (w, i) in landed: shutil.rmtree(W + "/files/" + tag); print("landed, no longer kept here:", tag)
for r in rows: print("%-30s %4d steps  %s" % r)
print("do not parse:", bad or "none"); print("kept", len(os.listdir(W + "/files")), "unfinished maps")
