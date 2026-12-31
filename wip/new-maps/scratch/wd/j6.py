edits = [
('''    var carried = null;                      // {p, at}: in somebody's arms
''',
'''    var carried = null;                      // {p, at}: in somebody's arms
    var falling = 0;                         // the floor went: no steering until then
'''),
('''        if (k === 'carry') { carried = msg.p ? { p: msg.p, at: now() } : null; return; }
''',
'''        if (k === 'carry') { carried = msg.p ? { p: msg.p, at: now() } : null; return; }
        if (k === 'fall') {
          falling = now() + (msg['for'] || 0.4);
          client.local.vel[0] = client.local.vel[2] = 0;
          return;
        }
'''),
('''        if (arena.me.held && arena.phase === 'active') return 0;
        // (what the server says of our pace: the twist's move_scale there)
''',
'''        if (arena.me.held && arena.phase === 'active') return 0;
        if (now() < falling) return 0;
        // (what the server says of our pace: the twist's move_scale there)
'''),
('''      bodyTw = {}; carried = null;
''',
'''      bodyTw = {}; carried = null; falling = 0;
'''),
]
