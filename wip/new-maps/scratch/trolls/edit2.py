P='/home/user/rbmainv2/.claude/worktrees/wf_d9a437f8-324-3/app/game/maps/relay/trolls.py'
s=open(P).read()
s=s.replace('''            colour, turfy = (lid, look.startswith("turf")) if c == top else (PATH, False)
            t = min(0.8, (c - a) / 2.0)
''','''            if c == top and look == side:
                hbox(h, x0, x1, a, c, z0, z1, tone, studs=True)       # one stuff through and through
                continue
            colour, turfy = (lid, look == "turf") if c == top else (PATH, False)
            t = min(0.8, (c - a) / 2.0)
''')
open(P,'w').write(s)
