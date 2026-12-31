edits = [
# ---- the words at the top
('''  /* The twists that are more than the lights going out: each registers
     WdTwists.register(kind, function (api) { return { text, warn(msg),
     start(msg), end(msg), message(msg), snapshot(ax), step(dt, time) ->
     {dark, fog, veil}, draw(renderer, dt, time), nameTag(player),
     avatarParts(player, parts, self), moveScale(), jolt() }; }) -- every
     hook optional -- and the plugin makes one for the place being played. */
''',
'''  /* The twists that are more than the lights going out: each registers
     WdTwists.register(kind, function (api) { return { text, warn(msg),
     start(msg), end(msg), message(msg), snapshot(ax), step(dt, time) ->
     {dark, fog, veil}, draw(renderer, dt, time), nameTag(player),
     avatarParts(player, parts, self), moveScale(), jolt() }; }) -- every
     hook optional -- and the plugin makes one for the place being played.
     (All of them, and what ``api`` can do, are listed at the top of
     whodunit_twists.js.) */
'''),
# ---- state
('''    var twistImpl = null;                    // the place's own twist (WdTwists), if it has one
    var twistFor = '';
''',
'''    var twistImpl = null;                    // the place's own twist (WdTwists), if it has one
    var twistFor = '';
    var kit = null;                          // the api its twist was given (WdTwists.kit's helpers in it)
    var bodyTw = {};                         // body id -> what the twist says of it
    var carried = null;                      // {p, at}: in somebody's arms
    var faces = {}, worn = {}, facesWhat = 'both', myOwn = null;   // who is being taken for whom
    var solids = {};                         // key -> {k, on, at}: how far shut each switchable solid is drawn
'''),
('''      extra: function () { return extra; },
      // the round's snapshot extras (a follow spot's circle: ``sp``)
      snap: function () { return ax; }
    };
''',
'''      extra: function () { return extra; },
      // the round's snapshot extras (a follow spot's circle: ``sp``), the
      // twist's own share of them, and how far shut a switchable solid is
      snap: function () { return ax; },
      tw: function () { return ax.tw === undefined ? null : ax.tw; },
      solid: solidK
    };
'''),
('''    function twistApi() {
      return { arena: arena, client: client, extra: function () { return extra; },
               centre: function () { return centre; }, local: local, play: play, now: now,
               rgb: rgb, hash: hash, esc: esc, drawParts: drawParts, playerPos: playerPos,
               nameOf: nameOf, inPlay: inPlay, eye: eye, role: function () { return role; },
               ax: function () { return ax; }, rigs: function () { return rigs; } };
    }
''',
'''    function twistApi() {
      var api = { arena: arena, client: client, extra: function () { return extra; },
                  centre: function () { return centre; }, local: local, play: play, now: now,
                  rgb: rgb, hash: hash, esc: esc, drawParts: drawParts, playerPos: playerPos,
                  nameOf: nameOf, inPlay: inPlay, eye: eye, role: function () { return role; },
                  ax: function () { return ax; }, rigs: function () { return rigs; },
                  tw: function () { return ax.tw === undefined ? null : ax.tw; },
                  hudState: function () { return wd.tw || {}; },
                  me: function () { return arena.me.tw || {}; },
                  on: function () { return tw.on; }, coming: function () { return now() < tw.warnUntil; },
                  left: function () { return tw.on ? Math.max(0, tw.until - now()) : 0; },
                  dark: function () { return dark; }, solid: solidK, lookOf: lookOf };
      if (WdTwists.kit) WdTwists.kit(api);
      return api;
    }
'''),
('''    function local(p) { return [p[0] + centre[0], p[1], p[2] + centre[2]]; }
''',
'''    // ------------------------------------------------ who is who (faces)
    function copy(o) { var c = {}; for (var k in o) c[k] = o[k]; return c; }
    function isMe(id) { return String(id) === String(client.myId); }
    // somebody as they really are, whoever they are being taken for
    function trueLook(id) {
      if (isMe(id)) return { name: BH.user.name, avatar: myOwn || client.avatar };
      var p = client.players[id];
      return p ? (p._own || { name: p.name, avatar: p.avatar }) : null;
    }
    // somebody as everybody sees them just now: {name, avatar, team, slot}
    function lookOf(id) {
      if (isMe(id)) {
        return { name: (worn[id] && facesWhat !== 'look' && worn[id].name) || BH.user.name, avatar: client.avatar,
                 team: client.myTeam, slot: armed() && !client.stowed ? client.slot : -1 };
      }
      var p = client.players[id];
      return p ? { name: p.name, avatar: p.avatar, team: p.team, slot: p.slot } : null;
    }
    /* The server says who is taken for whom: the look and the name go on the
       player's own record, so that everything that draws somebody -- the
       avatar, the tag, the pet, who you are watching -- draws the other.
       What is in their hands stays their own. */
    function wearing(avatar, hotbar) { var a = copy(avatar); a.hotbar = hotbar; return a; }
    function setFaces(map, what) {
      map = map || {};
      var next = {};
      Object.keys(map).forEach(function (a) {
        var b = map[a];
        // (whoever has left since is still the face somebody has on)
        var look = trueLook(b) || (String(faces[a]) === String(b) ? worn[a] : null);
        if (look) next[a] = { name: look.name, avatar: look.avatar };
      });
      Object.keys(client.players).forEach(function (id) {
        var p = client.players[id];
        if (!p._own) return;
        p.avatar = wearing(p._own.avatar, (p.avatar || {}).hotbar);
        p.name = p._own.name;
        p._own = null;
      });
      if (myOwn) { myOwn.hotbar = client.avatar.hotbar; client.avatar = myOwn; myOwn = null; }
      faces = map; worn = next; facesWhat = what || 'both';
      Object.keys(next).forEach(function (id) {
        var look = next[id];
        if (isMe(id)) {
          if (facesWhat === 'name') return;
          myOwn = client.avatar;
          client.avatar = wearing(look.avatar, myOwn.hotbar);
          return;
        }
        var p = client.players[id];
        if (!p) return;
        p._own = { name: p.name, avatar: p.avatar };
        if (facesWhat !== 'name') p.avatar = wearing(look.avatar, (p.avatar || {}).hotbar);
        if (facesWhat !== 'look') p.name = look.name;
      });
      twistCall('faces', faces);
    }

    // ------------------------------------------- solids that come and go
    function solidK(key) {
      return solids[key] ? solids[key].k : (arena.dynOn && arena.dynOn[key] ? 1 : 0);
    }
    /* A switchable solid on its way in or out.  It is solid (or not) at
       once; how it is *seen* to get there is the twist's: its ``solids``
       says how each key or group moves ({move: 'rise', secs: 1.2}), its
       ``solid`` hook may draw one itself.  With neither, the arena shows it
       while it is on. */
    function drawSolid(renderer, key, spec, on, dt) {
      if (!twistImpl) return false;
      var st = solids[key];
      if (!st) st = solids[key] = { k: on ? 1 : 0, on: on, at: -99 };
      if (st.on !== on) { st.on = on; st.at = now(); }
      var ways = twistImpl.solids || {};
      var way = ways[key] || ways[spec.group] || null;
      if (typeof way === 'string') way = { move: way };
      var secs = way ? (way.secs === undefined ? 0.8 : way.secs) : (twistImpl.solidSecs || 0);
      st.k = secs > 0 ? Math.max(0, Math.min(1, st.k + (on ? dt : -dt) / secs)) : (on ? 1 : 0);
      var own = twistCall('solid', renderer, { key: key, group: spec.group || '', parts: spec.parts || [],
                                               boxes: spec.boxes || [], on: on, k: st.k, since: now() - st.at }, dt);
      if (own) return true;
      if (!way || !kit || !kit.drawSolid) return false;
      kit.drawSolid(renderer, spec, way, st);
      return true;
    }

    function local(p) { return [p[0] + centre[0], p[1], p[2] + centre[2]]; }
'''),
# ---- the map, a reset
('''      twistImpl = null;
      twistFor = '';
      if (twistKind && WdTwists.kinds[twistKind]) {
        try {
          twistImpl = WdTwists.kinds[twistKind](twistApi()) || null;
          twistFor = twistKind;
        } catch (err) {
''',
'''      twistImpl = null;
      twistFor = '';
      solids = {};
      kit = twistApi();
      if (twistKind && WdTwists.kinds[twistKind]) {
        try {
          twistImpl = WdTwists.kinds[twistKind](kit) || null;
          twistFor = twistKind;
        } catch (err) {
'''),
('''      dark = 0; fogK = 0; lastCase = 0;
      ax = {}; gunAt = null;
      if (maskVeil) maskVeil.style.opacity = '0';
      twistCall('reset');
    }
''',
'''      dark = 0; fogK = 0; lastCase = 0;
      ax = {}; gunAt = null;
      bodyTw = {}; carried = null;
      if (kit && kit.clear) kit.clear();
      if (maskVeil) maskVeil.style.opacity = '0';
      twistCall('reset');
    }
'''),
('''        if (s.on && !was) tw.until = now() + (s.left || 6);
        tw.on = !!s.on;
      }
    }
''',
'''        if (s.on && !was) tw.until = now() + (s.left || 6);
        tw.on = !!s.on;
      }
      twistCall('state', s.tw || {}, s);
    }
'''),
# ---- messages
('''        if (k === 'tw') { twistCall('message', msg); return; }
''',
'''        if (k === 'tw') { twistCall('message', msg); return; }
        if (k === 'tp') { moved(msg); return; }
        if (k === 'carry') { carried = msg.p ? { p: msg.p, at: now() } : null; return; }
        if (k === 'faces') { setFaces(msg.map, msg.what); return; }
        if (k === 'hush') {
          client.hud.toast(esc(msg.m || 'Not a word just now'), 'bad');
          play('wd_hush', null, 0.7);
          return;
        }
        if (k === 'banner') {
          arena.banner(esc(msg.title), esc(msg.sub || ''), msg.kind || 'area', msg.ms || 3000);
          if (msg.sound) play(msg.sound, null, 1);
          return;
        }
        if (k === 'note') { client.hud.toast(esc(msg.m), msg.kind || ''); return; }
        if (k === 'sound') { play(msg.n, msg.p || null, msg.v === undefined ? 1 : msg.v); return; }
        if (k === 'bodies') { (msg.tw || []).forEach(function (r) { bodyTw[r[0]] = r[1]; }); return; }
'''),
('''          bodyNames[msg.id] = msg.name;
''',
'''          bodyNames[msg.id] = msg.name;
          if (msg.tw) bodyTw[msg.id] = msg.tw;
'''),
('''          } else {
            play('wd_clue', null, 0.25);
          }
        } else if (k === 'hint') {
''',
'''          } else {
            play('wd_clue', null, 0.25);
          }
          if (msg.line) client.hud.toast('The case file: ' + esc(msg.line));
        } else if (k === 'hint') {
'''),
('''        sub = 'The murderer is glowing red for a few seconds -- look!';
      }
''',
'''        sub = 'The murderer is glowing red for a few seconds -- look!';
      }
      if (msg.sub) sub = esc(msg.sub);       // the twist's own words for it
'''),
('''    function hintArrived(msg) {
''',
'''    /* Somebody has been put somewhere else at once.  The snapshots would
       have them streak across the house; here they are simply gone, and
       there.  (Your own body was told by a ``correct`` just before.) */
    function moved(msg) {
      var p = isMe(msg.id) ? null : client.players[msg.id];
      if (p) { p.pos = msg.b.slice(); p.target = msg.b.slice(); }
      else if (isMe(msg.id) && msg.yaw !== undefined) client.local.yaw = msg.yaw;
      if (twistCall('moved', msg)) return;
      if (msg.fx !== 'smoke' || !kit || !kit.puff) return;
      [msg.a, msg.b].forEach(function (at) {
        kit.puff([at[0], at[1] + 2.4, at[2]]);
        play('wd_poof', at, 0.8);
      });
    }

    function hintArrived(msg) {
'''),
# ---- bodies
('''      (ax.bd || []).forEach(function (b) {
        var p = [b[1], b[2], b[3]];
        renderer.pushRaw('cyl', p[0], p[1] + 0.03, p[2], 0, 0, 0, 3.6, 0.04, 3.2, rgb('#5a0a10'), 0.88, 0, 0, 0, null);
''',
'''      (ax.bd || []).forEach(function (b) {
        var p = [b[1], b[2], b[3]];
        if (twistCall('body', renderer, { id: b[0], p: p, yaw: b[4] || 0, name: bodyNames[b[0]] || '',
                                          tw: bodyTw[b[0]] || null })) return;
        renderer.pushRaw('cyl', p[0], p[1] + 0.03, p[2], 0, 0, 0, 3.6, 0.04, 3.2, rgb('#5a0a10'), 0.88, 0, 0, 0, null);
'''),
# ---- the panel and the prompt
('''        if (s.gun) sub += ' &bull; <b style="color:#ffd27a">the revolver is on the floor</b>';
''',
'''        var line = twistCall('hud', s.tw || {}, s);
        if (line) sub += ' &bull; ' + line;
        if (s.gun) sub += ' &bull; <b style="color:#ffd27a">the revolver is on the floor</b>';
'''),
('''        if (d < 18) return d < GUN_REACH + 1 ? 'Picking up the revolver...' : 'The revolver -- walk over it to be the hero';
      }
''',
'''        if (d < 18) return d < GUN_REACH + 1 ? 'Picking up the revolver...' : 'The revolver -- walk over it to be the hero';
      }
      var own = twistCall('prompt');
      if (own) return own;
      if (arena.me.here) return (arena.me.here[1] ? 'Hold' : 'Press') + ' <b>E</b> to ' + esc(arena.me.here[0]);
'''),
# ---- the hooks
('''      onSnapshot: function (msg) { ax = msg.ax || {}; twistCall('snapshot', ax); },
      onMe: function (me) {
        if (me.role && me.role !== role) role = me.role;
        if (me.partners) partners = me.partners;
        roleChip();
      },
''',
'''      onSnapshot: function (msg) {
        ax = msg.ax || {};
        twistCall('snapshot', ax);
        twistCall('data', ax.tw === undefined ? null : ax.tw);
      },
      onMe: function (me, was) {
        if (me.role && me.role !== role) role = me.role;
        if (me.partners) partners = me.partners;
        if (me.act) arena.setHold(me.act.p, esc(me.act.l || ''));
        else if (was && was.act) arena.setHold(null);
        twistCall('me', me.tw || {});
        roleChip();
      },
      drawSolid: drawSolid,
'''),
('''        if (maskVeil) maskVeil.style.opacity = '0';
        if (tw.on) twistCall('end', {});
''',
'''        if (maskVeil) maskVeil.style.opacity = '0';
        arena.setHold(null);
        if (tw.on) twistCall('end', {});
'''),
('''        twistCall('draw', renderer, dt, time);
        drawJourney(renderer, time);
''',
'''        twistCall('draw', renderer, dt, time);
        if (kit && kit.drawBits) kit.drawBits(renderer, dt);
        drawJourney(renderer, time);
'''),
('''      moveScale: function () {
        // collared by the coppers, or anything else that holds a guest fast
        if (arena.me.held && arena.phase === 'active') return 0;
        var v = twistCall('moveScale');
        return v === undefined ? 1 : v;
      },
      canJump: function () { return !(arena.me.held && arena.phase === 'active'); },
''',
'''      moveScale: function () {
        // collared by the coppers, or anything else that holds a guest fast
        if (arena.me.held && arena.phase === 'active') return 0;
        // (what the server says of our pace: the twist's move_scale there)
        var pace = arena.me.pace === undefined || arena.phase !== 'active' ? 1 : arena.me.pace;
        var v = twistCall('moveScale');
        return pace * (v === undefined ? 1 : v);
      },
      canJump: function () {
        return !((arena.me.held || arena.me.nojump) && arena.phase === 'active');
      },
      // in somebody's arms: the body goes where they go
      afterStep: function (local, result, dt) {
        if (!carried) return;
        if (now() - carried.at > 0.7) { carried = null; return; }
        var k = Math.min(1, dt * 16);
        for (var i = 0; i < 3; i++) {
          local.pos[i] += (carried.p[i] - local.pos[i]) * k;
          local.vel[i] = 0;
        }
        result.grounded = true;
      },
      hidden: function (player) { return !!twistCall('hidden', player); },
'''),
]
