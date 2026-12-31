p='static/js/worlds/prop_panic.js'
s=open(p).read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:160])
    s = s.replace(old, new)

sub('''   Four arrival scenes, one per place, are registered at the bottom. */
''','''   The first four places' arrival scenes are registered at the bottom; every
   place since has a script of its own (static/js/worlds/prop_panic/), and the
   newest of them bring their twist's client half too, through PPTwists. */
''')
sub('''  // ============================================================ plugin
  Arena.register('prop_panic', function (arena) {''','''  // ================================================= the places' own twists
  /* A place that brings files of its own registers how its twist looks and
     sounds from its own script (loaded after this one):

       if (global.PPTwists) PPTwists.register('huddle', {
         reset()  warn(msg)  on(msg)  off(msg)  messages: {k: fn(msg)}
         snapshot(data)  me(mine)  hud(st) -> text  draw(renderer, dt, time)
         reveal: text or {why: text}  mark(renderer, pos, size, top, time, id, why)
         pose(id, parts, pos, hider) -> parts  prop(d, time) -> pose
         tag(player, tag) -> tag  veil() -> {bg, a, html}  ambient(tw) -> colour
         prompt() -> text  use() -> data  gravity() -> scale  locked: text })

     Every one of them is optional and is called with ``this`` = what a twist
     may use of the plugin (``api``, below).  The rules' half is a Twist of
     app/game/worlds/prop_twists.py by the same name. */
  var PLUGS = {};

  /* Things that walk or fly about by the numbers in the snapshots: each is
     drawn easing after where the server last had it, turning the short way
     round, and knows the ground it has covered (for a stride that does not
     skate).  ``set`` takes [[id, x, y, z, yaw, ...more], ...] and forgets the
     ones no longer in it; ``step(dt)`` returns [{id, p, yaw, went, speed, age,
     more}, ...] to draw. */
  function Movers(o) {
    o = o || {};
    this.rate = o.rate || 9;         // how hard it eases
    this.jump = o.jump || 16;        // further than this and it is just there
    this.all = {};
  }
  Movers.prototype.set = function (list) {
    var seen = {}, all = this.all, jump = this.jump;
    (list || []).forEach(function (n) {
      var m = all[n[0]];
      seen[n[0]] = 1;
      if (!m || Math.hypot(n[1] - m.p[0], n[2] - m.p[1], n[3] - m.p[2]) > jump) {
        m = all[n[0]] = { id: n[0], p: [n[1], n[2], n[3]], yaw: n[4] || 0, went: m ? m.went : 0, speed: 0, age: 0 };
      }
      m.to = [n[1], n[2], n[3]];
      m.face = n[4] || 0;
      m.more = n.slice(5);
    });
    Object.keys(all).forEach(function (id) { if (!seen[id]) delete all[id]; });
  };
  Movers.prototype.step = function (dt) {
    var k = 1 - Math.exp(-this.rate * dt), all = this.all;
    return Object.keys(all).map(function (id) {
      var m = all[id], dx = (m.to[0] - m.p[0]) * k, dy = (m.to[1] - m.p[1]) * k, dz = (m.to[2] - m.p[2]) * k;
      m.p[0] += dx; m.p[1] += dy; m.p[2] += dz;
      var went = Math.hypot(dx, dz), turn = ((m.face - m.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
      m.yaw += turn * k;
      m.went += went;
      m.speed += ((dt > 0 ? went / dt : 0) - m.speed) * Math.min(1, dt * 8);
      m.age += dt;
      return m;
    });
  };
  Movers.prototype.clear = function () { this.all = {}; };

  global.PPTwists = {
    register: function (kind, spec) { PLUGS[kind] = spec; },
    get: function (kind) { return PLUGS[kind] || null; },
    Movers: Movers
  };

  /* A colour mixed ``k`` of the way to another. */
  function mixed(a, b, k) {
    var x = rgb(a), y = rgb(b);
    return '#' + [0, 1, 2].map(function (i) {
      return ('0' + Math.round((x[i] + (y[i] - x[i]) * k) * 255).toString(16)).slice(-2);
    }).join('');
  }

  // ============================================================ plugin
  Arena.register('prop_panic', function (arena) {''')
