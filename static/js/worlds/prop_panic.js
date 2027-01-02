/* Prop Panic -- the Game View half of prop hunt
   (app/game/worlds/prop_panic.py).

   A hider is drawn as whatever it is disguised as: the area's own drawing
   of that prop (extra.props, the same parts the map is furnished with),
   turned by its quarter, bobbing a little when it moves.  Your own disguise
   puts you in a third-person orbit camera, gives your body the prop's hull
   (Physics reads ``local.size``), and E picks the prop under the crosshair
   to become; R turns you a quarter if there is room.

   Seekers get a blindfold through the countdown, the popper's tracer, the
   sniffer's reading and the glitter bomb's burst.  Everybody sees decoys,
   taunts (notes and a sound from where they came), finds, and each area's
   twist: Mittens the cat walking the house, the toy shop's power cuts (and
   the seekers' torches), MegaMart's flash-sale price tags and the museum's
   searchlight and alarm.

   The first four places' arrival scenes are registered at the bottom; every
   place since has a script of its own (static/js/worlds/prop_panic/), and the
   newest of them bring their twist's client half too, through PPTwists. */
(function (global) {
  'use strict';
  var Arena = global.Arena || { register: function () {} };

  var TEAM = { red: '#d8402a', blue: '#2f6ad0' };
  var TEAM_LIGHT = { red: '#ff9a8a', blue: '#9ec8ff' };
  var PINK = '#e85a7a';
  var EYE = 5.05;
  var REACH = 18;
  var Q = Math.PI / 2;

  function rgb(hex) {
    var n = parseInt(String(hex).slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  function esc(text) {
    return String(text == null ? '' : text).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function el(id) { return document.getElementById(id); }

  /* ray against a box: the distance to it, or null */
  function rayBox(o, d, lo, hi) {
    var tmin = 0, tmax = Infinity;
    for (var a = 0; a < 3; a++) {
      if (Math.abs(d[a]) < 1e-8) {
        if (o[a] < lo[a] || o[a] > hi[a]) return null;
        continue;
      }
      var inv = 1 / d[a], t1 = (lo[a] - o[a]) * inv, t2 = (hi[a] - o[a]) * inv;
      if (t1 > t2) { var tmp = t1; t1 = t2; t2 = tmp; }
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return null;
    }
    return tmin;
  }

  /* A kind's parts turned ``q`` quarter turns, still at the origin. */
  function turnParts(parts, q) {
    var yaw = q * Q, c = Math.round(Math.cos(yaw)), s = Math.round(Math.sin(yaw));
    return parts.map(function (p) {
      var lx = p.p[0], lz = p.p[2];
      var out = { t: p.t, p: [lx * c + lz * s, p.p[1], -lx * s + lz * c], s: p.s, c: p.c };
      var total = (q + (p.turn || 0)) % 4;
      if (total) out.r = [0, total * Q, 0];
      if (p.m) out.m = p.m;
      if (p.dec) out.dec = p.dec;
      if (p.dw) out.dw = 1;
      if (p.a !== undefined) out.a = p.a;
      return out;
    });
  }

  // ================================================= the places' own twists
  /* A place that brings files of its own registers how its twist looks and
     sounds from its own script (loaded after this one):

       if (global.PPTwists) PPTwists.register('huddle', {
         reset()  warn(msg)  on(msg)  off(msg)  messages: {k: fn(msg)}
         snapshot(data)  me(mine)  hud(st) -> text  draw(renderer, dt, time)
         reveal: text or {why: text}  mark(renderer, pos, size, top, time, id, why)
         pose(id, parts, pos, hider) -> parts  prop(d, time) -> pose
         tag(player, tag) -> tag  veil() -> {bg, a, html}
         sky(tw) -> {top, horizon, tint, clouds}  ambient(tw) -> colour
         prompt() -> text  use() -> data  gravity() -> scale  locked: text
         held: {what: [parts]}  ray(origin, dir, dist) -> dist })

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
  Arena.register('prop_panic', function (arena) {
    var client = arena.client;
    var kinds = {}, decor = [], starter = '', twistKind = '', accent = PINK;
    var turned = {};               // kind -> [parts at q 0..3]
    var dis = {};                  // pid -> [kind, q(, size: a twist can grow or shrink a hider)]
    var decoys = [];               // [id, kind, x, y, z, q(, size)]
    var live = [];                 // the real props a twist can move or wake (the entries of decor)
    var stone = {};                // pid -> {until, look}: held stock still by a twist
    var rides = {};                // pid -> {path, at, secs}: carried off by one
    var hands = {};                // pid -> what a twist has put in their hand
    var reveals = {};              // pid -> {why, left}
    var hiders = 'red', alive = 0, started = 0, creak = 0;
    var twist = { kind: '' };
    var cat = null, catShown = null, spot = null;
    var notes = [], bursts = [], shots = [];
    var dark = 0, flicker = 0, sale = { kind: '', name: '', warn: 0, left: 0 };
    var pick = null, lastPick = 0, myQ = 0, myDis = '', myS = 1, sniffText = '', sniffUntil = 0;
    var veil = null, baseAmbient = null;
    // the place's moving scenery (prop_panic_rigs.js and each place's own
    // script, static/js/worlds/prop_panic/<area>.js): built from the map's
    // extra.rigs, told about the round's moments (every ppx message reaches
    // them as 'pp_<kind>', and 'phase' when the round moves on) and drawn
    // every frame
    var rigs = [];
    var rigCtx = {
      players: function () {
        var out = [];
        if (client.myId && client.local && client.local.alive !== false) {
          out.push({ id: client.myId, pos: client.local.pos, team: client.myTeam, me: true,
                     hider: amHider() && !arena.me.out, dis: dis[client.myId] || null });
        }
        Object.keys(client.players || {}).forEach(function (id) {
          var pl = client.players[id];
          if (pl && pl.pos && pl.alive !== false && String(id) !== String(client.myId)) {
            out.push({ id: id, pos: pl.pos, team: pl.team, hider: pl.team === hiders, dis: dis[id] || null });
          }
        });
        return out;
      },
      viewer: function () {
        var cam = client.cameraPosition ? client.cameraPosition() : null;
        var at = cam && cam.eye ? cam.eye : client.local.pos;
        var yaw = client.local.yaw || 0, pitch = client.local.pitch || 0, cp = Math.cos(pitch);
        return { eye: at, dir: [Math.sin(yaw) * cp, Math.sin(pitch), Math.cos(yaw) * cp] };
      },
      sound: function (name, at, volume) {
        if (!client.audio || !at) return;
        play(name, at, volume || 1);
      },
      sound2d: function (name, volume) {
        if (client.audio) client.audio.play(name, { volume: volume === undefined ? 1 : volume });
      },
      physics: function () { return client.physics || null; },
      // the place's twist as the HUD has it: {kind, phase: idle|warn|on, warn, left, ...}
      twist: function () { return twist; },
      round: function () { return { phase: arena.phase, hiders: hiders, alive: alive, started: started }; },
      dark: function () { return dark > 0; },
      // somebody a twist is holding still: 'stone', 'ice', or ''
      frozen: function (id) { return frozen(id); }
    };
    function notifyRigs(kind, msg) {
      if (rigs.length && global.Rigs) global.Rigs.notify(rigs, kind, msg || {}, rigCtx);
    }
    function rigEye() {
      var cam = client.cameraPosition ? client.cameraPosition() : null;
      return cam && cam.eye ? cam.eye : client.local.pos;
    }

    function kindName(k) { return (kinds[k] && kinds[k].name) || 'prop'; }
    function size(k, q, by) {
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
    function amHider() { return client.myTeam === hiders; }
    function amProp() { return amHider() && !arena.me.out && client.local.alive && arena.phase !== 'intermission'; }
    function isHider(player) { return player && player.team === hiders; }
    /* Held stock still by a twist (what they look like: 'stone', 'ice'), or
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
      return [[pos[0] - sz.w / 2, pos[1], pos[2] - sz.d / 2], [pos[0] + sz.w / 2, pos[1] + sz.h, pos[2] + sz.d / 2]];
    }

    // -------------------------------------------------------- the veil
    function makeVeil() {
      if (veil) return veil;
      var host = document.querySelector('#game-root .hud') || document.body;
      veil = document.createElement('div');
      veil.id = 'pp-veil';
      veil.style.cssText = 'position:absolute;left:0;top:0;right:0;bottom:0;pointer-events:none;' +
        'opacity:0;transition:opacity .35s;z-index:1;display:flex;align-items:center;' +
        'justify-content:center;flex-direction:column;color:#f4e6c8;font:bold 28px sans-serif;' +
        'text-shadow:0 2px 8px #000;text-align:center';
      host.insertBefore(veil, host.firstChild);
      return veil;
    }

    function updateVeil() {
      var v = makeVeil();
      var blind = arena.phase === 'setup' && !amHider() && !arena.me.out && client.myTeam;
      if (blind) {
        var left = Math.max(0, Math.ceil(arena.phaseLeft - (performance.now() / 1000 - (arena.phaseAt || 0))));
        v.style.background = 'radial-gradient(ellipse at 50% 45%, rgba(20,10,20,0.96), rgba(0,0,0,0.99))';
        v.innerHTML = '<div style="font-size:15px;letter-spacing:6px;opacity:.7">EYES SHUT</div>' +
          '<div style="font-size:64px;margin:10px 0">' + left + '</div>' +
          '<div style="font-size:18px;opacity:.85">The hiders are hiding. The pen opens when the count runs out.</div>';
        v.style.opacity = '1';
        return;
      }
      v.innerHTML = '';
      if (dark > 0) {
        var torch = !amHider();
        v.style.background = torch
          ? 'radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 0, rgba(0,0,0,0.05) 120px, rgba(0,0,0,0.93) 260px)'
          : 'rgba(0,0,8,0.82)';
        v.style.opacity = '1';
        return;
      }
      if (flicker > 0) {
        var on = Math.floor(flicker * 9) % 3 === 0;
        v.style.background = 'rgba(0,0,0,0.85)';
        v.style.transition = 'none';
        v.style.opacity = on ? '1' : '0';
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

    function setDark(on) {
      var r = client.renderer;
      if (!r || !r.setAmbient) return;
      if (on) {
        if (baseAmbient === null) baseAmbient = (client.map && client.map.ambient) || '#a0a8b8';
        r.setAmbient('#2a2a3a');
      } else if (baseAmbient !== null) {
        r.setAmbient(baseAmbient);
        baseAmbient = null;
      }
    }

    // -------------------------------------------------------- the map
    function loadMap(map) {
      var mk = (map && map.markers) || {};
      var extra = mk.extra || {};
      mapExtra = extra;
      kinds = extra.props || {};
      turned = {};
      starter = extra.starter || '';
      twistKind = extra.twist || '';
      accent = extra.accent || PINK;
      decor = (extra.decor || []).map(function (d, i) {
        var h = hullOf(d.p, d.k, d.q || 0);
        var entry = { i: i, k: d.k, q: d.q || 0, p: d.p, lo: h[0], hi: h[1] };
        if (d.live) { entry.live = true; entry.home = [d.p, d.q || 0]; }
        return entry;
      });
      live = decor.filter(function (d) { return d.live; });
      stone = {}; rides = {}; hands = {};
      syncLive();
      dis = {}; decoys = []; reveals = {}; notes = []; bursts = []; shots = [];
      cat = null; catShown = null; spot = null; dark = 0; flicker = 0;
      sale = { kind: '', name: '', warn: 0, left: 0 };
      setDark(false);
      tw = { kind: twistKind, phase: 'idle', at: 0, until: 0, msg: {} };
      twistAmbient = null; skyWant = null; skyK = 0;
      if (specOf(twistKind) && specOf(twistKind).reset) specOf(twistKind).reset.call(api);
      applySize();
      rigs = global.Rigs ? global.Rigs.build(map, rigCtx) : [];
    }

    /* The live props: solid where they stand now (the arena's own gates and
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
      hiders = pp.hiders || hiders;
      alive = pp.alive || 0;
      started = pp.started || 0;
      creak = pp.creak || 0;
      if (pp.dis) {
        dis = {};
        Object.keys(pp.dis).forEach(function (id) { dis[id] = pp.dis[id]; });
      }
      if (pp.decoys) decoys = pp.decoys;
      if (pp.reveals) {
        reveals = {};
        Object.keys(pp.reveals).forEach(function (id) {
          reveals[id] = { why: pp.reveals[id][0], left: pp.reveals[id][1] };
        });
      }
      twist = pp.twist || twist;
      if (twist.kind === 'blackout') {
        var was = dark > 0;
        dark = twist.dark || 0;
        if (dark > 0 && !was) setDark(true);
        if (dark <= 0 && was) setDark(false);
      }
      if (twist.kind === 'sale') {
        sale = { kind: twist.sale || '', name: twist.name || '', warn: twist.warn || 0, left: twist.left || 0 };
      }
      if (PLUGS[twistKind] && twist.phase && twist.phase !== tw.phase) {
        // joined in the middle of it: the clock as the state has it
        tw = { kind: twistKind, phase: twist.phase, at: nowS(), msg: twist,
               until: nowS() + (twist.phase === 'warn' ? (twist.warn || 0) : (twist.left || 0)) };
      }
      applySize();
    }

    /* Your own body is the size of what you are disguised as. */
    function applySize() {
      var local = client.local;
      if (!local) return;
      var mine = dis[client.myId];
      if (amHider() && mine && !arena.me.out) {
        myDis = mine[0]; myQ = mine[1]; myS = mine[2] || 1;
        local.size = size(myDis, myQ, myS);
      } else {
        delete local.size;
      }
    }

    // -------------------------------------------------------- sounds
    function audible(p) {
      var me = client.local.pos;
      var d = p ? Math.hypot(p[0] - me[0], p[1] - me[1], p[2] - me[2]) : 0;
      return Math.max(0.12, Math.min(1, 1.15 - d / 110));
    }
    function play(name, p, vol) {
      client.audio.play(name, { volume: (vol || 1) * audible(p) });
    }

    function noteBurst(p, colour) {
      for (var i = 0; i < 5; i++) {
        notes.push({ p: [p[0] + (Math.random() - 0.5) * 2, p[1] + 2, p[2] + (Math.random() - 0.5) * 2],
                     v: [(Math.random() - 0.5) * 2, 4 + Math.random() * 3, (Math.random() - 0.5) * 2],
                     t: 0, life: 1.6 + Math.random() * 0.6, c: colour || '#ffd23a', spin: Math.random() * 6 });
      }
    }

    function popBurst(p, colour, n) {
      var parts = client.particles;
      if (parts && parts.burst) parts.burst('confetti', [p[0], p[1] + 1.5, p[2]]);
      for (var i = 0; i < (n || 12); i++) {
        bursts.push({ p: [p[0], p[1] + 1, p[2]],
                      v: [(Math.random() - 0.5) * 12, 3 + Math.random() * 8, (Math.random() - 0.5) * 12],
                      t: 0, life: 0.7 + Math.random() * 0.5, c: colour || '#f2f0ea', s: 0.4 + Math.random() * 0.5 });
      }
    }

    // -------------------------------------------------------- messages
    var TAUNTS = ['pp_honk', 'pp_kazoo', 'pp_quack', 'pp_boing', 'pp_whistle', 'pp_toot', 'pp_cuckoo',
                  'pp_raspberry'];
    var messages = {
      ppd: function (msg) {
        var grown = msg.k && dis[msg.id] && (dis[msg.id][2] || 1) !== (msg.s || 1);
        if (msg.k) dis[msg.id] = msg.s ? [msg.k, msg.q || 0, msg.s] : [msg.k, msg.q || 0];
        else delete dis[msg.id];
        if (grown) {
          var gp = api.posOf(msg.id);
          if (gp && (amHider() || msg.id === client.myId)) popBurst(gp, '#ffffff', 8);
        }
        if (msg.id === client.myId) {
          if (msg.k && (msg.k !== myDis || grown)) play('pp_change', null, 0.7);
          applySize();
        } else if (msg.k) {
          var p = client.players[msg.id];
          if (p && amHider()) popBurst(p.pos, '#ffffff', 4);
        }
      },
      ppall: function (msg) {
        dis = msg.d || {};
        decoys = msg.decoys || [];
        if (msg.props) {
          msg.props.forEach(function (d) { standProp(d[0], d[1], d[2]); });
          syncLive();
        }
        hands = msg.held || {};
        applySize();
      },
      pps: function (msg) { applyState(msg.s); },
      ppx: function (msg) {
        var k = msg.k;
        var me = client.myId;
        notifyRigs('pp_' + k, msg);
        if (twistMessage(msg)) return;
        if (k === 'shot') {
          var colour = msg.h === 'prop' ? '#ff5a8a' : '#ffd23a';
          client.tracers.push({ a: msg.a, b: msg.b, t: 0, c: rgb(colour) });
          if (client.particles) client.particles.burst('impact', msg.b);
          play('pp_pop', msg.a, 0.5);
        } else if (k === 'hit') {
          client.audio.play('hit', { volume: 0.7 });
        } else if (k === 'wrong') {
          client.hud.toast('Wrong guess -- that was just a ' + esc(String(msg.what || 'prop').toLowerCase()), 'bad');
          client.audio.play('pp_wrong', { volume: 0.8 });
        } else if (k === 'became') {
          client.hud.toast('You are a <b>' + esc(msg.what) + '</b> now', 'good');
        } else if (k === 'fooled') {
          client.hud.toast('<b>' + esc(msg.by) + '</b> fell for your decoy!', 'good');
          client.audio.play('pp_honk', { volume: 0.6 });
        } else if (k === 'decoy') {
          decoys.push(msg.d);
          play('pp_change', [msg.d[2], msg.d[3], msg.d[4]], 0.6);
        } else if (k === 'decoy_pop') {
          decoys = decoys.filter(function (d) { return d[0] !== msg.id; });
          popBurst(msg.p, '#c8a070', 14);
          play('pp_poof', msg.p, 1);
        } else if (k === 'sniff') {
          sniffText = msg.d < 0 ? 'Nothing to sniff out round here' :
            'Sniffed something <b>' + esc(msg.band) + '</b> (' + msg.d + ' studs)';
          sniffUntil = performance.now() / 1000 + 4;
          client.audio.play('pp_sniff', { volume: 0.8 });
        } else if (k === 'glitter') {
          popBurst(msg.p, '#ff7ad8', 30);
          for (var g = 0; g < 26; g++) {
            var a = Math.random() * Math.PI * 2, r = Math.random() * msg.r;
            bursts.push({ p: [msg.p[0] + Math.cos(a) * r, msg.p[1] + 0.5, msg.p[2] + Math.sin(a) * r],
                          v: [0, 2 + Math.random() * 4, 0], t: 0, life: 1.4, c: ['#ff7ad8', '#ffd23a', '#7ad8ff'][g % 3],
                          s: 0.35 });
          }
          play('pp_glitter', msg.p, 1);
        } else if (k === 'taunt') {
          var tp = msg.p;
          noteBurst(tp, msg.why === 'creak' ? '#c8b090' : (msg.why === 'sniff' ? '#7affd8' : '#ffd23a'));
          play(msg.why === 'taunt' ? TAUNTS[(msg.n || 0) % TAUNTS.length] : 'pp_squeak', tp, 1);
        } else if (k === 'scurry') {
          var sp = client.players[msg.id];
          if (sp) play('pp_whoosh', sp.pos, 0.6);
          if (msg.id === me) client.audio.play('pp_whoosh', { volume: 0.7 });
        } else if (k === 'found') {
          popBurst(msg.p, '#ffd23a', 20);
          play('pp_found', msg.p, 1);
          delete dis[msg.id];
          if (msg.id === me) {
            arena.banner('FOUND!', '', 'bad', 2600);
            applySize();
          }
        } else if (k === 'last') {
          arena.banner("YOU'RE THE LAST ONE", '', 'bad', 3000);
          client.audio.play('pp_creak', { volume: 0.9 });
        } else if (k === 'release') {
          arena.banner(amHider() ? 'HERE THEY COME' : 'READY OR NOT!', '', 'go', 2200);
          client.audio.play('pp_release', { volume: 0.9 });
        } else if (k === 'creak') {
          arena.banner('The house creaks...', '', 'area', 1600);
          client.audio.play('pp_creak', { volume: 0.8 });
        } else if (k === 'reveal') {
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
        } else if (k === 'hand') {
          if (msg.what) hands[msg.id] = msg.what; else delete hands[msg.id];
        } else if (k === 'prop') {
          standProp(msg.i, msg.p, msg.q);
          syncLive();
          if (msg.p) play('pp_thud', msg.p, 0.5);
        } else if (k === 'cat') {
          play('pp_meow', msg.p, 1);
        } else if (k === 'hiss') {
          play('pp_hiss', msg.p, 1);
        } else if (k === 'flicker') {
          flicker = msg['in'] || 3;
          client.audio.play('pp_buzz', { volume: 0.7 });
        } else if (k === 'lights') {
          if (msg.on) {
            dark = 0; flicker = 0; setDark(false);
            client.audio.play('power', { volume: 0.6 });
          } else {
            dark = msg['for'] || 12; flicker = 0; setDark(true);
            client.audio.play('pp_dark', { volume: 0.8 });
            arena.banner('LIGHTS OUT', '', 'bad', 2200);
          }
        } else if (k === 'sale_warn') {
          sale = { kind: msg.kind, name: msg.name, warn: msg['in'] || 6, left: 0 };
          client.audio.play('pp_chime', { volume: 0.9 });
          arena.banner(myDis === msg.kind && amHider() ? 'FLASH SALE ON YOU -- CHANGE NOW!'
                       : 'FLASH SALE: ' + esc(String(msg.name).toUpperCase()), '', 'area', 3000);
        } else if (k === 'sale_on') {
          sale = { kind: msg.kind, name: msg.name, warn: 0, left: 10 };
          client.audio.play('pp_chime', { volume: 0.6 });
        } else if (k === 'alarm') {
          play('pp_alarm', msg.p, 1);
          arena.flashScreen('rgba(255,30,30,0.25)', 400);
        } else if (k === 'locked') {
          client.hud.toast(PLUGS[twistKind] ? PLUGS[twistKind].locked || 'You cannot do that just now'
                           : 'The spell holds you -- no changing until it wears off', 'bad');
        }
      }
    };

    // -------------------------------------------------- what you look at
    function look() {
      var cam = client.cameraPosition ? client.cameraPosition() : null;
      var dir = client.lookDirection();
      var eye = cam ? cam.eye : [client.local.pos[0], client.local.pos[1] + EYE, client.local.pos[2]];
      return { eye: eye, dir: dir };
    }

    function findPick() {
      if (!amProp()) return null;
      var ray = look();
      var phys = client.physics;
      var max = 40;
      var world = phys ? phys.rayDistance(ray.eye, ray.dir, max) : max;
      var me = client.local.pos;
      var best = null, bestT = world + 0.8;
      for (var i = 0; i < decor.length; i++) {
        var d = decor[i];
        if (d.held || Math.abs(d.p[0] - me[0]) > REACH + 4 || Math.abs(d.p[2] - me[2]) > REACH + 4) continue;
        var t = rayBox(ray.eye, ray.dir, d.lo, d.hi);
        if (t === null || t >= bestT) continue;
        var cx = (d.lo[0] + d.hi[0]) / 2, cy = (d.lo[1] + d.hi[1]) / 2, cz = (d.lo[2] + d.hi[2]) / 2;
        if (Math.hypot(cx - me[0], cy - me[1] - EYE, cz - me[2]) > REACH) continue;
        best = d; bestT = t;
      }
      return best;
    }

    /* Room for a hull here, or just beside? */
    function roomFor(k, q) {
      var phys = client.physics, pos = client.local.pos;
      var sz = size(k, q, myS);
      if (!phys || !phys.blocked) return pos.slice();
      if (!phys.blocked(pos[0], pos[1] + 0.05, pos[2], null, sz)) return pos.slice();
      var steps = [0.6, 1.2, 1.8];
      for (var s = 0; s < steps.length; s++) {
        for (var a = 0; a < 8; a++) {
          var ang = a * Math.PI / 4;
          var x = pos[0] + Math.cos(ang) * steps[s], z = pos[2] + Math.sin(ang) * steps[s];
          if (!phys.blocked(x, pos[1] + 0.05, z, null, sz)) return [x, pos[1], z];
        }
      }
      return null;
    }

    // -------------------------------------------------------- drawing
    function pushParts(renderer, parts, base, bob, alpha) {
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        var part = { t: p.t, p: [base[0] + p.p[0], base[1] + p.p[1] + (bob || 0), base[2] + p.p[2]],
                     s: p.s, c: p.c };
        if (p.r) part.r = p.r;
        if (p.m) part.m = p.m;
        if (p.dec) part.dec = p.dec;
        if (p.dw) part.dw = 1;
        if (alpha !== undefined) part.a = alpha;
        else if (p.a !== undefined) part.a = p.a;
        renderer.push(part);
      }
    }

    function rawBox(renderer, x, y, z, sx, sy, sz, colour, o) {
      o = o || {};
      renderer.pushRaw(o.kind || 'box', x, y, z, 0, o.yaw || 0, 0, sx, sy, sz, rgb(colour),
                       o.a === undefined ? 1 : o.a, 0, o.m || 0, o.e || 0, null);
    }

    function drawCat(renderer, time) {
      if (!catShown) return;
      var c = catShown;
      var yaw = c.yaw, cs = Math.cos(yaw), sn = Math.sin(yaw);
      function at(lx, ly, lz) { return [c.p[0] + lx * cs + lz * sn, c.p[1] + ly, c.p[2] - lx * sn + lz * cs]; }
      var walking = c.mode === 0 || c.mode === 2;
      var sit = c.mode === 3 || c.mode === 1;
      var step = walking ? Math.sin(time * (c.mode === 2 ? 22 : 13)) * 0.22 : 0;
      var fur = '#d8873a', dark = '#a85a22', light = '#f4e0c0';
      function box(lx, ly, lz, sx, sy, sz, colour, kind) {
        var p = at(lx, ly, lz);
        renderer.pushRaw(kind || 'box', p[0], p[1], p[2], 0, yaw, 0, sx, sy, sz, rgb(colour), 1, 0, 0, 0, null);
      }
      if (sit) {
        box(0, 0.75, -0.2, 0.9, 1.1, 1.1, fur, 'rbox');
        box(0, 0.45, 0.4, 0.8, 0.5, 0.5, light, 'rbox');
      } else {
        box(0, 0.85, 0, 0.8, 0.7, 1.7, fur, 'rbox');
        box(0, 0.85, 0.3, 0.6, 0.5, 0.7, light, 'rbox');
      }
      var hy = sit ? 1.65 : 1.35, hz = sit ? 0.35 : 0.95;
      box(0, hy, hz, 0.8, 0.7, 0.7, fur, 'rbox');
      box(-0.24, hy + 0.48, hz - 0.05, 0.22, 0.32, 0.12, dark, 'cone');
      box(0.24, hy + 0.48, hz - 0.05, 0.22, 0.32, 0.12, dark, 'cone');
      box(-0.18, hy + 0.08, hz + 0.36, 0.12, 0.14, 0.04, c.mode === 1 ? '#7aff8a' : '#2a2a2a', 'sph');
      box(0.18, hy + 0.08, hz + 0.36, 0.12, 0.14, 0.04, c.mode === 1 ? '#7aff8a' : '#2a2a2a', 'sph');
      box(0, hy - 0.08, hz + 0.37, 0.12, 0.08, 0.04, '#f07aa8', 'box');
      if (!sit) {
        [[-0.26, 0.6], [0.26, 0.6], [-0.26, -0.6], [0.26, -0.6]].forEach(function (l, i) {
          box(l[0], 0.25, l[1] + (i % 2 ? step : -step), 0.2, 0.5, 0.2, fur, 'box');
        });
      }
      var wag = Math.sin(time * 3) * 0.3;
      box(wag * 0.4, sit ? 0.3 : 1.1, sit ? -0.7 : -1.0, 0.16, 0.16, 1.2, dark, 'box');
      if (c.mode === 1) {
        var q = at(0, hy + 1.6 + Math.abs(Math.sin(time * 6)) * 0.2, hz);
        renderer.pushRaw('box', q[0], q[1], q[2], 0, 0, 0, 0.25, 0.8, 0.25, rgb('#ffd23a'), 1, 0, 2, 0, null);
        renderer.pushRaw('box', q[0], q[1] - 0.65, q[2], 0, 0, 0, 0.25, 0.25, 0.25, rgb('#ffd23a'), 1, 0, 2, 0, null);
      }
    }

    /* What a hider shown up by the place's own twist reads, and the mark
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
      var top = pos[1] + sz.h + 1.2 + Math.sin(time * 4) * 0.2;
      if (r.why === 'glitter') {
        for (var i = 0; i < 6; i++) {
          var a = time * 2 + i * 1.05;
          rawBox(renderer, pos[0] + Math.cos(a) * (sz.w * 0.7 + 0.4), pos[1] + (i % 3) * sz.h * 0.4 + 0.3,
                 pos[2] + Math.sin(a) * (sz.d * 0.7 + 0.4), 0.25, 0.25, 0.25,
                 ['#ff7ad8', '#ffd23a', '#7ad8ff'][i % 3], { m: 2, kind: 'sph' });
        }
      } else if (r.why === 'sale') {
        var p = [pos[0], top + 0.6, pos[2]];
        renderer.pushRaw('box', p[0], p[1], p[2], 0, time * 1.5, 0, 2.2, 1.3, 0.12, rgb('#f2c230'), 1, 0, 0, 0,
                         global.Textures && Textures.decal ? Textures.decal('t~SALE!~#f2c230~#c82a2a~1.70') : null);
        rawBox(renderer, p[0], p[1] + 0.9, p[2], 0.06, 0.6, 0.06, '#8a8a8a');
      } else if (r.why === 'alarm') {
        rawBox(renderer, pos[0], top, pos[2], 1.0, 1.0, 1.0, Math.floor(time * 6) % 2 ? '#ff2a2a' : '#7a0a0a',
               { m: 2, kind: 'sph' });
      } else if (r.why === 'cat') {
        rawBox(renderer, pos[0], top + 0.4, pos[2], 0.3, 1.0, 0.3, '#ffd23a', { m: 2 });
        rawBox(renderer, pos[0], top - 0.4, pos[2], 0.3, 0.3, 0.3, '#ffd23a', { m: 2 });
      } else if (TWISTS[r.why]) {
        if (TWISTS[r.why].mark) TWISTS[r.why].mark.call(api, renderer, pos, sz, top, time, id);
      } else plugMark(renderer, pos, sz, top, time, id, r.why);
    }

    function drawSpot(renderer, time) {
      if (!spot) return;
      var top = spot[1] + 24;
      renderer.pushRaw('cyl', spot[0], (spot[1] + top) / 2, spot[2], 0, 0, 0, spot[3] * 2, top - spot[1], spot[3] * 2,
                       rgb('#fff6c8'), 0.12, 0, 3, 0, null);
      renderer.pushRaw('cyl', spot[0], spot[1] + 0.08, spot[2], 0, 0, 0, spot[3] * 2, 0.06, spot[3] * 2,
                       rgb('#fff6c8'), 0.35, 0, 2, 0, null);
    }

    // ------------------------------------------- the newer places' twists
    /* Each of the newer twists is a cycle the server runs -- a warning, a
       spell of it, quiet again -- told as ppx {k: 'tw', kind, phase: 'warn'
       | 'on' | 'off', in, for, ...}; its own moments come as ppx kinds of
       its own.  TWISTS (filled in below the plugin's helpers) says how each
       one looks and sounds here: warn/on/off(msg), messages {kind: fn},
       draw(renderer, dt, time), hud(state) -> text, reveal: the toast a
       hider gets, mark(renderer, pos, size, time): what floats over a hider
       it gave away, gravity() -> scale, ambient() -> colour. */
    var TWISTS = {};
    var tw = { kind: '', phase: 'idle', at: 0, until: 0, msg: {} };
    var mapExtra = {};
    function nowS() { return performance.now() / 1000; }

    // (the ones kept here, and the ones the places' own scripts register)
    function specOf(kind) { return TWISTS[kind] || PLUGS[kind] || null; }
    function twistSpec() { return specOf(twistKind); }

    function twistMessage(msg) {
      if (msg.k === 'tw') {
        var spec = specOf(msg.kind) || {};
        var phase = msg.phase === 'off' ? 'idle' : msg.phase;
        tw = { kind: msg.kind, phase: phase, at: nowS(), msg: msg,
               until: nowS() + (phase === 'warn' ? (msg['in'] || 0) : (msg['for'] || 0)) };
        twist.phase = phase;
        if (spec[msg.phase]) spec[msg.phase].call(api, msg);
        if (spec.ambient) applyTwistAmbient();
        return true;
      }
      var own = twistSpec();
      if (own && own.messages && own.messages[msg.k]) {
        own.messages[msg.k].call(api, msg);
        return true;
      }
      return false;
    }

    /* A twist that dims the place (cosmic bowling's black light) says what
       the ambient light is while it is on. */
    var twistAmbient = null;
    function applyTwistAmbient() {
      var own = twistSpec(), r = client.renderer;
      if (!own || !own.ambient || !r || !r.setAmbient) return;
      var want = own.ambient.call(api, tw);
      if (want === twistAmbient) return;
      twistAmbient = want;
      r.setAmbient(want || (client.map && client.map.ambient) || '#a0a8b8');
    }

    /* ``ambient`` is only the light from below (walls, undersides).  A twist
       of a place's own that changes the whole mood gives a ``sky`` while it
       does: the sky, the sun's colour (tint), the light from above and the
       fog (horizon) fade over to it, and back when it gives none. */
    var skyWant = null, skyK = 0;
    function applyTwistSky(dt) {
      var own = PLUGS[twistKind], r = client.renderer, base = client.map && client.map.sky;
      if (!r || !r.setSky || !base || !(skyK || (own && own.sky))) return;
      var want = own && own.sky ? own.sky.call(api, tw) : null, was = skyK;
      if (want) skyWant = want;
      skyK = Math.max(0, Math.min(1, skyK + (want ? dt : -dt) / 0.9));
      if (skyK === was && !want) return;
      var out = {}, k = skyK * skyK * (3 - 2 * skyK);
      [['top', '#6fa8dc'], ['horizon', '#cfe3f5'], ['tint', '#ffffff']].forEach(function (c) {
        var from = base[c[0]] || c[1];
        out[c[0]] = mixed(from, skyWant[c[0]] || from, k);
      });
      out.sun = base.sun;
      out.clouds = base.clouds === undefined ? 0.55 : base.clouds;
      if (skyWant.clouds !== undefined) out.clouds += (skyWant.clouds - out.clouds) * k;
      r.setSky(out);
    }

    function drawTwist(renderer, dt, time) {
      var own = twistSpec();
      if (!own) return;
      applyTwistSky(dt);
      if (own.ambient) applyTwistAmbient();
      if (own.draw) own.draw.call(api, renderer, dt, time);
    }

    /* What the twist plugins may use of the plugin's own. */
    var api = {
      client: client, arena: arena,
      tw: function () { return tw; },
      state: function () { return twist; },
      kinds: function () { return kinds; },
      kindName: function (k) { return kindName(k); },
      size: function (k, q) { return size(k, q); },
      partsOf: function (k, q) { return partsOf(k, q); },
      dis: function () { return dis; },
      decor: function () { return decor; },
      reveals: function () { return reveals; },
      amHider: function () { return amHider(); },
      amProp: function () { return amProp(); },
      play: function (name, p, vol) { play(name, p, vol); },
      sound2d: function (name, vol) { client.audio.play(name, { volume: vol === undefined ? 1 : vol }); },
      banner: function (title, sub, kind, ms) { arena.banner(title, sub || '', kind || 'area', ms || 2600); },
      toast: function (text, kind) { client.hud.toast(text, kind); },
      flash: function (colour, ms) { arena.flashScreen(colour, ms); },
      burst: function (p, colour, n) { popBurst(p, colour, n); },
      notes: function (p, colour) { noteBurst(p, colour); },
      rawBox: function (renderer, x, y, z, sx, sy, sz, colour, o) { rawBox(renderer, x, y, z, sx, sy, sz, colour, o); },
      pushParts: function (renderer, parts, base, bob, alpha) { pushParts(renderer, parts, base, bob, alpha); },
      posOf: function (id) {
        if (String(id) === String(client.myId)) return client.local.pos;
        var p = client.players[id];
        return p ? p.pos : null;
      },
      rgb: rgb, esc: esc,
      // how far along a ray a [w, h, d] standing at a point is, or null
      rayAt: function (origin, dir, at, size) {
        return rayBox(origin, dir, [at[0] - size[0] / 2, at[1], at[2] - size[2] / 2],
          [at[0] + size[0] / 2, at[1] + size[1], at[2] + size[2] / 2]);
      },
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
      has: function (id) { return hands[id] || ''; },         // what is in their hand (Twist.give)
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

    /* Somebody as the place's own twist has them: posed by it, what it gave
       them in their right hand (its parts drawn from the palm, z the way they
       face), and grey if they are stone. */
    function asTwisted(id, parts, pos, hider, yaw) {
      var own = PLUGS[twistKind], held = frozen(id), what = hands[id];
      if (what && own && own.held && own.held[what]) {
        var c = Math.cos(yaw || 0), s = Math.sin(yaw || 0), lift = hider ? 1.2 : 2.7, off = hider ? 1.7 : 1.45;
        var palm = [pos[0] - c * off + s * 1.1, pos[1] + lift, pos[2] + s * off + c * 1.1], more = [];
        drawPosed({ push: function (p) { more.push(p); } }, own.held[what], palm, { yaw: yaw || 1e-6 });
        parts = parts.concat(more);
      }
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

    function aOrAn(name) { return /^[aeiou]/i.test(name) ? 'an' : 'a'; }
    function article(name) {
      name = String(name || 'thing').toLowerCase();
      return aOrAn(name) + ' ' + esc(name);
    }

    /* Within ``far`` of the eye: the places' real props of ``key`` and the
       hiders wearing it, nearest first (a twist marks both alike). */
    function lookalikes(key, far, limit) {
      var eye = rigEye(), out = [];
      for (var i = 0; i < decor.length; i++) {
        var d = decor[i];
        if (d.k !== key) continue;
        var dd = Math.hypot(d.p[0] - eye[0], d.p[2] - eye[2]);
        if (dd < far) out.push({ p: d.p, h: d.hi[1] - d.lo[1], d: dd, id: 'd' + i });
      }
      Object.keys(dis).forEach(function (id) {
        if (dis[id][0] !== key) return;
        var p = api.posOf(id);
        if (!p) return;
        var dd = Math.hypot(p[0] - eye[0], p[2] - eye[2]);
        if (dd < far) out.push({ p: p, h: size(key, dis[id][1]).h, d: dd, id: 'p' + id });
      });
      out.sort(function (a, b) { return a.d - b.d; });
      return out.slice(0, limit || 60);
    }

    // ---- the transfiguration (Hollowmere Academy)
    TWISTS.transfig = {
      warn: function (msg) {
        this.banner('TRANSFIGURATION!', 'Every hider becomes ' + article(msg.name) + ' in ' +
                    Math.ceil(msg['in'] || 6) + 's', 'area', 3400);
        this.sound2d('pp_toll', 0.9);
        if (this.amProp()) this.toast('The spell will make you ' + article(msg.name) + ' -- get to where they belong!', 'bad');
      },
      on: function (msg) {
        this.flash('rgba(150,90,255,0.35)', 600);
        this.sound2d('pp_zap', 0.9);
        if (this.amProp()) this.toast('You are ' + article(msg.name) + ' now -- the spell holds for ' + Math.ceil(msg['for'] || 14) + 's', 'bad');
      },
      off: function () { this.sound2d('pp_unzap', 0.6); },
      messages: {
        tf_zap: function (msg) {
          if (!amHider()) return;
          (msg.ids || []).forEach(function (id) {
            var p = api.posOf(id);
            if (p) popBurst(p, '#b48aff', 10);
          });
        }
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>Transfiguration</b> in ' + Math.ceil(st.warn || 0) + 's: every hider becomes ' + article(st.name);
        if (st.phase === 'on') return '<b>TRANSFIGURED</b>: every hider is ' + article(st.name) + ' (' + Math.ceil(st.left || 0) + 's)';
        return 'when the bell tolls, the spell lands';
      },
      /* While it holds, every one of the thing glimmers alike -- the real
         ones and the hiders -- so the sparkle gives nobody away; being
         where they do not belong does. */
      draw: function (renderer, dt, time) {
        if (tw.phase !== 'on' && twist.phase !== 'on') return;
        var key = (tw.msg && tw.msg.what) || twist.what;
        if (!key) return;
        lookalikes(key, 110, 50).forEach(function (o, n) {
          for (var i = 0; i < 3; i++) {
            var a = time * 1.6 + i * 2.09 + n;
            var y = o.p[1] + o.h * (0.3 + 0.35 * ((i + Math.sin(time * 2 + n)) % 2)) + 0.4;
            var s = 0.22 + 0.12 * Math.sin(time * 6 + i + n);
            rawBox(renderer, o.p[0] + Math.cos(a) * 1.3, y, o.p[2] + Math.sin(a) * 1.3, s, s, s,
                   i % 2 ? '#c8a8ff' : '#fff2b0', { m: 2, kind: 'sph' });
          }
        });
      }
    };

    // ---- the health inspector (Le Grand Chef)
    var insp = { at: null, shown: null, yaw: 0, mode: 0, room: '', walked: 0 };
    /* The inspector: one of the map's mannequins (static/js/game/mannequin.js,
       through PPRigs.person) in a bowler, a tie and his lanyard, his
       clipboard on his arm; ``mode`` 1 is writing (stopped, the magnifying
       glass up at his eye, a question over his head).  His stride is the
       ground he has covered, so his feet keep to his pace. */
    function drawInspector(renderer, time) {
      var s = insp.shown, R = global.Rigs, M = global.Mannequin, PP = global.PPRigs;
      if (!s || !R || !M || !PP || !PP.person) return;
      var pen = new R.Pen(renderer), f = R.frame(s, insp.yaw, 1);
      var writing = insp.mode === 1;
      var o = writing ? M.idle(time, 3) : PP.stride(insp.walked, 0.45);
      o = M.merge(o, { t: time, hat: 'bowler', hatColour: '#5a3a24', band: '#2a1a10', kit: [{ k: 'tie', c: '#3a2a1a' }, 'lanyard'],
                       holdL: 'clipboard', aimL: PP.handAt(1, 0.45, 1.6) });
      if (writing) {
        o.aimR = [-0.3, 2.7, 1.2]; o.hold = 'loupe'; o.nod = 0.25; o.turn = Math.sin(time * 0.9) * 0.3;
      } else {
        o.nod = 0.15; o.turn = Math.sin(time * 0.7) * 0.35;
      }
      PP.person(pen, f, o);
      if (writing) {
        // a question mark over him
        var q = [s[0], s[1] + 7.0 + Math.abs(Math.sin(time * 5)) * 0.3, s[2]];
        renderer.pushRaw('box', q[0], q[1], q[2], 0, time, 0, 0.3, 0.9, 0.3, rgb('#ffffff'), 1, 0, 2, 0, null);
        renderer.pushRaw('box', q[0], q[1] - 0.8, q[2], 0, 0, 0, 0.3, 0.3, 0.3, rgb('#ffffff'), 1, 0, 2, 0, null);
      }
    }

    TWISTS.inspector = {
      reset: function () { insp = { at: null, shown: null, yaw: 0, mode: 0, room: '', walked: 0 }; },
      warn: function (msg) {
        this.banner('THE HEALTH INSPECTOR!', 'He is touring ' + esc((msg.tour || []).join(', ')), 'area', 3600);
        this.sound2d('pp_doorbell', 0.9);
        if (this.amProp()) this.toast('Be something the room you are in actually has!', 'bad');
      },
      on: function () { this.sound2d('pp_hmm', 0.8); },
      off: function () { insp.at = null; insp.shown = null; },
      messages: {
        insp_room: function (msg) {
          insp.room = msg.room || '';
          this.banner('Inspecting ' + esc(msg.room || 'a room'), '', 'area', 1800);
        },
        ticket: function (msg) {
          popBurst(msg.p, '#ff4a3a', 14);
          play('pp_stamp', msg.p, 1);
        }
      },
      snapshot: function (ax) {
        if (!ax.insp) { insp.at = null; return; }
        insp.at = [ax.insp[0], ax.insp[1], ax.insp[2]];
        insp.mode = ax.insp[4];
        var dy = ((ax.insp[3] - insp.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
        insp.yaw += dy * 0.5;
        if (!insp.shown || Math.hypot(insp.shown[0] - insp.at[0], insp.shown[2] - insp.at[2]) > 14) insp.shown = insp.at.slice();
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>The health inspector</b> is at the door (' + Math.ceil(st.warn || 0) + 's)';
        if (st.phase === 'on') return '<b>INSPECTION</b>' + (insp.room ? ' in ' + esc(insp.room) : '') + ': be what the room has';
        return 'the inspector calls now and then';
      },
      reveal: 'The inspector wrote you up -- you do not belong in here!',
      mark: function (renderer, pos, sz, top, time) {
        renderer.pushRaw('box', pos[0], top + 0.5, pos[2], 0, time * 1.2, 0.2, 1.6, 2.0, 0.1, rgb('#f4f0e8'), 1, 0, 0, 0,
                         global.Textures && Textures.decal ? Textures.decal('t~VIOLATION~#f4f0e8~#c82a2a~0.80') : null);
        rawBox(renderer, pos[0], top + 1.7, pos[2], 0.4, 0.4, 0.4, '#c83a2a', { m: 2, kind: 'sph' });
      },
      draw: function (renderer, dt, time) {
        if (!insp.at) return;
        var k = Math.min(1, dt * 8);
        var dx = (insp.at[0] - insp.shown[0]) * k, dz = (insp.at[2] - insp.shown[2]) * k;
        insp.shown[0] += dx;
        insp.shown[1] += (insp.at[1] - insp.shown[1]) * k;
        insp.shown[2] += dz;
        insp.walked += Math.hypot(dx, dz);
        drawInspector(renderer, time);
      }
    };

    // ---- the engine (Fire Station No. 9): it rolls out on a call
    var eng = { at: null, shown: null, yaw: 0, route: [], siren: 0 };
    function drawEngine(renderer, time) {
      var s = eng.shown;
      if (!s) return;
      var yaw = eng.yaw, cs = Math.cos(yaw), sn = Math.sin(yaw);
      function at(lx, ly, lz) { return [s[0] + lx * cs + lz * sn, s[1] + ly, s[2] - lx * sn + lz * cs]; }
      function box(lx, ly, lz, sx, sy, sz, colour, o) {
        var p = at(lx, ly, lz);
        renderer.pushRaw((o && o.kind) || 'box', p[0], p[1], p[2], (o && o.rx) || 0, yaw + ((o && o.ry) || 0),
                         (o && o.rz) || 0, sx, sy, sz, rgb(colour), (o && o.a !== undefined) ? o.a : 1, 0,
                         (o && o.m) || 0, 0, null);
      }
      var red = '#c8241e', chrome = '#d8dce2';
      // wheels, the body, the cab at the front (+z), its windows
      [[-3.0, 5.6], [3.0, 5.6], [-3.0, -3.2], [3.0, -3.2], [-3.0, -5.8], [3.0, -5.8]].forEach(function (w) {
        box(w[0], 1.3, w[1], 1.0, 2.6, 2.6, '#1a1a1a', { kind: 'cyl', rz: Math.PI / 2 });
        box(w[0] * 1.04, 1.3, w[1], 1.04, 1.2, 1.2, chrome, { kind: 'cyl', rz: Math.PI / 2, m: 1 });
      });
      box(0, 1.0, 0, 6.4, 0.8, 16.0, '#2a2a2a');
      box(0, 3.4, -2.0, 6.8, 4.0, 12.0, red, { m: 1 });
      box(0, 4.2, 6.2, 6.8, 5.6, 4.4, red, { m: 1 });
      box(0, 5.6, 8.42, 6.0, 2.2, 0.06, '#9ad0e8', { m: 3, a: 0.8 });
      box(3.42, 5.6, 6.6, 0.06, 1.8, 2.6, '#9ad0e8', { m: 3, a: 0.8 });
      box(-3.42, 5.6, 6.6, 0.06, 1.8, 2.6, '#9ad0e8', { m: 3, a: 0.8 });
      box(0, 2.6, 6.2, 6.9, 0.5, 4.5, '#f4f4f4');
      box(0, 2.6, -2.0, 6.9, 0.5, 12.1, '#f4f4f4');
      box(0, 1.6, 8.6, 6.8, 1.0, 0.5, chrome, { m: 1 });
      box(-2.4, 2.6, 8.46, 1.0, 0.8, 0.1, '#fff4c8', { m: 2 });
      box(2.4, 2.6, 8.46, 1.0, 0.8, 0.1, '#fff4c8', { m: 2 });
      // two of the crew in the cab, helmets on: mannequins (through
      // PPRigs.person) sat facing the road, hands up on the dash
      var R = global.Rigs, PP = global.PPRigs;
      if (R && PP && PP.person) {
        var pen = new R.Pen(renderer);
        [-1.4, 1.4].forEach(function (x, i) {
          var cp = at(x, 1.4, 6.0);
          PP.person(pen, R.frame([cp[0], cp[1] - 1.0, cp[2]], yaw, 1),
                    { sit: 'chair', seat: 1.0, hat: 'fire', hatColour: i ? '#f2c230' : '#1c1c20', t: time, ll: 0, rl: 0,
                      aimL: PP.handAt(1, 0.5, 1.3), aimR: PP.handAt(-1, -0.5, 1.3), turn: Math.sin(time * 0.6 + i * 2) * 0.3 });
        });
      }
      // the ladder on top, the hose bed, the panels' chrome
      box(-1.6, 5.7, -2.0, 0.24, 0.3, 13.0, chrome, { m: 1 });
      box(1.6, 5.7, -2.0, 0.24, 0.3, 13.0, chrome, { m: 1 });
      for (var r = 0; r < 9; r++) box(0, 5.7, -8.0 + r * 1.5, 3.2, 0.16, 0.2, chrome, { m: 1 });
      box(0, 5.5, -2.0, 3.8, 0.2, 13.4, '#3a3a3a');
      for (var k = 0; k < 4; k++) box(-3.42, 3.4, -6.0 + k * 2.6, 0.06, 2.6, 2.2, chrome, { m: 1 });
      for (var k2 = 0; k2 < 4; k2++) box(3.42, 3.4, -6.0 + k2 * 2.6, 0.06, 2.6, 2.2, chrome, { m: 1 });
      // the light bar, red and white, flashing in turn
      var flip = Math.sin(time * 18) > 0;
      box(-1.6, 7.25, 6.6, 2.6, 0.5, 0.9, flip ? '#ff2a2a' : '#5a0a0a', { m: flip ? 2 : 0 });
      box(1.6, 7.25, 6.6, 2.6, 0.5, 0.9, flip ? '#5a0a0a' : '#ff2a2a', { m: flip ? 0 : 2 });
      box(0, 7.25, 6.6, 0.6, 0.5, 0.9, Math.sin(time * 9) > 0 ? '#ffffff' : '#8a8a8a', { m: 2 });
      // headlight beams on the road ahead
      var a = at(0, 2.6, 8.6), b = at(0, 0.4, 22.0);
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      renderer.pushRaw('box', mid[0], mid[1], mid[2], 0, yaw, 0, 6.0, 0.2, 13.0, rgb('#fff4c8'), 0.12, 0, 2, 0, null);
    }
    function drawLane(renderer, time) {
      var route = eng.route, blink = Math.sin(time * 10) > 0;
      for (var i = 0; i + 1 < route.length; i++) {
        var a = route[i], b = route[i + 1];
        var dx = b[0] - a[0], dz = b[2] - a[2], d = Math.hypot(dx, dz);
        if (d < 1) continue;
        var yaw = Math.atan2(dx, dz);
        for (var u = 3; u < d; u += 7) {
          var k = u / d;
          renderer.pushRaw('box', a[0] + dx * k, a[1] + (b[1] - a[1]) * k + 0.12, a[2] + dz * k, 0, yaw, 0,
                           5.6, 0.06, 1.4, rgb((Math.floor(u / 7) % 2 === 0) === blink ? '#ff3a2a' : '#f4f4f4'),
                           0.85, 0, 2, 0, null);
        }
      }
    }
    TWISTS.engine = {
      reset: function () {
        var ex = this.extra ? this.extra() : {};
        eng = { at: null, shown: null, yaw: 0, route: (ex && ex.engine_route) || [], siren: 0 };
      },
      warn: function () {
        this.banner('CALL OUT!', 'The engine is rolling -- clear the lane', 'area', 3200);
        this.sound2d('pp_firebell', 0.9);
        if (this.amProp()) this.toast('Get out of the engine\'s lane!', 'bad');
      },
      on: function () { this.sound2d('pp_siren', 0.7); },
      off: function () { eng.at = null; eng.shown = null; },
      messages: {
        bumped: function (msg) {
          popBurst(msg.from || msg.p, '#ffd23a', 18);
          play('pp_thud', msg.from || msg.p, 1);
          if (String(msg.id) === String(client.myId)) this.toast('Knocked flying by the engine!', 'bad');
        }
      },
      snapshot: function (ax) {
        if (!ax.engine) { eng.at = null; return; }
        eng.at = [ax.engine[0], ax.engine[1], ax.engine[2]];
        var dy = ((ax.engine[3] - eng.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
        eng.yaw += dy * 0.6;
        if (!eng.shown || Math.hypot(eng.shown[0] - eng.at[0], eng.shown[2] - eng.at[2]) > 24) eng.shown = eng.at.slice();
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>CALL OUT</b> -- the engine rolls in ' + Math.ceil(st.warn || 0) + 's: clear the lane';
        if (st.phase === 'on') return '<b>THE ENGINE IS OUT</b> -- keep out of its way';
        return 'the station gets calls';
      },
      reveal: 'Knocked flying by the fire engine!',
      mark: function (renderer, pos, sz, top, time) {
        // stars going round a dizzy head
        for (var i = 0; i < 3; i++) {
          var a = time * 4 + i * Math.PI * 2 / 3;
          rawBox(renderer, pos[0] + Math.cos(a) * 1.1, top + 0.6 + Math.sin(time * 6 + i) * 0.15, pos[2] + Math.sin(a) * 1.1,
                 0.45, 0.45, 0.45, '#ffe23a', { m: 2, kind: 'sph' });
        }
      },
      draw: function (renderer, dt, time) {
        if (tw.phase === 'warn' && eng.route.length) drawLane(renderer, time);
        if (!eng.at) return;
        if (!eng.shown) eng.shown = eng.at.slice();
        var k = Math.min(1, dt * 10);
        eng.shown[0] += (eng.at[0] - eng.shown[0]) * k;
        eng.shown[1] += (eng.at[1] - eng.shown[1]) * k;
        eng.shown[2] += (eng.at[2] - eng.shown[2]) * k;
        eng.siren -= dt;
        if (eng.siren <= 0) { eng.siren = 1.7; play('pp_siren', eng.shown, 0.9); }
        drawEngine(renderer, time);
      }
    };

    // ---- the gravity plates (the Starlight Orbital): anything with nothing
    // over it floats up
    var grav = { floating: {}, since: 0, bubbles: [] };
    TWISTS.gravity = {
      reset: function () { grav = { floating: {}, since: 0, bubbles: [] }; },
      warn: function () {
        this.banner('GRAVITY FAILURE', 'The plates are going -- get under something', 'area', 3200);
        this.sound2d('pp_klaxon', 0.8);
        if (this.amProp()) this.toast('Get under something -- a table, a bunk, a shelf!', 'bad');
      },
      on: function () {
        grav.since = performance.now() / 1000;
        this.sound2d('pp_powerdown', 0.8);
        this.flash('#6aa8ff', 400);
      },
      off: function () { grav.floating = {}; this.sound2d('pp_powerup', 0.7); },
      messages: {
        float: function (msg) {
          grav.floating = {};
          (msg.ids || []).forEach(function (id) { grav.floating[id] = true; });
          if (grav.floating[client.myId] && this.amProp()) this.toast('Nothing over you -- you are floating!', 'bad');
          (msg.ids || []).forEach(function (id) {
            var p = api.posOf(id);
            if (p) popBurst([p[0], p[1] + 1, p[2]], '#9ad0ff', 10);
          });
        }
      },
      gravity: function () {
        if (tw.phase !== 'on') return 1;
        var since = performance.now() / 1000 - grav.since;
        if (grav.floating[client.myId] && this.amProp() && since < 4.5) return -0.035;
        return 0.22;
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>GRAVITY FAILURE</b> in ' + Math.ceil(st.warn || 0) + 's -- get under something';
        if (st.phase === 'on') return '<b>ZERO-G</b> -- whatever floats is a hider';
        return 'the gravity plates are not what they were';
      },
      reveal: 'You floated up off the floor -- nothing over you!',
      mark: function (renderer, pos, sz, top, time) {
        for (var i = 0; i < 4; i++) {
          var k = (time * 0.8 + i / 4) % 1, a = i * 1.6 + time;
          rawBox(renderer, pos[0] + Math.cos(a) * 0.9, top + k * 2.4, pos[2] + Math.sin(a) * 0.9, 0.35, 0.35, 0.35,
                 '#9ad0ff', { m: 2, kind: 'sph', a: 1 - k });
        }
      },
      draw: function (renderer, dt, time) {
        if (tw.phase !== 'on') return;
        // loose things drifting about the floaters
        Object.keys(grav.floating).forEach(function (id) {
          var p = api.posOf(id);
          if (!p) return;
          for (var i = 0; i < 3; i++) {
            var a = time * 0.9 + i * 2.1;
            rawBox(renderer, p[0] + Math.cos(a) * 2.2, p[1] + 1.2 + Math.sin(time * 1.3 + i) * 0.8, p[2] + Math.sin(a) * 2.2,
                   0.3, 0.3, 0.3, ['#f08a2a', '#2ab0a8', '#eef0f2'][i], { kind: 'box' });
          }
        });
      }
    };

    // ---- cosmic bowling (Lucky Strike Lanes): the blacklights, the trails
    var cosmic = { prints: [], tint: false };
    function blacklight(on) {
      var r = client.renderer;
      if (!r || !r.setAmbient) return;
      if (on && !cosmic.tint) {
        if (baseAmbient === null) baseAmbient = (client.map && client.map.ambient) || '#a0a8b8';
        r.setAmbient('#3a2a6a');
        cosmic.tint = true;
      } else if (!on && cosmic.tint) {
        cosmic.tint = false;
        if (baseAmbient !== null && !dark) { r.setAmbient(baseAmbient); baseAmbient = null; }
      }
    }
    TWISTS.cosmic = {
      reset: function () { cosmic.prints = []; blacklight(false); },
      warn: function () {
        this.banner('COSMIC BOWLING', 'The blacklights are coming on -- freeze, or leave a trail', 'area', 3200);
        this.sound2d('pp_cosmic_warn', 0.8);
        if (this.amProp()) this.toast('Lights down soon -- anything that moves leaves glowing footprints!', 'bad');
      },
      on: function () {
        blacklight(true);
        this.sound2d('pp_cosmic_on', 0.8);
        this.flash('#8a4aff', 400);
      },
      off: function () { blacklight(false); this.sound2d('pp_powerup', 0.6); },
      messages: {
        prints: function (msg) {
          var now = performance.now() / 1000;
          (msg.p || []).forEach(function (m) { cosmic.prints.push({ p: m, at: now }); });
          if (cosmic.prints.length > 300) cosmic.prints.splice(0, cosmic.prints.length - 300);
        }
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>COSMIC BOWLING</b> in ' + Math.ceil(st.warn || 0) + 's -- freeze, or leave a trail';
        if (st.phase === 'on') return '<b>COSMIC BOWLING</b> -- follow the glowing footprints (' + Math.ceil(st.left || 0) + 's)';
        return 'the lanes go cosmic now and then';
      },
      draw: function (renderer, dt, time) {
        var now = performance.now() / 1000;
        cosmic.prints = cosmic.prints.filter(function (f) { return now - f.at < 12; });
        cosmic.prints.forEach(function (f, i) {
          var k = 1 - (now - f.at) / 12, m = f.p, yaw = m[3] || 0;
          var cs = Math.cos(yaw), sn = Math.sin(yaw), side = i % 2 ? 0.45 : -0.45;
          var x = m[0] + cs * side, z = m[2] - sn * side;
          var colour = ['#7aff4a', '#ff4ad8', '#4af0ff'][i % 3];
          renderer.pushRaw('box', x, m[1] + 0.06, z, 0, yaw, 0, 0.7, 0.05, 1.3, rgb(colour), 0.9 * k, 0, 2, 0, null);
          renderer.pushRaw('box', x, m[1] + 0.06, z + cs * 0.9, 0, yaw, 0, 0.55, 0.05, 0.45, rgb(colour), 0.9 * k, 0, 2, 0, null);
        });
      }
    };

    // ---- the cuckoo clocks (Tock & Sons Curiosities)
    var cuckoo = { lines: [] };
    TWISTS.cuckoo = {
      reset: function () { cuckoo.lines = []; },
      warn: function () {
        this.banner('THE CLOCKS ARE STRIKING', 'Every cuckoo points at the nearest hider -- get clear of the clocks', 'area', 3200);
        this.sound2d('pp_ticktock', 0.8);
        if (this.amProp()) this.toast('Get away from the cuckoo clocks before they strike!', 'bad');
      },
      on: function () { this.sound2d('pp_cuckoo', 0.9); },
      off: function () { cuckoo.lines = []; },
      messages: {
        cuckoo: function (msg) {
          var now = performance.now() / 1000;
          cuckoo.lines = (msg.at || []).map(function (a) { return { c: [a[0], a[1], a[2]], id: a[3], at: now }; });
          cuckoo.lines.forEach(function (l) {
            var p = api.posOf(l.id);
            if (p) popBurst([p[0], p[1] + 1.5, p[2]], '#ffd23a', 12);
          });
          if (cuckoo.lines.some(function (l) { return String(l.id) === String(client.myId); }) && this.amProp()) {
            this.toast('A cuckoo is pointing at you!', 'bad');
          }
        }
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>THE CLOCKS</b> strike in ' + Math.ceil(st.warn || 0) + 's -- keep clear of them';
        if (st.phase === 'on') return '<b>CUCKOO!</b> -- each cuckoo points at the nearest hider';
        return 'the clocks strike the hour now and then';
      },
      reveal: 'A cuckoo pointed you out!',
      draw: function (renderer, dt, time) {
        var now = performance.now() / 1000;
        cuckoo.lines = cuckoo.lines.filter(function (l) { return now - l.at < 6; });
        cuckoo.lines.forEach(function (l) {
          var p = api.posOf(l.id);
          if (!p) return;
          var k = 1 - (now - l.at) / 6, top = [p[0], p[1] + 3.0, p[2]];
          for (var i = 1; i < 14; i++) {
            var u = i / 14, bob = Math.sin(u * Math.PI) * 2.0;
            var x = l.c[0] + (top[0] - l.c[0]) * u, y = l.c[1] + (top[1] - l.c[1]) * u + bob, z = l.c[2] + (top[2] - l.c[2]) * u;
            if ((i + Math.floor(time * 10)) % 3 === 0) continue;
            renderer.pushRaw('sph', x, y, z, 0, 0, 0, 0.35, 0.35, 0.35, rgb('#ffd23a'), 0.9 * k, 0, 2, 0, null);
          }
          renderer.pushRaw('cone', top[0], top[1] + 1.2 + Math.sin(time * 6) * 0.3, top[2], Math.PI, 0, 0, 1.0, 1.4, 1.0,
                           rgb('#ffd23a'), k, 0, 2, 0, null);
        });
      }
    };

    // ---- the twister (the Big Red Barn): its track shown at the siren, the
    // funnel and its debris going over, hiders thrown
    var storm = { at: null, shown: null, track: [], spin: 0, howl: 0 };
    TWISTS.twister = {
      reset: function () { storm = { at: null, shown: null, track: [], spin: 0, howl: 0 }; },
      warn: function () {
        this.banner('TORNADO!', 'A twister is coming -- get under a roof', 'area', 3600);
        this.sound2d('pp_tornado_siren', 0.9);
        if (this.amProp()) this.toast('Twister! Get under a roof -- a barn, a shed, a tree!', 'bad');
      },
      on: function () { this.sound2d('pp_tornado', 0.8); },
      off: function () { storm.at = null; storm.shown = null; storm.track = []; },
      messages: {
        twister: function (msg) { storm.track = msg.track || []; },
        thrown: function (msg) {
          popBurst(msg.from || msg.p, '#c8b070', 22);
          if (msg.p) popBurst(msg.p, '#ffd23a', 14);
          play('pp_thud', msg.p || msg.from, 1);
          if (String(msg.id) === String(client.myId)) this.toast('Thrown by the twister!', 'bad');
        }
      },
      snapshot: function (ax) {
        if (!ax.twister) { storm.at = null; return; }
        storm.at = [ax.twister[0], ax.twister[1], ax.twister[2]];
        if (!storm.shown || Math.hypot(storm.shown[0] - storm.at[0], storm.shown[2] - storm.at[2]) > 30) storm.shown = storm.at.slice();
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>TORNADO</b> in ' + Math.ceil(st.warn || 0) + 's -- get under a roof';
        if (st.phase === 'on') return '<b>THE TWISTER</b> -- anything in the open in its path is thrown';
        return 'twisters cross the farm now and then';
      },
      reveal: 'Thrown by the twister!',
      mark: function (renderer, pos, sz, top, time) {
        for (var i = 0; i < 4; i++) {
          var a = time * 6 + i * Math.PI / 2;
          rawBox(renderer, pos[0] + Math.cos(a) * 1.4, top + 0.4 + i * 0.3, pos[2] + Math.sin(a) * 1.4,
                 0.4, 0.2, 0.4, '#8a6a3a', {});
        }
      },
      draw: function (renderer, dt, time) {
        if (tw.phase === 'warn' && storm.track.length) {
          for (var i = 0; i + 1 < storm.track.length; i++) {
            var a = storm.track[i], b = storm.track[i + 1], dx = b[0] - a[0], dz = b[2] - a[2], d = Math.hypot(dx, dz);
            for (var u = 4; u < d; u += 9) {
              var k = u / d, sp = time * 3 + u;
              renderer.pushRaw('cyl', a[0] + dx * k, a[1] + 0.15, a[2] + dz * k, 0, sp, 0, 5.0, 0.1, 5.0,
                               rgb(Math.sin(time * 6 + u) > 0 ? '#5a4a3a' : '#8a7a5a'), 0.6, 0, 2, 0, null);
            }
          }
        }
        if (!storm.at) return;
        if (!storm.shown) storm.shown = storm.at.slice();
        var k2 = Math.min(1, dt * 6);
        for (var j = 0; j < 3; j++) storm.shown[j] += (storm.at[j] - storm.shown[j]) * k2;
        storm.spin += dt * 5;
        storm.howl -= dt;
        if (storm.howl <= 0) { storm.howl = 2.2; play('pp_tornado', storm.shown, 1); }
        var p = storm.shown;
        for (var r = 0; r < 14; r++) {
          var h = r * 4.2, w = 3 + r * r * 0.22, sway = Math.sin(time * 1.3 + r * 0.4) * r * 0.35;
          renderer.pushRaw('cyl', p[0] + sway, p[1] + h + 2, p[2] + Math.cos(time + r * 0.3) * r * 0.25, 0, storm.spin * (1 + r * 0.05), 0,
                           w, 4.4, w, rgb(r % 2 ? '#6a6460' : '#7a746a'), 0.55, 0, 0, 0, null);
        }
        for (var q = 0; q < 16; q++) {
          var ang = storm.spin * 1.6 + q * 0.39, rad = 5 + (q % 4) * 3.5, hh = 2 + (q * 3.7) % 30;
          renderer.pushRaw('box', p[0] + Math.cos(ang) * rad, p[1] + hh, p[2] + Math.sin(ang) * rad, ang, ang * 2, 0,
                           0.8 + (q % 3) * 0.5, 0.2, 0.6, rgb(['#8a6a3a', '#c8b070', '#5a4a3a', '#a8282a'][q % 4]), 1, 0, 0, 0, null);
        }
      }
    };

    // ---- scene changes (the Theatre Royal)
    TWISTS.scene = {
      warn: function () {
        this.banner('SCENE CHANGE', 'Change your costume before the curtain goes up!', 'area', 3600);
        this.sound2d('pp_scene_call', 0.9);
        if (this.amProp()) this.toast('Scene change -- become something else, quick!', 'bad');
      },
      on: function () { this.sound2d('pp_curtain', 0.9); this.flash('#c8243a', 300); },
      messages: {
        scene: function (msg) {
          (msg.ids || []).forEach(function (id) {
            var p = api.posOf(id);
            if (p) popBurst([p[0], p[1] + 1.5, p[2]], '#ffd23a', 14);
          });
          if ((msg.ids || []).some(function (id) { return String(id) === String(client.myId); }) && this.amProp()) {
            this.toast('Caught in the same costume!', 'bad');
          }
        }
      },
      hud: function (st) {
        if (st.phase === 'warn') return '<b>SCENE CHANGE</b> -- new costumes in ' + Math.ceil(st.warn || 0) + 's';
        if (st.phase === 'on') return '<b>CURTAIN UP</b> -- whoever did not change is shown up';
        return 'the stage manager calls scene changes';
      },
      reveal: 'Caught in the same costume at the scene change!'
    };

    function drawFx(renderer, dt) {
      notes = notes.filter(function (n) {
        n.t += dt;
        if (n.t > n.life) return false;
        n.p[0] += n.v[0] * dt; n.p[1] += n.v[1] * dt; n.p[2] += n.v[2] * dt;
        var k = 1 - n.t / n.life;
        renderer.pushRaw('box', n.p[0], n.p[1], n.p[2], 0, n.spin + n.t * 3, 0, 0.18, 0.7, 0.18, rgb(n.c), k, 0, 2, 0, null);
        renderer.pushRaw('sph', n.p[0] - 0.22, n.p[1] - 0.35, n.p[2], 0, 0, 0, 0.5, 0.36, 0.36, rgb(n.c), k, 0, 2, 0, null);
        return true;
      });
      bursts = bursts.filter(function (b) {
        b.t += dt;
        if (b.t > b.life) return false;
        b.v[1] -= 22 * dt;
        b.p[0] += b.v[0] * dt; b.p[1] += b.v[1] * dt; b.p[2] += b.v[2] * dt;
        renderer.pushRaw('box', b.p[0], b.p[1], b.p[2], b.t * 5, b.t * 7, 0, b.s, b.s, b.s, rgb(b.c),
                         1 - b.t / b.life, 0, 2, 0, null);
        return true;
      });
    }

    // -------------------------------------------------------- the hud
    function roleChip() {
      if (!client.myTeam || arena.phase === 'intermission') { arena.setRole(''); return; }
      var team = client.myTeam;
      if (arena.me.out) {
        arena.setRole('<b>FOUND</b> &bull; watching the rest', 'out');
        return;
      }
      if (amHider()) {
        arena.setRole('<b style="color:' + TEAM_LIGHT[team] + '">HIDING</b> as ' + aOrAn(kindName(myDis)) + ' <b>' +
                      esc(kindName(myDis)) + '</b>' + (arena.me.rev ? ' &bull; <b style="color:#ff7a7a">SPOTTED</b>' : ''), team);
      } else {
        arena.setRole('<b style="color:' + TEAM_LIGHT[team] + '">SEEKING</b> &bull; find every hider', team);
      }
    }

    function hud(state) {
      var hid = arena.teamName(hiders), seek = arena.teamName(hiders === 'red' ? 'blue' : 'red');
      var sub = '';
      if (arena.phase === 'setup') {
        sub = '<b>' + esc(hid) + '</b> are hiding &bull; ' + esc(seek) + ' are counting';
      } else if (arena.phase === 'active') {
        sub = amHider() ? 'Stay still. Taunt for points. <b>E</b> become what you look at, <b>R</b> turn.'
          : 'Pop the props that are people. A wrong guess hurts.';
      }
      if (twist.kind === 'cat') sub += ' &bull; Mittens is about';
      else if (twist.kind === 'blackout') {
        sub += dark > 0 ? ' &bull; <b>LIGHTS OUT</b> (' + Math.ceil(dark) + 's)' : (flicker > 0 ? ' &bull; <b>the lights flicker...</b>' : '');
      } else if (twist.kind === 'sale' && sale.kind) {
        sub += sale.warn > 0 ? ' &bull; <b>Flash sale</b> on ' + esc(sale.name) + ' in ' + Math.ceil(sale.warn) + 's'
          : (sale.left > 0 ? ' &bull; <b>SALE ON ' + esc(String(sale.name).toUpperCase()) + '</b>' : '');
      } else if (twist.kind === 'alarm') sub += ' &bull; mind the searchlight';
      else if (specOf(twist.kind) && specOf(twist.kind).hud) {
        var line = specOf(twist.kind).hud.call(api, twist);
        if (line) sub += ' &bull; ' + line;
      }
      if (sniffText && performance.now() / 1000 < sniffUntil) sub += '<br>' + sniffText;
      if (creak > 0 && creak < 20 && arena.phase === 'active') sub += ' &bull; the house creaks in ' + Math.ceil(creak) + 's';
      return {
        left: { value: alive + '/' + (started || alive), label: hid + ' hidden', colour: TEAM_LIGHT[hiders] },
        right: { value: seek, label: 'seeking', colour: TEAM_LIGHT[hiders === 'red' ? 'blue' : 'red'] },
        sub: sub,
        bars: started ? [{ label: 'Still hidden', value: alive / Math.max(1, started), colour: TEAM[hiders],
                           text: alive + ' of ' + started }] : [],
        urgent: alive === 1 && started >= 3 && arena.phase === 'active'
      };
    }

    // -------------------------------------------------------- hooks
    return {
      init: function () { makeVeil(); },
      onMap: loadMap,
      onArea: function (msg) {
        arena.setRole('');
        stone = {}; rides = {}; hands = {};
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
      onState: function (state) { applyState(state.pp); },
      onSnapshot: function (msg) {
        var ax = msg.ax;
        var own = twistSpec();
        if (own && own.snapshot) {
          if (PLUGS[twistKind] === own) own.snapshot.call(api, (ax && ax.tw) || null);
          else own.snapshot.call(api, ax || {});
        }
        if (!ax) { cat = null; spot = null; return; }
        if (ax.cat) {
          cat = { p: [ax.cat[0], ax.cat[1], ax.cat[2]], yaw: ax.cat[3], mode: ax.cat[4] };
          if (!catShown || Math.hypot(catShown.p[0] - cat.p[0], catShown.p[2] - cat.p[2]) > 12) {
            catShown = { p: cat.p.slice(), yaw: cat.yaw, mode: cat.mode };
          }
        } else { cat = null; catShown = null; }
        spot = ax.spot || null;
      },
      onMe: function (me) {
        if (me.hiders) hiders = me.hiders;
        if (me.dis !== undefined && me.dis) {
          var by = (dis[client.myId] || [])[2];
          myDis = me.dis; myQ = me.q || 0;
          dis[client.myId] = by ? [myDis, myQ, by] : [myDis, myQ];
        }
        applySize();
        roleChip();
        var own = PLUGS[twistKind];
        if (own && own.me) own.me.call(api, me.tw || {});
      },
      onPhase: function () { roleChip(); notifyRigs('phase', { phase: arena.phase }); },
      messages: messages,
      hud: hud,
      prompt: function () {
        // E is the twist's when the rules say so (Twist.wants), whoever you are
        if (arena.me.e && !arena.me.out && arena.phase === 'active') return 'E: ' + arena.me.e;
        var own = PLUGS[twistKind], said = own && own.prompt ? own.prompt.call(api) : '';
        if (said) return said;
        if (amProp()) {
          var now = performance.now() / 1000;
          if (now - lastPick > 0.15) { pick = findPick(); lastPick = now; }
          if (pick && pick.k !== myDis) return 'E: become the ' + kindName(pick.k).toLowerCase() + ' · R: turn';
          return 'Look at something and press E to become it · R: turn';
        }
        if (arena.phase === 'setup' && !amHider()) return 'Eyes shut -- the pen opens soon';
        return '';
      },
      thirdPerson: function () { return amProp(); },
      camera: function () {
        if (!amProp()) return null;
        var pos = client.local.pos, sz = size(myDis, myQ, myS);
        var dir = client.lookDirection();
        var pivot = [pos[0], pos[1] + Math.min(4.5, sz.h * 0.6 + 1.2), pos[2]];
        var back = 6 + Math.max(sz.w, sz.h, sz.d) * 1.4;
        var d = back;
        var phys = client.physics;
        if (phys) {
          var bdir = [-dir[0], -dir[1], -dir[2]];
          d = Math.max(2.5, Math.min(back, phys.rayDistance(pivot, bdir, back + 2) - 1.2));
        }
        return { eye: [pivot[0] - dir[0] * d, pivot[1] - dir[1] * d, pivot[2] - dir[2] * d],
                 yaw: client.local.yaw, pitch: client.local.pitch };
      },
      useDown: function (repeat) {
        if (!repeat && arena.me.e && !arena.me.out && arena.phase === 'active') {
          var own = PLUGS[twistKind];
          arena.send('twist', (own && own.use && own.use.call(api)) || {});
          return true;
        }
        if (repeat || !amProp()) return false;
        if (helpless()) return true;
        var target = findPick();
        if (!target) {
          client.hud.toast('Look at something to become it');
          return true;
        }
        if (target.k === myDis && target.q === myQ) return true;
        var spotFree = roomFor(target.k, target.q);
        if (!spotFree) {
          client.hud.toast('No room to be ' + article(kindName(target.k)) + ' here', 'bad');
          return true;
        }
        client.local.pos[0] = spotFree[0]; client.local.pos[2] = spotFree[2];
        arena.send('disguise', { i: target.i });
        return true;
      },
      reloadDown: function () {
        if (!amProp()) return false;
        if (helpless()) return true;
        var q = (myQ + 1) % 4;
        if (!roomFor(myDis, q) || (client.physics && client.physics.blocked &&
            client.physics.blocked(client.local.pos[0], client.local.pos[1] + 0.05, client.local.pos[2], null, size(myDis, q, myS)))) {
          client.hud.toast('No room to turn here', 'bad');
          return true;
        }
        myQ = q;
        dis[client.myId] = myS !== 1 ? [myDis, q, myS] : [myDis, q];
        applySize();
        arena.send('spin');
        return true;
      },
      moveScale: function () {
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
      isCustom: function (stats) { return !!(stats && String(stats.kind || '').indexOf('pp_') === 0); },
      localFire: function (stats, origin, dir) {
        var kind = stats.kind;
        if (kind === 'pp_popper') {
          var phys = client.physics;
          var dist = phys ? phys.rayDistance(origin, dir, stats.range || 140) : (stats.range || 140);
          var hitProp = false;
          Object.keys(dis).forEach(function (id) {
            var p = client.players[id];
            if (!p || !p.alive) return;
            var h = hullOf(p.pos, dis[id][0], dis[id][1], dis[id][2]);
            var t = rayBox(origin, dir, h[0], h[1]);
            if (t !== null && t < dist + 0.3) { dist = Math.min(dist, t); hitProp = true; }
          });
          decoys.forEach(function (d) {
            var h = hullOf([d[2], d[3], d[4]], d[1], d[5], d[6]);
            var t = rayBox(origin, dir, h[0], h[1]);
            if (t !== null && t < dist) dist = t;
          });
          var own = PLUGS[twistKind];
          var near = own && own.ray ? own.ray.call(api, origin, dir, dist) : null;
          if (typeof near === 'number' && near >= 0 && near < dist) dist = near;
          var end = [origin[0] + dir[0] * dist, origin[1] + dir[1] * dist, origin[2] + dir[2] * dist];
          client.tracers.push({ a: client.muzzleFor ? client.muzzleFor(client.myId, origin) : origin.slice(), b: end, t: 0,
                                c: rgb(hitProp ? '#ff5a8a' : '#ffd23a') });
          if (client.particles) {
            client.particles.burst('muzzle', client.muzzleFor ? client.muzzleFor(client.myId, origin) : origin);
            client.particles.burst('impact', end);
          }
          client.audio.play('pp_pop', { volume: 0.7 });
          notifyRigs('pp_shot', { a: origin.slice(), b: end, h: hitProp ? 'prop' : '' });
          client.recoil = Math.min(1.4, (client.recoil || 0) + 0.12);
        } else if (kind === 'pp_sniff') {
          if ((arena.me.sniff || 0) > 0) client.hud.toast('The sniffer needs ' + Math.ceil(arena.me.sniff) + 's');
          else client.audio.play('pp_sniff', { volume: 0.6 });
        } else if (kind === 'pp_glitter') {
          if ((arena.me.glitter || 0) <= 0) client.hud.toast('No glitter bombs left', 'bad');
          else client.audio.play('swing', { volume: 0.6 });
        } else if (kind === 'pp_taunt') {
          if ((arena.me.taunt || 0) > 0) client.hud.toast('Taunt again in ' + Math.ceil(arena.me.taunt) + 's');
        } else if (kind === 'pp_decoy') {
          if ((arena.me.decoys || 0) <= 0) client.hud.toast('No decoys left', 'bad');
          else client.hud.toast('Decoy left behind -- now move!', 'good');
        } else if (kind === 'pp_scurry') {
          if ((arena.me.scurry || 0) > 0) client.hud.toast('Scurry again in ' + Math.ceil(arena.me.scurry) + 's');
        }
        return true;
      },
      draw: function (renderer, dt, time) {
        Object.keys(reveals).forEach(function (id) {
          reveals[id].left -= dt;
          if (reveals[id].left <= -0.5) delete reveals[id];
        });
        if (dark > 0) { dark = Math.max(0, dark - dt); if (!dark) setDark(false); }
        if (flicker > 0) flicker = Math.max(0, flicker - dt);
        if (sale.warn > 0) sale.warn = Math.max(0, sale.warn - dt);
        else if (sale.left > 0) sale.left = Math.max(0, sale.left - dt);
        updateVeil();
        // decoys: the real thing, standing where it was left
        decoys.forEach(function (d) { pushParts(renderer, partsOf(d[1], d[5], d[6]), [d[2], d[3], d[4]]); });
        drawLive(renderer, time);
        // the reveals over the hiders
        Object.keys(dis).forEach(function (id) {
          var pid = parseInt(id, 10);
          var p = pid === client.myId ? { pos: client.local.pos } : client.players[id];
          if (!p) return;
          drawReveal(renderer, id, p.pos, dis[id][0], dis[id][1], time, dis[id][2]);
        });
        if (cat && catShown) {
          var k = Math.min(1, dt * 8);
          catShown.p[0] += (cat.p[0] - catShown.p[0]) * k;
          catShown.p[1] += (cat.p[1] - catShown.p[1]) * k;
          catShown.p[2] += (cat.p[2] - catShown.p[2]) * k;
          var dy = ((cat.yaw - catShown.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
          catShown.yaw += dy * k;
          catShown.mode = cat.mode;
          drawCat(renderer, time);
        }
        drawSpot(renderer, time);
        drawTwist(renderer, dt, time);
        drawFx(renderer, dt);
        if (rigs.length && global.Rigs) {
          global.Rigs.draw(rigs, renderer, dt, rigEye(), rigCtx, (client.map && client.map.fog) || 900);
        }
        // the outline of what E would turn you into
        if (amProp() && pick && pick.k !== myDis) {
          var lo = pick.lo, hi = pick.hi;
          renderer.pushRaw('box', (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, 0, 0, 0,
                           hi[0] - lo[0] + 0.3, hi[1] - lo[1] + 0.3, hi[2] - lo[2] + 0.3,
                           rgb(accent), 0.18 + Math.sin(time * 6) * 0.06, 0, 3, 0, null);
        }
      },
      avatarParts: function (player, parts, self) {
        var id = self ? client.myId : player.id;
        var mine = dis[id];
        if (!mine || (self ? !amProp() : !isHider(player))) return asTwisted(id, parts, player.pos, false, player.yaw);
        var moving = self ? Math.hypot(client.local.vel[0], client.local.vel[2]) > 2
          : (player.anim === 'walk' || player.anim === 'run');
        var bob = moving ? Math.abs(Math.sin(performance.now() / 1000 * 11 + id)) * 0.35 : 0;
        var out = [];
        pushParts({ push: function (p) { out.push(p); } }, partsOf(mine[0], mine[1], mine[2]), player.pos,
                  frozen(id) ? 0 : bob);
        return asTwisted(id, out, player.pos, true, player.yaw);
      },
      disguised: function (player) { return isHider(player) && !!dis[player.id]; },
      noPet: function (id) {
        if (id === client.myId) return amHider();
        var p = client.players[id];
        return !!p && isHider(p);
      },
      nameTag: function (player) {
        var own = PLUGS[twistKind], tag = null;
        if (isHider(player) && dis[player.id]) {
          var as = kindName(dis[player.id][0]).toLowerCase();
          if (amHider()) tag = { sub: 'as ' + aOrAn(as) + ' ' + as };
          else if (reveals[player.id]) tag = { colour: '#ff7a9a', sub: '???' };
          else tag = { hide: true };
        }
        return own && own.tag ? own.tag.call(api, player, tag) || tag : tag;
      },
      scoreHead: function () {
        return '<th>Player</th><th>Team</th><th>Role</th><th>Found</th><th>Taunts</th><th>Score</th>';
      },
      scoreRow: function (row) {
        var role = row.hider ? (row.out ? 'Found' : 'Hiding') : 'Seeking';
        return '<td>' + esc(arena.teamName(row.team)) + '</td><td>' + role + '</td><td>' + (row.found || 0) +
          '</td><td>' + (row.taunts || 0) + '</td><td>' + row.score + '</td>';
      }
    };
  });

  // ============================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_pop', function (vol) {
      this.tone({ type: 'square', freq: 900, freqEnd: 300, dur: 0.08, gain: 0.12 * vol });
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 900, dur: 0.06, gain: 0.12 * vol });
    });
    GA.register('pp_wrong', function (vol) {
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 110, dur: 0.35, gain: 0.12 * vol });
      this.later(120, function () { this.tone({ type: 'sawtooth', freq: 180, freqEnd: 90, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('pp_found', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 600, dur: 0.25, gain: 0.25 * vol });
      [523, 659, 784, 1046].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.18, gain: 0.12 * vol }); });
      }, this);
    });
    GA.register('pp_poof', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 200, dur: 0.4, gain: 0.25 * vol });
      this.tone({ type: 'sine', freq: 300, freqEnd: 80, dur: 0.3, gain: 0.1 * vol });
    });
    GA.register('pp_change', function (vol) {
      this.noise({ filter: 'bandpass', freq: 800, freqEnd: 3000, dur: 0.22, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 400, freqEnd: 900, dur: 0.2, gain: 0.08 * vol });
    });
    GA.register('pp_sniff', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 130, function () {
          this.noise({ filter: 'bandpass', freq: 1600, freqEnd: 2600, dur: 0.1, gain: 0.18 * vol });
        });
      }
    });
    GA.register('pp_squeak', function (vol) {
      this.tone({ type: 'sine', freq: 1400, freqEnd: 2200, dur: 0.12, gain: 0.12 * vol });
      this.later(140, function () { this.tone({ type: 'sine', freq: 1600, freqEnd: 2600, dur: 0.1, gain: 0.1 * vol }); });
    });
    GA.register('pp_honk', function (vol) {
      this.tone({ type: 'square', freq: 330, freqEnd: 300, dur: 0.22, gain: 0.12 * vol });
      this.later(260, function () { this.tone({ type: 'square', freq: 330, freqEnd: 290, dur: 0.3, gain: 0.12 * vol }); });
    });
    GA.register('pp_kazoo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 392, freqEnd: 523, dur: 0.3, gain: 0.08 * vol });
      this.later(320, function () { this.tone({ type: 'sawtooth', freq: 523, freqEnd: 392, dur: 0.4, gain: 0.08 * vol }); });
    });
    GA.register('pp_quack', function (vol) {
      this.tone({ type: 'sawtooth', freq: 600, freqEnd: 300, dur: 0.14, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.12, gain: 0.08 * vol });
    });
    GA.register('pp_boing', function (vol) {
      this.tone({ type: 'sine', freq: 140, freqEnd: 600, dur: 0.45, gain: 0.16 * vol });
    });
    GA.register('pp_whistle', function (vol) {
      this.tone({ type: 'sine', freq: 1200, freqEnd: 2400, dur: 0.25, gain: 0.1 * vol });
      this.later(300, function () { this.tone({ type: 'sine', freq: 2400, freqEnd: 900, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('pp_toot', function (vol) {
      [392, 523, 659].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'square', freq: f, dur: 0.1, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('pp_cuckoo', function (vol) {
      this.tone({ type: 'sine', freq: 784, dur: 0.18, gain: 0.14 * vol });
      this.later(240, function () { this.tone({ type: 'sine', freq: 622, dur: 0.3, gain: 0.14 * vol }); });
    });
    GA.register('pp_raspberry', function (vol) {
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 70, dur: 0.6, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 600, dur: 0.6, gain: 0.12 * vol });
    });
    GA.register('pp_release', function (vol) {
      this.tone({ type: 'square', freq: 440, dur: 0.12, gain: 0.1 * vol });
      this.later(150, function () { this.tone({ type: 'square', freq: 660, dur: 0.12, gain: 0.1 * vol }); });
      this.later(300, function () { this.tone({ type: 'square', freq: 880, dur: 0.3, gain: 0.1 * vol }); });
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 0.9, gain: 0.12 * vol });
    });
    GA.register('pp_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 110, dur: 0.9, gain: 0.08 * vol });
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 300, dur: 0.9, gain: 0.08 * vol });
    });
    GA.register('pp_meow', function (vol) {
      this.tone({ type: 'triangle', freq: 600, freqEnd: 900, dur: 0.18, gain: 0.12 * vol });
      this.later(180, function () { this.tone({ type: 'triangle', freq: 900, freqEnd: 500, dur: 0.35, gain: 0.12 * vol }); });
    });
    GA.register('pp_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, freqEnd: 5000, dur: 0.7, gain: 0.18 * vol });
    });
    GA.register('pp_buzz', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 140 + (i % 2) * 40, function () {
          this.tone({ type: 'sawtooth', freq: 120, dur: 0.08, gain: 0.1 * vol });
        });
      }
    });
    GA.register('pp_dark', function (vol) {
      this.tone({ type: 'sine', freq: 220, freqEnd: 40, dur: 0.8, gain: 0.16 * vol });
      this.noise({ filter: 'lowpass', freq: 800, freqEnd: 100, dur: 0.6, gain: 0.12 * vol });
    });
    GA.register('pp_chime', function (vol) {
      [659, 523, 784].forEach(function (f, i) {
        this.later(i * 240, function () { this.tone({ type: 'triangle', freq: f, dur: 0.4, gain: 0.12 * vol }); });
      }, this);
    });
    GA.register('pp_alarm', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 220, function () {
          this.tone({ type: 'square', freq: 960, freqEnd: 760, dur: 0.2, gain: 0.08 * vol });
        });
      }
    });
    GA.register('pp_glitter', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 50, function () {
          this.tone({ type: 'sine', freq: 1800 + Math.random() * 1600, dur: 0.12, gain: 0.05 * vol });
        });
      }
      this.noise({ filter: 'highpass', freq: 4000, dur: 0.4, gain: 0.1 * vol });
    });
    GA.register('pp_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 2400, dur: 0.35, gain: 0.18 * vol });
    });
    // the transfiguration: the tower bell tolls three times, the spell lands
    GA.register('pp_toll', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 700, function () {
          this.tone({ type: 'sine', freq: 196, dur: 1.4, gain: 0.16 * vol });
          this.tone({ type: 'triangle', freq: 392, freqEnd: 388, dur: 1.0, gain: 0.07 * vol });
          this.tone({ type: 'sine', freq: 523, dur: 0.6, gain: 0.04 * vol });
        });
      }
    });
    GA.register('pp_zap', function (vol) {
      this.noise({ filter: 'bandpass', freq: 600, freqEnd: 4200, dur: 0.5, gain: 0.16 * vol });
      [880, 1175, 1568, 2093].forEach(function (f, i) {
        this.later(i * 60, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.07 * vol }); });
      }, this);
    });
    // the health inspector: the shop bell, his "hmm", the rubber stamp
    GA.register('pp_klaxon', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 520, function () { this.tone({ type: 'square', freq: 330, freqEnd: 440, dur: 0.4, gain: 0.05 * vol }); });
      }
    });
    GA.register('pp_powerdown', function (vol) {
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 60, dur: 1.4, gain: 0.06 * vol });
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 100, dur: 1.2, gain: 0.06 * vol });
    });
    GA.register('pp_cosmic_warn', function (vol) {
      var notes = [262, 330, 392, 523];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 140, function () { this.tone({ type: 'triangle', freq: f, dur: 0.16, gain: 0.06 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_cosmic_on', function (vol) {
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 55, dur: 0.9, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 600, dur: 0.8, gain: 0.05 * vol });
      this.later(300, function () { this.tone({ type: 'square', freq: 880, freqEnd: 1760, dur: 0.3, gain: 0.03 * vol }); });
    });
    GA.register('pp_ticktock', function (vol) {
      for (var i = 0; i < 8; i++) {
        (function (k) { this.later(k * 300, function () { this.noise({ filter: 'bandpass', freq: k % 2 ? 1800 : 1300, dur: 0.04, gain: 0.12 * vol }); }); }).call(this, i);
      }
    });
    GA.register('pp_cuckoo', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 500, function () {
          this.tone({ type: 'sine', freq: 784, dur: 0.16, gain: 0.08 * vol });
          this.later(180, function () { this.tone({ type: 'sine', freq: 622, dur: 0.24, gain: 0.08 * vol }); });
        });
      }
    });
    GA.register('pp_tornado_siren', function (vol) {
      this.tone({ type: 'sawtooth', freq: 300, freqEnd: 900, dur: 1.4, gain: 0.05 * vol });
      this.later(1400, function () { this.tone({ type: 'sawtooth', freq: 900, freqEnd: 300, dur: 1.4, gain: 0.05 * vol }); });
    });
    GA.register('pp_tornado', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 180, dur: 2.4, gain: 0.18 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 2.0, gain: 0.06 * vol });
    });
    GA.register('pp_scene_call', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 220, function () { this.tone({ type: 'triangle', freq: 1046, dur: 0.15, gain: 0.07 * vol }); });
      }
    });
    GA.register('pp_curtain', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 200, dur: 1.2, gain: 0.12 * vol });
      this.later(200, function () { this.tone({ type: 'sine', freq: 262, dur: 0.6, gain: 0.05 * vol }); });
    });
    GA.register('pp_powerup', function (vol) {
      this.tone({ type: 'sawtooth', freq: 80, freqEnd: 440, dur: 0.9, gain: 0.05 * vol });
    });
    GA.register('pp_firebell', function (vol) {
      for (var i = 0; i < 10; i++) {
        this.later(i * 110, function () {
          this.tone({ type: 'square', freq: 1760, dur: 0.08, gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: 2640, dur: 0.1, gain: 0.04 * vol });
        });
      }
    });
    GA.register('pp_siren', function (vol) {
      this.tone({ type: 'sawtooth', freq: 620, freqEnd: 940, dur: 0.8, gain: 0.04 * vol });
      this.later(800, function () { this.tone({ type: 'sawtooth', freq: 940, freqEnd: 620, dur: 0.8, gain: 0.04 * vol }); });
    });
    // somebody turned to stone; somebody frozen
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
    GA.register('pp_thud', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 0.3, gain: 0.3 * vol });
      this.tone({ type: 'sine', freq: 110, freqEnd: 50, dur: 0.3, gain: 0.12 * vol });
      this.later(160, function () { this.tone({ type: 'triangle', freq: 1320, freqEnd: 1760, dur: 0.25, gain: 0.04 * vol }); });
    });
    GA.register('pp_doorbell', function (vol) {
      [1568, 1319].forEach(function (f, i) {
        this.later(i * 180, function () { this.tone({ type: 'triangle', freq: f, dur: 0.6, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('pp_hmm', function (vol) {
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 110, dur: 0.5, gain: 0.05 * vol });
      this.later(500, function () { this.tone({ type: 'sawtooth', freq: 115, freqEnd: 150, dur: 0.4, gain: 0.05 * vol }); });
    });
    GA.register('pp_stamp', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 120, dur: 0.18, gain: 0.3 * vol });
      this.tone({ type: 'square', freq: 220, freqEnd: 110, dur: 0.12, gain: 0.08 * vol });
    });
    GA.register('pp_unzap', function (vol) {
      [1568, 1175, 880].forEach(function (f, i) {
        this.later(i * 80, function () { this.tone({ type: 'triangle', freq: f, dur: 0.22, gain: 0.06 * vol }); });
      }, this);
    });
  }

  // =================================================== arrival scenes
  var Intro = global.AreaIntro;
  if (!Intro) return;
  var K = Intro.kit;
  var VW = K.VW, VH = K.VH, TAU = K.TAU, HEAVY = K.HEAVY, FONT = K.FONT;
  var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, inOut = K.inOut;
  var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
  var between = K.between, rgba = K.rgba, wobble = K.wobble;

  function nameText(ctx, name, x, y, max, colour, shade, font) {
    var size = fitSize(ctx, name, 'bold #px ' + (font || HEAVY), 110, max, 0.04);
    ctx.font = 'bold ' + size + 'px ' + (font || HEAVY);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = shade;
    ctx.fillText(name, x + 4, y + 5);
    ctx.fillStyle = colour;
    ctx.fillText(name, x, y);
    ctx.textAlign = 'left';
    return size;
  }

  /* A teapot in silhouette that blinks: the hider giving itself away. */
  function teapot(ctx, x, y, s, colour, t, blinkAt) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(s, s);
    ctx.fillStyle = colour;
    ctx.beginPath(); ctx.ellipse(0, 0, 60, 46, 0, 0, TAU); ctx.fill();
    ctx.fillRect(-26, -58, 52, 14);
    ctx.beginPath(); ctx.arc(0, -64, 9, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(52, -6); ctx.quadraticCurveTo(96, -16, 100, -44); ctx.lineTo(90, -46);
    ctx.quadraticCurveTo(84, -24, 50, 10); ctx.fill();
    ctx.lineWidth = 12; ctx.strokeStyle = colour;
    ctx.beginPath(); ctx.arc(-62, -4, 24, Math.PI * 0.5, Math.PI * 1.5); ctx.stroke();
    var open = t < blinkAt || t > blinkAt + 0.18;
    ctx.fillStyle = '#ffffff';
    if (open) {
      ctx.beginPath(); ctx.ellipse(-16, -6, 9, 12, 0, 0, TAU); ctx.ellipse(16, -6, 9, 12, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#1a1a1a';
      var look = Math.sin(t * 2) * 3;
      ctx.beginPath(); ctx.arc(-16 + look, -4, 4.5, 0, TAU); ctx.arc(16 + look, -4, 4.5, 0, TAU); ctx.fill();
    } else {
      ctx.fillRect(-25, -6, 18, 3); ctx.fillRect(7, -6, 18, 3);
    }
    ctx.restore();
  }

  function catSil(ctx, x, y, s, colour, t, walk) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(s, s);
    ctx.fillStyle = colour;
    ctx.beginPath(); ctx.ellipse(0, -30, 46, 22, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(44, -50, 18, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(32, -64); ctx.lineTo(36, -84); ctx.lineTo(44, -66); ctx.fill();
    ctx.beginPath(); ctx.moveTo(48, -66); ctx.lineTo(56, -84); ctx.lineTo(58, -62); ctx.fill();
    for (var i = 0; i < 4; i++) {
      var lx = -30 + i * 20, sw = walk ? Math.sin(t * 9 + i * 1.6) * 8 : 0;
      ctx.fillRect(lx + sw * 0.4, -14, 8, 14);
    }
    ctx.lineWidth = 8; ctx.strokeStyle = colour; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-44, -36);
    ctx.quadraticCurveTo(-80, -40 + Math.sin(t * 3) * 10, -74, -86); ctx.stroke();
    ctx.fillStyle = '#c8ff6a';
    ctx.beginPath(); ctx.arc(50, -52, 3.5, 0, TAU); ctx.fill();
    ctx.restore();
  }

  // ------------------------------------------------ Grandma's Cottage
  Intro.register('pp_grandma', {
    name: "Grandma's Cottage",
    tagline: 'Tea is at four. Something on the sideboard just blinked.',
    accent: '#e85a7a',
    cues: [[0.3, 'pp_cuckoo', 0.6], [1.1, 'pp_cuckoo', 0.6], [2.2, 'pp_meow', 0.7], [2.9, 'pp_change', 0.7],
           [3.0, 'slam', 0.25]],
    shakes: [[3.0, 4, 0.3]],
    tagY: 640, tagAt: 3.3,
    setup: function (r) {
      var d = { flowers: [], stars: [] };
      for (var i = 0; i < 40; i++) d.flowers.push({ x: between(r, 0, VW), y: between(r, 760, 890), c: ['#e85a8a', '#f2c230', '#c86ad8', '#ffffff'][i % 4], s: between(r, 5, 11) });
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#f6b8a0'); sky.addColorStop(0.5, '#f8d8b0'); sky.addColorStop(1, '#a8d088');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      additive(ctx, function () { dot(ctx, '#fff0c8', 300, 220, 300, 0.5, 200); });
      // the cottage, its windows warm
      ctx.fillStyle = '#efe6d2'; ctx.fillRect(420, 300, 760, 420);
      ctx.fillStyle = '#9a4a3a';
      for (var i = 0; i < 5; i++) ctx.fillRect(400 + i * 40, 300 - (i + 1) * 34, 800 - i * 80, 36);
      ctx.fillStyle = '#5a3a24'; ctx.fillRect(420, 500, 760, 16);
      [[480, 360], [640, 360], [880, 360], [1040, 360], [480, 560], [1040, 560]].forEach(function (w, i) {
        ctx.fillStyle = '#4a7a5a'; ctx.fillRect(w[0] - 18, w[1], 14, 90); ctx.fillRect(w[0] + 84, w[1], 14, 90);
        ctx.fillStyle = 'rgba(255,214,140,' + (0.75 + 0.2 * Math.sin(t * 2 + i)) + ')'; ctx.fillRect(w[0], w[1], 80, 90);
        ctx.fillStyle = '#f4f0e8'; ctx.fillRect(w[0] + 38, w[1], 4, 90); ctx.fillRect(w[0], w[1] + 42, 80, 4);
      });
      ctx.fillStyle = '#7a3a2a'; ctx.fillRect(760, 560, 80, 160);
      ctx.fillStyle = '#9a4f3a'; ctx.fillRect(1120, 120, 50, 200);
      // the picket fence
      ctx.fillStyle = '#5c9c48'; ctx.fillRect(0, 720, VW, VH - 720);
      for (var p = 0; p < 60; p++) {
        ctx.fillStyle = '#f4f0e8';
        ctx.fillRect(p * 28, 690, 16, 70);
        ctx.beginPath(); ctx.moveTo(p * 28, 690); ctx.lineTo(p * 28 + 8, 680); ctx.lineTo(p * 28 + 16, 690); ctx.fill();
      }
      ctx.fillRect(0, 708, VW, 8); ctx.fillRect(0, 740, VW, 8);
      // Mittens walks the fence top
      var cx = lerp(-120, VW + 120, seg(t, 0.3, 4.6));
      catSil(ctx, cx, 680, 0.9, '#2a1a12', t, true);
      d.flowers.forEach(function (f) {
        ctx.fillStyle = f.c; ctx.beginPath(); ctx.arc(f.x, f.y, f.s, 0, TAU); ctx.fill();
      });
      // a teapot on the window sill blinks
      teapot(ctx, 1080, 438, 0.42, '#f4f4f4', t, 2.85);
    },
    title: function (ctx, t, d, run) {
      var name = (run.info.name || "Grandma's Cottage").toUpperCase();
      // an embroidered sampler unrolls, stitched in rose thread
      var k = outCubic(seg(t, 1.4, 2.2));
      var w = 1040 * k, h = 190;
      ctx.save();
      ctx.translate(800, 250);
      ctx.rotate(wobble(t, 2.2, 0.02, 7, 2.5));
      ctx.fillStyle = '#f4ecd8';
      ctx.fillRect(-w / 2, -h / 2, w, h);
      ctx.strokeStyle = '#e85a7a'; ctx.lineWidth = 4; ctx.setLineDash([10, 8]);
      ctx.strokeRect(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28);
      ctx.setLineDash([]);
      ctx.fillStyle = '#8a5a34'; ctx.fillRect(-w / 2 - 14, -h / 2 - 10, 14, h + 20); ctx.fillRect(w / 2, -h / 2 - 10, 14, h + 20);
      ctx.globalAlpha = run.alpha * seg(t, 2.0, 2.5);
      nameText(ctx, name, 0, 4, Math.max(10, w - 120), '#c83a5a', 'rgba(90,40,40,0.25)', 'Georgia, serif');
      ctx.globalAlpha = run.alpha;
      ctx.restore();
    }
  });

  // ------------------------------------------------ Tinker's Toy Emporium
  Intro.register('pp_toyshop', {
    name: "Tinker's Toy Emporium",
    tagline: 'Everything here is a toy. Nearly.',
    accent: '#f2c230',
    cues: [[0.4, 'pp_toot', 0.6], [1.2, 'pp_boing', 0.6], [2.4, 'pp_boing', 0.8], [2.5, 'slam', 0.3],
           [3.4, 'pp_buzz', 0.5]],
    shakes: [[2.5, 5, 0.35]],
    tagY: 640, tagAt: 3.0,
    setup: function (r) {
      var d = { blocks: [] };
      for (var i = 0; i < 12; i++) d.blocks.push({ x: 120 + i * 120 + between(r, -20, 20), h: Math.floor(between(r, 1, 4)), c: i % 4 });
      return d;
    },
    draw: function (ctx, t, d) {
      var lights = t > 3.4 && t < 3.9 ? 0.25 : 1;
      ctx.fillStyle = '#3a2a5a'; ctx.fillRect(0, 0, VW, VH);
      // the shop window, striped awning
      ctx.fillStyle = '#e8c8a0'; ctx.fillRect(160, 160, 1280, 560);
      for (var s = 0; s < 16; s++) {
        ctx.fillStyle = s % 2 ? '#d8402a' : '#f4f0e8';
        ctx.beginPath(); ctx.moveTo(140 + s * 82, 120); ctx.lineTo(222 + s * 82, 120); ctx.lineTo(222 + s * 82, 190);
        ctx.quadraticCurveTo(181 + s * 82, 220, 140 + s * 82, 190); ctx.fill();
      }
      ctx.fillStyle = 'rgba(255,240,200,' + (0.85 * lights) + ')'; ctx.fillRect(200, 230, 1200, 460);
      // shelves of toys
      var cols = ['#d8402a', '#2f6ad0', '#f2c230', '#3aa04a'];
      d.blocks.forEach(function (b, i) {
        for (var j = 0; j < b.h; j++) {
          ctx.fillStyle = cols[(b.c + j) % 4];
          ctx.fillRect(b.x, 620 - j * 62, 56, 56);
          ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.font = 'bold 34px ' + HEAVY; ctx.textAlign = 'center';
          ctx.fillText('ABCD'.charAt((i + j) % 4), b.x + 28, 660 - j * 62);
        }
      });
      ctx.textAlign = 'left';
      // a teddy that turns its head
      ctx.fillStyle = '#a87a4a';
      ctx.beginPath(); ctx.arc(1240, 560, 70, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.arc(1240 + (t > 1.8 ? 14 : 0), 460, 50, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.arc(1200, 420, 18, 0, TAU); ctx.arc(1280, 420, 18, 0, TAU); ctx.fill();
      ctx.fillStyle = '#1a1a1a';
      ctx.beginPath(); ctx.arc(1226 + (t > 1.8 ? 18 : 0), 456, 6, 0, TAU); ctx.arc(1254 + (t > 1.8 ? 18 : 0), 456, 6, 0, TAU); ctx.fill();
      // the jack-in-the-box springs
      var pop = outBack(seg(t, 2.4, 2.8), 2.2);
      ctx.fillStyle = '#8a4ad0'; ctx.fillRect(330, 560, 120, 120);
      ctx.strokeStyle = '#c8c8c8'; ctx.lineWidth = 6;
      ctx.beginPath();
      for (var z = 0; z < 8; z++) ctx.lineTo(390 + (z % 2 ? 18 : -18), 560 - z * 14 * pop);
      ctx.stroke();
      if (pop > 0.05) {
        ctx.fillStyle = '#f2c8a0'; ctx.beginPath(); ctx.arc(390, 560 - 120 * pop, 34 * Math.min(1, pop), 0, TAU); ctx.fill();
        ctx.fillStyle = '#d8402a'; ctx.beginPath(); ctx.arc(390, 556 - 110 * pop, 8, 0, TAU); ctx.fill();
      }
      if (lights < 1) { ctx.fillStyle = 'rgba(0,0,10,0.75)'; ctx.fillRect(0, 0, VW, VH); }
    },
    title: function (ctx, t, d, run) {
      var name = (run.info.name || "Tinker's Toy Emporium").toUpperCase();
      // letters drop in one at a time like building blocks
      ctx.save();
      var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 96, 1300, 0.04);
      ctx.font = 'bold ' + size + 'px ' + HEAVY;
      var total = ctx.measureText(name).width;
      var x = 800 - total / 2;
      var cols = ['#d8402a', '#2f6ad0', '#f2c230', '#3aa04a', '#8a4ad0'];
      for (var i = 0; i < name.length; i++) {
        var ch = name.charAt(i), w = ctx.measureText(ch).width;
        var at = 1.3 + i * 0.05;
        var k = outBack(seg(t, at, at + 0.35), 1.8);
        var y = lerp(-120, 245, k);
        if (ch !== ' ') {
          ctx.fillStyle = cols[i % cols.length];
          roundRect(ctx, x - 4, y - size * 0.62, w + 8, size * 1.1, 10); ctx.fill();
          ctx.fillStyle = '#ffffff'; ctx.textBaseline = 'middle';
          ctx.fillText(ch, x, y - size * 0.05);
        }
        x += w;
      }
      ctx.restore();
    }
  });

  // ------------------------------------------------ MegaMart
  Intro.register('pp_megamart', {
    name: 'MegaMart',
    tagline: 'Attention shoppers: one of these cereal boxes is a person.',
    accent: '#2ab0a0',
    cues: [[0.3, 'pp_chime', 0.7], [1.6, 'thunk', 0.6], [1.9, 'thunk', 0.6], [2.2, 'thunk', 0.6], [2.25, 'slam', 0.25]],
    shakes: [[2.25, 4, 0.25]],
    tagY: 640, tagAt: 2.7,
    setup: function (r) {
      var d = { items: [] };
      for (var row = 0; row < 3; row++) {
        for (var i = 0; i < 22; i++) {
          d.items.push({ row: row, x: i * 72 + between(r, -4, 4), h: between(r, 40, 70), c: ['#f08a2a', '#d8402a', '#f2c230', '#3a8ad8', '#3aa04a'][(i + row) % 5] });
        }
      }
      return d;
    },
    draw: function (ctx, t, d) {
      ctx.fillStyle = '#e8eef0'; ctx.fillRect(0, 0, VW, VH);
      ctx.fillStyle = '#f4f8f8';
      for (var l = 0; l < 6; l++) ctx.fillRect(l * 300 + 40, 40, 200, 20);
      // the aisle, looking down it
      var pan = -lerp(0, 300, inOut(seg(t, 0, 4.5)));
      for (var row = 0; row < 3; row++) {
        var y = 300 + row * 150;
        ctx.fillStyle = '#c8d0d8'; ctx.fillRect(0, y, VW, 12);
        d.items.forEach(function (it) {
          if (it.row !== row) return;
          var x = it.x + pan;
          ctx.fillStyle = it.c; ctx.fillRect(x, y - it.h, 50, it.h);
          ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillRect(x + 8, y - it.h + 10, 34, 12);
        });
      }
      ctx.fillStyle = '#b8c0c8'; ctx.fillRect(0, 760, VW, 140);
      // a trolley rolls past
      var tx = lerp(VW + 200, -300, seg(t, 0.6, 3.6));
      ctx.strokeStyle = '#8a9098'; ctx.lineWidth = 6;
      ctx.strokeRect(tx, 640, 180, 110);
      for (var g = 1; g < 6; g++) { ctx.beginPath(); ctx.moveTo(tx + g * 30, 640); ctx.lineTo(tx + g * 30, 750); ctx.stroke(); }
      ctx.fillStyle = '#2a2a2a';
      ctx.beginPath(); ctx.arc(tx + 20, 790, 14, 0, TAU); ctx.arc(tx + 160, 790, 14, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(tx + 180, 640); ctx.lineTo(tx + 230, 600); ctx.stroke();
    },
    title: function (ctx, t, d, run) {
      var name = (run.info.name || 'MegaMart').toUpperCase();
      // three price-gun stamps: a yellow price label slaps on
      ctx.save();
      ctx.translate(800, 250);
      var hits = [1.6, 1.9, 2.2];
      var k = outBack(seg(t, 2.2, 2.45), 2.0);
      ctx.rotate(-0.04);
      var w = 980, h = 180;
      if (t > hits[0]) {
        ctx.fillStyle = '#f2c230';
        ctx.scale(lerp(1.3, 1, k), lerp(1.3, 1, k));
        roundRect(ctx, -w / 2, -h / 2, w, h, 22); ctx.fill();
        ctx.strokeStyle = '#c82a2a'; ctx.lineWidth = 8; ctx.stroke();
        ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(-w / 2 + 50, 0, 18, 0, TAU); ctx.fill();
        ctx.globalAlpha = run.alpha * seg(t, 1.9, 2.1);
        nameText(ctx, name, 30, 0, w - 180, '#c82a2a', 'rgba(0,0,0,0.2)');
        ctx.globalAlpha = run.alpha * seg(t, 2.2, 2.4);
        ctx.font = 'bold 30px ' + FONT; ctx.fillStyle = '#1b2a35'; ctx.textAlign = 'right';
        ctx.fillText('NOW 99p', w / 2 - 30, h / 2 - 22);
        ctx.textAlign = 'left';
      }
      ctx.restore();
    }
  });

  // ------------------------------------------------ The Museum After Dark
  Intro.register('pp_museum', {
    name: 'The Museum After Dark',
    tagline: 'Closing time. The exhibits are not all where they were.',
    accent: '#8ab0ff',
    cues: [[0.4, 'pp_creak', 0.6], [1.6, 'clang', 0.5], [2.6, 'pp_alarm', 0.5], [2.6, 'slam', 0.2]],
    shakes: [[2.6, 3, 0.3]],
    tagY: 640, tagAt: 3.0,
    setup: function () { return {}; },
    draw: function (ctx, t) {
      ctx.fillStyle = '#0c1020'; ctx.fillRect(0, 0, VW, VH);
      // columns down the hall
      for (var c = 0; c < 6; c++) {
        var x = 100 + c * 280;
        ctx.fillStyle = '#2a3048'; ctx.fillRect(x, 120, 80, 640);
        ctx.fillStyle = '#343c5a'; ctx.fillRect(x - 14, 110, 108, 24); ctx.fillRect(x - 14, 740, 108, 24);
      }
      ctx.fillStyle = '#1a1e30'; ctx.fillRect(0, 760, VW, 140);
      // the dinosaur skeleton
      ctx.strokeStyle = '#8a8070'; ctx.lineWidth = 10; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(500, 520); ctx.quadraticCurveTo(760, 380, 1000, 470); ctx.quadraticCurveTo(1150, 520, 1260, 470); ctx.stroke();
      for (var r = 0; r < 9; r++) {
        ctx.beginPath(); ctx.moveTo(700 + r * 34, 440 + Math.abs(r - 4) * 6); ctx.lineTo(700 + r * 34, 540 - Math.abs(r - 4) * 8); ctx.stroke();
      }
      ctx.beginPath(); ctx.moveTo(760, 540); ctx.lineTo(740, 760); ctx.moveTo(940, 520); ctx.lineTo(960, 760); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(470, 520, 60, 34, -0.3, 0, TAU); ctx.stroke();
      // the suit of armour turns its head
      ctx.fillStyle = '#9aa0aa';
      ctx.fillRect(1350, 520, 70, 120); ctx.fillRect(1340, 640, 34, 120); ctx.fillRect(1396, 640, 34, 120);
      var turn = t > 1.6 ? 12 : 0;
      ctx.fillRect(1362 + turn * 0.4, 460, 46, 56);
      ctx.fillStyle = '#ff3a3a';
      if (t > 1.6) { ctx.fillRect(1372 + turn, 480, 10, 5); ctx.fillRect(1390 + turn, 480, 10, 5); }
      // the searchlight sweeps
      var a = lerp(-0.6, 0.7, (Math.sin(t * 1.1) + 1) / 2);
      additive(ctx, function () {
        ctx.save();
        ctx.translate(800, 40);
        ctx.rotate(a);
        var g = ctx.createLinearGradient(0, 0, 0, 900);
        g.addColorStop(0, 'rgba(255,246,200,0.55)'); g.addColorStop(1, 'rgba(255,246,200,0.05)');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.moveTo(-20, 0); ctx.lineTo(20, 0); ctx.lineTo(240, 900); ctx.lineTo(-240, 900); ctx.fill();
        ctx.restore();
      });
      if (t > 2.6 && t < 3.8 && Math.floor(t * 6) % 2) { ctx.fillStyle = 'rgba(255,0,0,0.15)'; ctx.fillRect(0, 0, VW, VH); }
    },
    title: function (ctx, t, d, run) {
      var name = (run.info.name || 'The Museum After Dark').toUpperCase();
      // a brass exhibit plaque, lit by the sweep
      var k = outCubic(seg(t, 1.2, 1.9));
      ctx.save();
      ctx.translate(800, 245);
      ctx.globalAlpha = run.alpha * k;
      var w = 1100, h = 170;
      var g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0);
      g.addColorStop(0, '#6a4a1a'); g.addColorStop(0.5, '#d8b050'); g.addColorStop(1, '#6a4a1a');
      ctx.fillStyle = g; roundRect(ctx, -w / 2, -h / 2, w, h, 8); ctx.fill();
      ctx.strokeStyle = '#3a2a0a'; ctx.lineWidth = 5; roundRect(ctx, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 4); ctx.stroke();
      [[-w / 2 + 26, -h / 2 + 26], [w / 2 - 26, -h / 2 + 26], [-w / 2 + 26, h / 2 - 26], [w / 2 - 26, h / 2 - 26]].forEach(function (p) {
        ctx.fillStyle = '#3a2a0a'; ctx.beginPath(); ctx.arc(p[0], p[1], 7, 0, TAU); ctx.fill();
      });
      nameText(ctx, name, 0, 2, w - 140, '#2a1a06', 'rgba(255,240,180,0.35)', 'Georgia, serif');
      var sweep = ((t * 0.9) % 2) - 0.5;
      additive(ctx, function () { dot(ctx, '#fff6c8', sweep * w, 0, 200, 0.35, 120); });
      ctx.restore();
    }
  });
})(window);