sub('''    var kinds = {}, decor = [], starter = '', twistKind = '', accent = PINK;
    var turned = {};               // kind -> [parts at q 0..3]
    var dis = {};                  // pid -> [kind, q]
    var decoys = [];               // [id, kind, x, y, z, q]
''','''    var kinds = {}, decor = [], starter = '', twistKind = '', accent = PINK;
    var turned = {};               // kind -> [parts at q 0..3]
    var dis = {};                  // pid -> [kind, q(, size: a twist can grow or shrink a hider)]
    var decoys = [];               // [id, kind, x, y, z, q(, size)]
    var live = [];                 // the real props a twist can move or wake (the entries of decor)
    var stone = {};                // pid -> {until, look}: held stock still by a twist
    var rides = {};                // pid -> {path, at, secs}: carried off by one
''')
sub('''    var pick = null, lastPick = 0, myQ = 0, myDis = '', sniffText = '', sniffUntil = 0;
''','''    var pick = null, lastPick = 0, myQ = 0, myDis = '', myS = 1, sniffText = '', sniffUntil = 0;
''')
sub('''      round: function () { return { phase: arena.phase, hiders: hiders, alive: alive, started: started }; },
      dark: function () { return dark > 0; }
    };
''','''      round: function () { return { phase: arena.phase, hiders: hiders, alive: alive, started: started }; },
      dark: function () { return dark > 0; },
      // somebody a twist is holding still: 'stone', 'ice', or ''
      frozen: function (id) { return frozen(id); }
    };
''')
sub('''    function size(k, q) {
      var s = (kinds[k] && kinds[k].size) || [2, 2, 2];
      return q % 2 ? { w: s[2], h: s[1], d: s[0] } : { w: s[0], h: s[1], d: s[2] };
    }
    function partsOf(k, q) {
      if (!kinds[k]) return [];
      if (!turned[k]) turned[k] = [0, 1, 2, 3].map(function (n) { return turnParts(kinds[k].parts, n); });
      return turned[k][q % 4];
    }
''','''    function size(k, q, by) {
      var s = (kinds[k] && kinds[k].size) || [2, 2, 2];
      by = by || 1;
      return q % 2 ? { w: s[2] * by, h: s[1] * by, d: s[0] * by } : { w: s[0] * by, h: s[1] * by, d: s[2] * by };
    }
    function partsOf(k, q, by) {
      if (!kinds[k]) return [];
      var key = by && by !== 1 ? k + '@' + by : k;
      if (!turned[key]) {
        turned[key] = [0, 1, 2, 3].map(function (n) {
          var parts = turnParts(kinds[k].parts, n);
          if (key !== k) {
            parts.forEach(function (p) {
              p.p = [p.p[0] * by, p.p[1] * by, p.p[2] * by];
              p.s = [p.s[0] * by, p.s[1] * by, p.s[2] * by];
            });
          }
          return parts;
        });
      }
      return turned[key][q % 4];
    }
''')
sub('''    function hullOf(pos, k, q) {
      var sz = size(k, q);
''','''    /* Held stock still by a twist (what they look like: 'stone', 'ice'), or
       ''; carried off by one. */
    function frozen(id) {
      var h = stone[id];
      if (!h) return '';
      if (h.until < nowS()) { delete stone[id]; return ''; }
      return h.look || 'still';
    }
    function rideAt(id) {
      var r = rides[id];
      if (!r) return null;
      var u = (nowS() - r.at) / r.secs;
      if (u >= 1) return null;
      var along = Math.max(0, u) * r.all;
      for (var i = 0; i + 1 < r.path.length; i++) {
        var a = r.path[i], b = r.path[i + 1], leg = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        if (along <= leg || i + 2 === r.path.length) {
          var f = leg > 1e-6 ? Math.min(1, along / leg) : 1;
          return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
        }
        along -= leg;
      }
      return null;
    }
    function helpless() { return !!frozen(client.myId) || !!rideAt(client.myId); }
    function hullOf(pos, k, q, by) {
      var sz = size(k, q, by);
''')
sub('''        v.style.opacity = on ? '1' : '0';
        return;
      }
      v.style.transition = 'opacity .35s';
      v.style.opacity = '0';
    }
''','''        v.style.opacity = on ? '1' : '0';
        return;
      }
      v.style.transition = 'opacity .35s';
      // what the place's own twist does to the picture, or being stone
      var own = PLUGS[twistKind], over = own && own.veil ? own.veil.call(api) : null;
      var held = arena.me.out ? '' : frozen(client.myId);
      if (!over && held) {
        over = held === 'ice'
          ? { bg: 'radial-gradient(ellipse at 50% 50%, rgba(190,230,255,0.10) 30%, rgba(190,230,255,0.75) 100%)', a: 1 }
          : { bg: 'radial-gradient(ellipse at 50% 50%, rgba(120,120,116,0.25) 25%, rgba(70,70,68,0.88) 100%)', a: 1 };
      }
      if (over && over.a !== 0) {
        v.style.background = over.bg || 'none';
        v.innerHTML = over.html || '';
        v.style.opacity = String(over.a === undefined ? 1 : over.a);
        return;
      }
      v.style.opacity = '0';
    }
''')
sub('''      decor = (extra.decor || []).map(function (d, i) {
        var h = hullOf(d.p, d.k, d.q || 0);
        return { i: i, k: d.k, q: d.q || 0, p: d.p, lo: h[0], hi: h[1] };
      });
''','''      decor = (extra.decor || []).map(function (d, i) {
        var h = hullOf(d.p, d.k, d.q || 0);
        var entry = { i: i, k: d.k, q: d.q || 0, p: d.p, lo: h[0], hi: h[1] };
        if (d.live) { entry.live = true; entry.home = [d.p, d.q || 0]; }
        return entry;
      });
      live = decor.filter(function (d) { return d.live; });
      stone = {}; rides = {};
      syncLive();
''')
sub('''      twistAmbient = null;
      if (TWISTS[twistKind] && TWISTS[twistKind].reset) TWISTS[twistKind].reset.call(api);
''','''      twistAmbient = null;
      if (specOf(twistKind) && specOf(twistKind).reset) specOf(twistKind).reset.call(api);
''')
sub('''    function applyState(pp) {
      if (!pp) return;
''','''    /* The live props: solid where they stand now (the arena's own gates and
       doors with them), back where the map has them for a new round. */
    function syncLive() {
      if (!live.length || !client.physics || !client.physics.setDynamic) return;
      var boxes = [];
      Object.keys(arena.dynamic || {}).forEach(function (key) {
        if (arena.dynOn[key]) boxes = boxes.concat(arena.dynamic[key].boxes || []);
      });
      live.forEach(function (d) { if (!d.held) boxes.push([d.lo, d.hi]); });
      client.physics.setDynamic(boxes);
    }
    function standProp(i, p, q) {
      var d = decor[i];
      if (!d || !d.live) return;
      d.held = !p;
      if (p) {
        var h = hullOf(p, d.k, q || 0);
        d.p = p; d.q = q || 0; d.lo = h[0]; d.hi = h[1];
      }
    }
    function propsHome() {
      live.forEach(function (d) { standProp(d.i, d.home[0], d.home[1]); });
      syncLive();
    }

    function applyState(pp) {
      if (!pp) return;
''')
sub('''      if (twist.kind === 'sale') {
        sale = { kind: twist.sale || '', name: twist.name || '', warn: twist.warn || 0, left: twist.left || 0 };
      }
      applySize();
    }
''','''      if (twist.kind === 'sale') {
        sale = { kind: twist.sale || '', name: twist.name || '', warn: twist.warn || 0, left: twist.left || 0 };
      }
      if (PLUGS[twistKind] && twist.phase && twist.phase !== tw.phase) {
        // joined in the middle of it: the clock as the state has it
        tw = { kind: twistKind, phase: twist.phase, at: nowS(), msg: twist,
               until: nowS() + (twist.phase === 'warn' ? (twist.warn || 0) : (twist.left || 0)) };
      }
      applySize();
    }
''')
sub('''        myDis = mine[0]; myQ = mine[1];
        local.size = size(myDis, myQ);
''','''        myDis = mine[0]; myQ = mine[1]; myS = mine[2] || 1;
        local.size = size(myDis, myQ, myS);
''')
sub('''        if (msg.k) dis[msg.id] = [msg.k, msg.q || 0];
        else delete dis[msg.id];
        if (msg.id === client.myId) {
          if (msg.k && msg.k !== myDis) play('pp_change', null, 0.7);
''','''        var grown = msg.k && dis[msg.id] && (dis[msg.id][2] || 1) !== (msg.s || 1);
        if (msg.k) dis[msg.id] = msg.s ? [msg.k, msg.q || 0, msg.s] : [msg.k, msg.q || 0];
        else delete dis[msg.id];
        if (grown) {
          var gp = api.posOf(msg.id);
          if (gp && (amHider() || msg.id === client.myId)) popBurst(gp, '#ffffff', 8);
        }
        if (msg.id === client.myId) {
          if (msg.k && (msg.k !== myDis || grown)) play('pp_change', null, 0.7);
''')
sub('''      ppall: function (msg) {
        dis = msg.d || {};
        decoys = msg.decoys || [];
''','''      ppall: function (msg) {
        dis = msg.d || {};
        decoys = msg.decoys || [];
        if (msg.props) {
          msg.props.forEach(function (d) { standProp(d[0], d[1], d[2]); });
          syncLive();
        }
''')
sub('''        } else if (k === 'reveal') {
          reveals[msg.id] = { why: msg.why, left: msg['for'] || 5 };
          if (msg.id === me) {
            var text = { glitter: "You've been glittered!", cat: 'The cat is staring at you!',
                         sale: "You've got a price tag on you!", alarm: 'You set off the alarm!' }[msg.why] ||
              (TWISTS[msg.why] && TWISTS[msg.why].reveal);
            if (text) client.hud.toast(text, 'bad');
          }
''','''        } else if (k === 'reveal') {
          reveals[msg.id] = { why: msg.why, left: msg['for'] || 5 };
          if (msg.id === me && !msg.more) {
            var text = { glitter: "You've been glittered!", cat: 'The cat is staring at you!',
                         sale: "You've got a price tag on you!", alarm: 'You set off the alarm!' }[msg.why] ||
              (TWISTS[msg.why] && TWISTS[msg.why].reveal) || plugReveal(msg.why);
            if (text) client.hud.toast(text, 'bad');
          }
        } else if (k === 'note') {
          client.hud.toast(esc(msg.m), msg.kind || undefined);
        } else if (k === 'banner') {
          arena.banner(esc(msg.m), esc(msg.sub || ''), msg.kind || 'area', msg.ms || 2600);
        } else if (k === 'freeze') {
          if (msg['for'] > 0) stone[msg.id] = { until: nowS() + msg['for'], look: msg.look };
          else delete stone[msg.id];
          var fp = api.posOf(msg.id);
          if (fp && msg['for'] > 0) {
            popBurst(fp, msg.look === 'ice' ? '#cfeaff' : '#a8a49c', 12);
            play(msg.look === 'ice' ? 'pp_freeze' : 'pp_stone', fp, 1);
          }
        } else if (k === 'carry') {
          var all = 0;
          for (var c = 0; c + 1 < msg.path.length; c++) {
            all += Math.hypot(msg.path[c + 1][0] - msg.path[c][0], msg.path[c + 1][1] - msg.path[c][1],
                              msg.path[c + 1][2] - msg.path[c][2]);
          }
          rides[msg.id] = { path: msg.path, at: nowS(), secs: msg['for'] || 1, all: all };
        } else if (k === 'prop') {
          standProp(msg.i, msg.p, msg.q);
          syncLive();
          if (msg.p) play('pp_thud', msg.p, 0.5);
''')
sub('''        } else if (k === 'locked') {
          client.hud.toast('The spell holds you -- no changing until it wears off', 'bad');
        }
''','''        } else if (k === 'locked') {
          client.hud.toast(PLUGS[twistKind] ? PLUGS[twistKind].locked || 'You cannot do that just now'
                           : 'The spell holds you -- no changing until it wears off', 'bad');
        }
''')
sub('''        var d = decor[i];
        if (Math.abs(d.p[0] - me[0]) > REACH + 4 || Math.abs(d.p[2] - me[2]) > REACH + 4) continue;
''','''        var d = decor[i];
        if (d.held || Math.abs(d.p[0] - me[0]) > REACH + 4 || Math.abs(d.p[2] - me[2]) > REACH + 4) continue;
''')
sub('''      var phys = client.physics, pos = client.local.pos;
      var sz = size(k, q);
''','''      var phys = client.physics, pos = client.local.pos;
      var sz = size(k, q, myS);
''')
sub('''    function drawReveal(renderer, id, pos, k, q, time) {
      var r = reveals[id];
      if (!r) return;
      var sz = size(k, q);
''','''    /* What a hider shown up by the place's own twist reads, and the mark
       over it: the twist's own, or an arrow in the place's colour. */
    function plugReveal(why) {
      var own = PLUGS[twistKind], text = own && own.reveal;
      return text && typeof text === 'object' ? text[why] : text;
    }
    function plugMark(renderer, pos, sz, top, time, id, why) {
      var own = PLUGS[twistKind];
      if (!own) return;
      if (own.mark) { own.mark.call(api, renderer, pos, sz, top, time, id, why); return; }
      renderer.pushRaw('cone', pos[0], top + 0.9 + Math.sin(time * 5) * 0.25, pos[2], Math.PI, time * 2, 0, 1.0, 1.5, 1.0,
                       rgb(accent), 1, 0, 2, 0, null);
    }

    function drawReveal(renderer, id, pos, k, q, time, by) {
      var r = reveals[id];
      if (!r) return;
      var sz = size(k, q, by);
''')
sub('''      } else if (TWISTS[r.why] && TWISTS[r.why].mark) {
        TWISTS[r.why].mark.call(api, renderer, pos, sz, top, time, id);
      }
''','''      } else if (TWISTS[r.why]) {
        if (TWISTS[r.why].mark) TWISTS[r.why].mark.call(api, renderer, pos, sz, top, time, id);
      } else plugMark(renderer, pos, sz, top, time, id, r.why);
''')
sub('''    function twistSpec() { return TWISTS[twistKind] || null; }
''','''    // (the ones kept here, and the ones the places' own scripts register)
    function specOf(kind) { return TWISTS[kind] || PLUGS[kind] || null; }
    function twistSpec() { return specOf(twistKind); }
''')
sub('''        var spec = TWISTS[msg.kind] || {};
        var phase = msg.phase === 'off' ? 'idle' : msg.phase;
''','''        var spec = specOf(msg.kind) || {};
        var phase = msg.phase === 'off' ? 'idle' : msg.phase;
''')
sub('''      rgb: rgb, esc: esc,
      extra: function () { return mapExtra; }
    };
''','''      rgb: rgb, esc: esc,
      extra: function () { return mapExtra; },
      // ---- the rest is for the places' own twists
      phase: function () { return tw.phase; },
      left: function () { return Math.max(0, tw.until - nowS()); },   // of the warning, or of it
      now: nowS,
      me: function () { return arena.me.tw || {}; },          // the rules' ``me`` for this player
      myId: function () { return client.myId; },
      isMe: function (id) { return String(id) === String(client.myId); },
      isHider: function (id) {
        if (String(id) === String(client.myId)) return amHider();
        return isHider(client.players[id]);
      },
      live: function () { return live; },                     // {i, k, q, p, lo, hi, held}
      kind: function (k) { return kinds[k] || null; },        // {name, size, parts, tags, metal}
      sizeOf: function (id) { var d = dis[id]; return d ? size(d[0], d[1], d[2]) : { w: 2.4, h: 5.4, d: 1.8 }; },
      frozen: frozen, riding: function (id) { return !!rideAt(id); },
      send: function (kind, data) { arena.send(kind, data || {}); },   // to the rules' ``action``
      say: function (text, kind) { client.hud.toast(esc(text), kind); },
      pen: function (renderer) {
        var pen = global.Rigs ? new global.Rigs.Pen(renderer) : null;
        if (pen) { pen.near = true; pen.eye = rigEye(); }
        return pen;
      },
      eye: rigEye,
      near: function (p, far) {
        var e = rigEye();
        return Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) < far;
      },
      lookalikes: function (key, far, limit) { return lookalikes(key, far, limit); },
      drawKind: function (renderer, k, q, p, pose) { drawPosed(renderer, partsOf(k, q || 0), p, pose); },
      tinted: function (parts, colour, k) { return tinted(parts, colour, k); },
      blackout: function (on) { setDark(on); },
      rigs: function (kind, msg) { notifyRigs(kind, msg); }
    };

    /* Parts at ``p``, moved by ``pose``: x, y, z off it, turned ``yaw``, tipped
       ``lean`` (about x) and ``roll`` (about z) on its foot, ``s`` times its
       size; or not at all (``hide``). */
    function drawPosed(renderer, parts, p, pose) {
      if (!pose) { pushParts(renderer, parts, p, 0); return; }
      if (pose.hide) return;
      var R = global.Rigs, s = pose.s || 1, tip = pose.yaw || pose.lean || pose.roll;
      var base = [p[0] + (pose.x || 0), p[1] + (pose.y || 0), p[2] + (pose.z || 0)];
      if (!tip || !R) {
        pushParts(renderer, s === 1 ? parts : parts.map(function (q) {
          var c = {}; for (var k in q) c[k] = q[k];
          c.p = [q.p[0] * s, q.p[1] * s, q.p[2] * s]; c.s = [q.s[0] * s, q.s[1] * s, q.s[2] * s];
          return c;
        }), base, 0);
        return;
      }
      var turn = R.rot(pose.lean || 0, pose.yaw || 0, pose.roll || 0);
      for (var i = 0; i < parts.length; i++) {
        var q = parts[i], x = q.p[0] * s, y = q.p[1] * s, z = q.p[2] * s;
        var e = R.euler(q.r ? R.mul(turn, R.rot(q.r[0], q.r[1], q.r[2])) : turn);
        var part = { t: q.t, p: [base[0] + turn[0] * x + turn[1] * y + turn[2] * z, base[1] + turn[3] * x + turn[4] * y + turn[5] * z,
                                 base[2] + turn[6] * x + turn[7] * y + turn[8] * z],
                     s: [q.s[0] * s, q.s[1] * s, q.s[2] * s], c: q.c, r: e };
        if (q.m) part.m = q.m;
        if (q.dec) part.dec = q.dec;
        if (q.dw) part.dw = 1;
        if (q.a !== undefined) part.a = q.a;
        renderer.push(part);
      }
    }

    function tinted(parts, colour, k) {
      return parts.map(function (q) {
        var c = {};
        for (var n in q) c[n] = q[n];
        c.c = mixed(q.c || '#c0c0c0', colour, k === undefined ? 0.85 : k);
        if (k === undefined || k > 0.6) { delete c.dec; delete c.dw; delete c.m; }
        return c;
      });
    }

    /* Somebody as the place's own twist has them: posed by it, and grey if
       they are stone. */
    function asTwisted(id, parts, pos, hider) {
      var own = PLUGS[twistKind], held = frozen(id);
      if (own && own.pose) parts = own.pose.call(api, id, parts, pos, hider) || parts;
      if (held === 'stone') return tinted(parts, '#9a968c');
      if (held === 'ice') return tinted(parts, '#bfe4ff', 0.7);
      return parts;
    }

    /* The live props: each where it stands, as the twist poses it. */
    function drawLive(renderer, time) {
      if (!live.length) return;
      var own = PLUGS[twistKind], e = rigEye();
      for (var i = 0; i < live.length; i++) {
        var d = live[i];
        if (d.held || Math.hypot(d.p[0] - e[0], d.p[2] - e[2]) > 260) continue;
        drawPosed(renderer, partsOf(d.k, d.q), d.p, own && own.prop ? own.prop.call(api, d, time) : null);
      }
    }
''')
sub('''      } else if (twist.kind === 'alarm') sub += ' &bull; mind the searchlight';
      else if (TWISTS[twist.kind] && TWISTS[twist.kind].hud) {
        var line = TWISTS[twist.kind].hud.call(api, twist);
''','''      } else if (twist.kind === 'alarm') sub += ' &bull; mind the searchlight';
      else if (specOf(twist.kind) && specOf(twist.kind).hud) {
        var line = specOf(twist.kind).hud.call(api, twist);
''')
sub('''      onMap: loadMap,
      onArea: function () { arena.setRole(''); },
''','''      onMap: loadMap,
      onArea: function (msg) {
        arena.setRole('');
        stone = {}; rides = {};
        if (!msg || !msg.map) {
          // another round in the same place: everything back where it was
          propsHome();
          if (PLUGS[twistKind]) {
            tw = { kind: twistKind, phase: 'idle', at: 0, until: 0, msg: {} };
            if (PLUGS[twistKind].reset) PLUGS[twistKind].reset.call(api);
          }
        }
      },
      onDynamic: function () { syncLive(); },
''')
sub('''        var own = twistSpec();
        if (own && own.snapshot) own.snapshot.call(api, ax || {});
''','''        var own = twistSpec();
        if (own && own.snapshot) {
          if (PLUGS[twistKind] === own) own.snapshot.call(api, (ax && ax.tw) || null);
          else own.snapshot.call(api, ax || {});
        }
''')
sub('''        if (me.dis !== undefined && me.dis) { myDis = me.dis; myQ = me.q || 0; dis[client.myId] = [myDis, myQ]; }
        applySize();
        roleChip();
      },
''','''        if (me.dis !== undefined && me.dis) {
          var by = (dis[client.myId] || [])[2];
          myDis = me.dis; myQ = me.q || 0;
          dis[client.myId] = by ? [myDis, myQ, by] : [myDis, myQ];
        }
        applySize();
        roleChip();
        var own = PLUGS[twistKind];
        if (own && own.me) own.me.call(api, me.tw || {});
      },
''')
sub('''      prompt: function () {
        if (amProp()) {
''','''      prompt: function () {
        // E is the twist's when the rules say so (Twist.wants), whoever you are
        if (arena.me.e && !arena.me.out && arena.phase === 'active') return 'E: ' + arena.me.e;
        var own = PLUGS[twistKind], said = own && own.prompt ? own.prompt.call(api) : '';
        if (said) return said;
        if (amProp()) {
''')
sub('''        var pos = client.local.pos, sz = size(myDis, myQ);
        var dir = client.lookDirection();
''','''        var pos = client.local.pos, sz = size(myDis, myQ, myS);
        var dir = client.lookDirection();
''')
sub('''      useDown: function (repeat) {
        if (repeat || !amProp()) return false;
''','''      useDown: function (repeat) {
        if (!repeat && arena.me.e && !arena.me.out && arena.phase === 'active') {
          var own = PLUGS[twistKind];
          arena.send('twist', (own && own.use && own.use.call(api)) || {});
          return true;
        }
        if (repeat || !amProp()) return false;
        if (helpless()) return true;
''')
sub('''        if (!amProp()) return false;
        var q = (myQ + 1) % 4;
        if (!roomFor(myDis, q) || (client.physics && client.physics.blocked &&
            client.physics.blocked(client.local.pos[0], client.local.pos[1] + 0.05, client.local.pos[2], null, size(myDis, q)))) {
          client.hud.toast('No room to turn here', 'bad');
          return true;
        }
        myQ = q;
        dis[client.myId] = [myDis, q];
''','''        if (!amProp()) return false;
        if (helpless()) return true;
        var q = (myQ + 1) % 4;
        if (!roomFor(myDis, q) || (client.physics && client.physics.blocked &&
            client.physics.blocked(client.local.pos[0], client.local.pos[1] + 0.05, client.local.pos[2], null, size(myDis, q, myS)))) {
          client.hud.toast('No room to turn here', 'bad');
          return true;
        }
        myQ = q;
        dis[client.myId] = myS !== 1 ? [myDis, q, myS] : [myDis, q];
''')
sub('''      moveScale: function () {
        if (!amProp()) return 1;
        var k = kinds[myDis];
        var s = k ? (k.speed || 1) : 1;
        if ((arena.me.fast || 0) > 0) s *= 1.6;
        return s;
      },
      gravityScale: function () {
        var own = twistSpec();
        return own && own.gravity ? own.gravity.call(api) : 1;
      },
      canFire: function () { return arena.phase === 'active'; },
''','''      moveScale: function () {
        if (helpless()) return 0;
        var by = arena.me.mv === undefined ? 1 : arena.me.mv;     // the twist's say (Twist.move_scale)
        if (!amProp()) return by;
        var k = kinds[myDis];
        var s = k ? (k.speed || 1) : 1;
        if ((arena.me.fast || 0) > 0) s *= 1.6;
        return s * by;
      },
      canJump: function () { return !helpless(); },
      gravityScale: function () {
        var own = twistSpec();
        if (own && own.gravity) return own.gravity.call(api);
        return arena.me.gv === undefined ? 1 : arena.me.gv;
      },
      /* Carried off by a twist: along with it, whatever is in the way. */
      afterStep: function (local, result) {
        var at = rideAt(client.myId);
        if (!at) return;
        local.pos = at;
        local.vel = [0, 0, 0];
        result.grounded = true;
      },
      canFire: function () { return arena.phase === 'active' && !helpless(); },
''')
sub('''            var h = hullOf(p.pos, dis[id][0], dis[id][1]);
            var t = rayBox(origin, dir, h[0], h[1]);
            if (t !== null && t < dist + 0.3) { dist = Math.min(dist, t); hitProp = true; }
''','''            var h = hullOf(p.pos, dis[id][0], dis[id][1], dis[id][2]);
            var t = rayBox(origin, dir, h[0], h[1]);
            if (t !== null && t < dist + 0.3) { dist = Math.min(dist, t); hitProp = true; }
''')
sub('''            var h = hullOf([d[2], d[3], d[4]], d[1], d[5]);
''','''            var h = hullOf([d[2], d[3], d[4]], d[1], d[5], d[6]);
''')
sub('''        decoys.forEach(function (d) { pushParts(renderer, partsOf(d[1], d[5]), [d[2], d[3], d[4]]); });
''','''        decoys.forEach(function (d) { pushParts(renderer, partsOf(d[1], d[5], d[6]), [d[2], d[3], d[4]]); });
        drawLive(renderer, time);
''')
sub('''          drawReveal(renderer, id, p.pos, dis[id][0], dis[id][1], time);
''','''          drawReveal(renderer, id, p.pos, dis[id][0], dis[id][1], time, dis[id][2]);
''')
sub('''        if (!mine || (self ? !amProp() : !isHider(player))) return parts;
''','''        if (!mine || (self ? !amProp() : !isHider(player))) return asTwisted(id, parts, player.pos, false);
''')
sub('''        var own = twistSpec();
        var out = [];
        pushParts({ push: function (p) { out.push(p); } }, partsOf(mine[0], mine[1]), player.pos, bob);
        // a twist may move what it caught (gravity lifts a hider off the floor)
        if (own && own.pose) return own.pose.call(api, id, out, player.pos) || out;
        return out;
''','''        var out = [];
        pushParts({ push: function (p) { out.push(p); } }, partsOf(mine[0], mine[1], mine[2]), player.pos,
                  frozen(id) ? 0 : bob);
        return asTwisted(id, out, player.pos, true);
''')
sub('''      nameTag: function (player) {
        if (!isHider(player) || !dis[player.id]) return null;
        if (amHider()) return { sub: 'as a ' + kindName(dis[player.id][0]).toLowerCase() };
        if (reveals[player.id]) return { colour: '#ff7a9a', sub: '???' };
        return { hide: true };
      },
''','''      nameTag: function (player) {
        var own = PLUGS[twistKind], tag = null;
        if (isHider(player) && dis[player.id]) {
          if (amHider()) tag = { sub: 'as a ' + kindName(dis[player.id][0]).toLowerCase() };
          else if (reveals[player.id]) tag = { colour: '#ff7a9a', sub: '???' };
          else tag = { hide: true };
        }
        return own && own.tag ? own.tag.call(api, player, tag) || tag : tag;
      },
''')
sub('''    GA.register('pp_thud', function (vol) {''','''    // somebody turned to stone; somebody frozen
    GA.register('pp_stone', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.5, gain: 0.22 * vol });
      this.later(140, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 260, dur: 0.35, gain: 0.16 * vol }); });
      this.tone({ type: 'sine', freq: 120, freqEnd: 55, dur: 0.45, gain: 0.12 * vol });
    });
    GA.register('pp_freeze', function (vol) {
      this.noise({ filter: 'highpass', freq: 3200, freqEnd: 6000, dur: 0.35, gain: 0.1 * vol });
      [1568, 2093, 2637].forEach(function (f, i) {
        this.later(i * 50, function () { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.92, dur: 0.25, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_thud', function (vol) {''')
open(p,'w').write(s)
