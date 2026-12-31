#!/usr/bin/env node
/* The browser half of tools/wdstage.py: what the server said to one guest,
   played back into Whodunit's real plugin with the clock wound by hand.

     node tools/wdstage.js --job job.json --out dir

   Everything round the plugin that is not the plugin is a stand-in here (the
   client, its sockets, its HUD); the engine, the shared arena code, the
   world's scripts and the place's own are the real ones.  The report is one
   line of JSON, the last thing printed. */
'use strict';

var fs = require('fs');
var path = require('path');

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}
function loadPlaywright() {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

var ROOT = path.resolve(__dirname, '..');
var BEFORE = ['engine/gl.js', 'engine/geometry.js', 'engine/shapes.js', 'engine/textures.js',
              'engine/world_emblems.js', 'engine/renderer.js', 'engine/avatar.js', 'engine/audio.js',
              'game/physics.js', 'game/rigs.js', 'game/fauna.js', 'game/mannequin.js',
              'game/area_intro.js', 'game/arena.js'].map(function (f) { return 'static/js/' + f; });
var PAGE = '<html><body style="margin:0;background:#000"><style>*{transition:none!important;animation:none!important}' +
  '#stage-view{position:fixed;left:0;top:0;width:1280px;height:720px;display:block}' +
  '#toast-wrap,#objective,#prompt{z-index:20}</style>' +
  '<div id="game-root"><canvas id="stage-view" width="1280" height="720"></canvas><div class="hud"></div></div></body></html>';

/* Everything below runs in the page. */
function stage(job) {
  var S = window.STAGE = {};
  var realNow = performance.now.bind(performance);
  var T = 0, timers = [], timerId = 1;
  performance.now = function () { return T * 1000; };
  Date.now = function () { return Math.round((1.8e9 + T) * 1000); };
  window.setTimeout = function (fn, ms) { timers.push({ id: timerId, at: T + (ms || 0) / 1000, fn: fn }); return timerId++; };
  window.setInterval = function (fn, ms) {
    var every = Math.max(0.02, (ms || 0) / 1000);
    timers.push({ id: timerId, at: T + every, fn: fn, every: every });
    return timerId++;
  };
  window.clearTimeout = window.clearInterval = function (id) { timers = timers.filter(function (t) { return t.id !== id; }); };
  Rigs.clock = function () { return 1.8e9 + T; };
  window.BH = { user: { name: 'You' }, world: job.world };
  // (the arrival keeps the browser's own time, and has its checks elsewhere)
  AreaIntro.play = function () { return true; };

  var canvas = document.getElementById('stage-view');
  var r = new Renderer(canvas, { antialias: true });
  r.pixelRatio = 1;
  r.resize();
  var FAR = r.far;
  var pushed = 0, push = r.push.bind(r), pushRaw = r.pushRaw.bind(r);
  r.push = function (part, offset) { pushed++; return push(part, offset); };
  r.pushRaw = function () { pushed++; return pushRaw.apply(null, arguments); };
  var asked = {}, banners = [];

  // -------------------------------------------------- a run of the plugin
  function Run() {
    timers = [];
    document.querySelector('#game-root .hud').innerHTML =
      '<div id="objective"></div><div id="toast-wrap"></div><div id="prompt"></div>';
    r.far = FAR;
    var self = this;
    var handlers = {};
    var hud = {
      toast: function (html) {
        var node = document.createElement('div');
        node.className = 'toast';
        node.innerHTML = html;
        document.getElementById('toast-wrap').appendChild(node);
        window.setTimeout(function () { if (node.parentNode) node.parentNode.removeChild(node); }, 2600);
      },
      setPrompt: function (text) {
        var node = document.getElementById('prompt');
        node.innerHTML = text || '';
        node.classList.toggle('on', !!text);
      }
    };
    ['setRespawn', 'buildHotbar', 'setSlot', 'setScope', 'setTeam', 'setHealth'].forEach(function (k) { hud[k] = function () {}; });
    this.client = {
      world: job.world, avatar: { hotbar: [], colors: {}, items: {} }, myId: 0, myTeam: 'ffa', players: {},
      local: { pos: [0, 0, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, alive: true, health: 100, grounded: true, anim: 'idle' },
      renderer: r, hud: hud, tracers: [], recoil: 0, ammo: [], reserve: [], map: null, physics: null, constants: {},
      audio: { play: function (name) { asked[name] = (asked[name] || 0) + 1; } },
      particles: { burst: function () {} },
      net: { on: function (type, fn) { (handlers[type] = handlers[type] || []).push(fn); },
             send: function () {} },
      updateAmmoHud: function () {}, muzzleFor: function (id, at) { return at.slice(); },
      cameraPosition: function () { return self.view; },
      rebuildStatic: function () { r.buildStatic(this.staticParts); }
    };
    this.view = { eye: [0, 10, 0], yaw: 0, pitch: 0 };
    this.time = 0;
    this.handlers = handlers;
    this.arena = new Arena(this.client);
    var banner = this.arena.banner;
    this.arena.banner = function (title, sub, kind, ms) {
      if (title && banners.indexOf(String(title)) < 0) banners.push(String(title));
      return banner.call(this, title, sub, kind, ms);
    };
    this.arena.bind(this.client.net);
  }
  Run.prototype.map = function (map) {
    var c = this.client;
    c.map = map;
    c.physics = new Physics(map, c.constants);
    r.setSky(map.sky);
    r.setAmbient(map.ambient);
    c.staticParts = map.parts;
    c.rebuildStatic();
    this.arena.onMap(map);
  };
  Run.prototype.person = function (data) {
    if (data.id === this.client.myId) return;
    var p = this.client.players[data.id] = JSON.parse(JSON.stringify(data));
    p.pos = (data.p || data.pos || [0, 0, 0]).slice();
    p.target = p.pos.slice();
    p.alive = data.alive !== false;
  };
  Run.prototype.hear = function (msg) {
    var c = this.client, self = this;
    if (msg.t === 'welcome') {
      c.myId = msg.you.id;
      c.constants = msg.constants || {};
      this.map(msg.map);
      (msg.players || []).forEach(function (p) { self.person(p); });
      c.local.pos = (msg.you.p || msg.you.pos).slice();
      this.arena.onState(msg.state);
    } else if (msg.t === 'snap') {
      (msg.ps || []).forEach(function (row) {
        if (row[0] === c.myId) { c.local.pos = [row[1], row[2], row[3]]; c.local.alive = !!row[9]; return; }
        var p = c.players[row[0]];
        if (!p) return;
        p.target = [row[1], row[2], row[3]];
        p.yaw = row[4]; p.pitch = row[5]; p.anim = row[6]; p.health = row[7]; p.slot = row[8]; p.alive = !!row[9];
      });
      this.arena.onSnapshot(msg);
    } else if (msg.t === 'state') {
      this.arena.onState(msg.s);
      this.arena.updateObjective(msg.s);
    } else if (msg.t === 'spawn') {
      c.local.pos = msg.p.slice();
      c.local.alive = true;
    } else if (msg.t === 'slot') {
      if (c.players[msg.id]) c.players[msg.id].slot = msg.i;
    } else if (msg.t === 'join' && msg.player) {
      this.person(msg.player);
    }
    (this.handlers[msg.t] || []).forEach(function (fn) { fn(msg); });
  };
  /* Behind somebody's shoulder, pulled in by whatever wall is there. */
  Run.prototype.behind = function (id) {
    var p = this.client.players[id], phys = this.client.physics;
    if (!p) return null;
    var pivot = [p.pos[0], p.pos[1] + 5.4, p.pos[2]], best = null;
    [0, 0.6, -0.6, 1.2, -1.2, 2.2].forEach(function (turn) {
      var yaw = (p.yaw || 0) + turn, dir = [-Math.sin(yaw) * 0.93, 0.36, -Math.cos(yaw) * 0.93];
      var clear = phys.rayDistance(pivot, dir, 15) - 1.0;
      if (!best || clear > best.clear + 2.5) best = { clear: clear, yaw: yaw, dir: dir };
    });
    var d = Math.max(2.5, best.clear);
    var eye = [pivot[0] + best.dir[0] * d, pivot[1] + best.dir[1] * d, pivot[2] + best.dir[2] * d];
    var dx = p.pos[0] - eye[0], dy = p.pos[1] + 3.6 - eye[1], dz = p.pos[2] - eye[2];
    return { eye: eye, yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)), at: p.pos };
  };
  function looking(cam) {
    var dx = cam[1][0] - cam[0][0], dy = cam[1][1] - cam[0][1], dz = cam[1][2] - cam[0][2];
    return { eye: cam[0], yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)), fov: cam[2] };
  }
  /* One frame: everybody drawn when somebody is looking, the plugin always. */
  Run.prototype.frame = function (dt, shown) {
    var c = this.client, arena = this.arena, self = this;
    this.time += dt;
    timers.slice().forEach(function (t) {
      if (t.at > T) return;
      if (t.every) t.at += t.every; else timers = timers.filter(function (q) { return q !== t; });
      t.fn();
    });
    var held = c.local.pos;
    if (this.view.at) c.local.pos = this.view.at.slice();
    pushed = 0;
    r.beginFrame(dt);
    var view = this.view, jolt = arena.jolt();
    var eye = jolt ? [view.eye[0] + jolt[0], view.eye[1] + jolt[1], view.eye[2] + jolt[2]] : view.eye;
    r.setCamera(eye, view.yaw + (jolt ? jolt[3] || 0 : 0), view.pitch, view.fov || 68);
    Object.keys(c.players).forEach(function (id) {
      var p = c.players[id], k = Math.min(1, dt * 16);
      for (var i = 0; i < 3; i++) p.pos[i] += (p.target[i] - p.pos[i]) * k;
      if (!p.alive) { r.dropTag('p' + id); return; }
      if (!shown && Math.floor(self.time * 30) % 10) return;
      var parts = shown ? Avatar.build(p.avatar, { position: p.pos, yaw: p.yaw || 0, pitch: p.pitch || 0, time: self.time,
                                                   holding: (p.avatar.hotbar || [])[p.slot] || null,
                                                   pose: Avatar.smoothPose(p, p.anim || 'idle', self.time + p.id, 0, p.avatar, dt) })
        : [{ t: 'box', p: [p.pos[0], p.pos[1] + 3, p.pos[2]], s: [2, 2, 1], c: '#888888' }];
      if (arena.hidden(p)) { r.dropTag('p' + id); return; }
      parts = arena.avatarParts(p, parts, false);
      arena.disguised(p);
      parts.forEach(function (part) { r.push(part); });
      var tag = arena.nameTag(p);
      if (tag && tag.hide) { r.dropTag('p' + id); return; }
      var far = Math.hypot(p.pos[0] - eye[0], p.pos[1] - eye[1], p.pos[2] - eye[2]);
      if (far < 9) { r.dropTag('p' + id); return; }          // (it would fill the picture)
      r.queueTag('p' + id, p.name, (tag && tag.colour) || '#ffe08a', (tag && tag.sub) || '',
                 [p.pos[0], p.pos[1] + 7.6, p.pos[2]], Math.max(0.85, Math.min(3.4, 0.85 + far * 0.011)));
    });
    var others = pushed;
    arena.moveScale(); arena.canJump(); arena.gravityScale(); arena.jumpScale(); arena.forcesThird();
    var began = realNow();
    arena.draw(r, dt, this.time);
    var spent = realNow() - began;
    if (!shown) {
      S.ms = Math.max(S.ms || 0, 0);
      S.spent = (S.spent || 0) + spent;
      S.frames = (S.frames || 0) + 1;
    }
    S.parts = Math.max(S.parts || 0, pushed - others);
    c.local.pos = held;
    if (shown) r.render();
  };
  function sum(v) { return v[0] + v[1] + v[2]; }
  Run.prototype.light = function () {
    var veil = document.getElementById('wd-veil'), mask = document.getElementById('wd-mask');
    var now = sum(r.groundAmbient);
    var held = r.groundAmbient;
    r.setAmbient((this.client.map || {}).ambient || '#a0a8b8');
    var base = sum(r.groundAmbient);
    r.groundAmbient = held;
    return { dark: 1 - now / Math.max(1e-6, base), far: r.far, veil: veil ? parseFloat(veil.style.opacity) || 0 : 0,
             mask: mask ? parseFloat(mask.style.opacity) || 0 : 0 };
  };
  Run.prototype.leftOn = function () {
    var l = this.light(), out = [];
    if (Math.abs(l.dark) > 0.03) out.push('the light (' + l.dark.toFixed(2) + ' dark)');
    if (Math.abs(l.far - FAR) > 1) out.push('the fog (you see ' + Math.round(l.far) + ' of ' + FAR + ')');
    if (l.veil > 0.02) out.push('the veil');
    if (l.mask > 0.02) out.push('the masks');
    if (this.arena.jolt()) out.push('the shaking');
    // a screen of the place's own over the view
    Array.prototype.forEach.call(document.querySelectorAll('#game-root .hud [id^="wd-"]'), function (node) {
      if (/^wd-(veil|mask|reveal)$/.test(node.id)) return;
      var look = getComputedStyle(node);
      if (look.display !== 'none' && look.visibility !== 'hidden' && parseFloat(look.opacity) > 0.02) out.push('#' + node.id);
    });
    return out;
  };

  // ------------------------------------------------------------ the play
  var said = job.said.map(function (row) { return [row[0], JSON.parse(row[1])]; });
  var at = 0, run = new Run();
  T = said[0][0];
  S.run = run;
  S.errors = [];
  /* Wind the clock on to ``until``, hearing everything said on the way. */
  S.wind = function (until, late) {
    while (T < until - 1e-6) {
      T = Math.min(until, T + 1 / 30);
      while (at < said.length && said[at][0] <= T) {
        var msg = said[at++][1];
        if (!late || msg.t !== 'welcome') S.run.hear(msg);
      }
      if (S.follow) { var v = S.run.behind(S.follow); if (v) S.run.view = v; }
      S.run.frame(1 / 30, false);
    }
    return T;
  };
  S.guests = function () {
    // whoever is most in the thick of it, and somebody well away from them
    var c = S.run.client, ids = Object.keys(c.players).filter(function (id) { return c.players[id].alive; });
    function company(id) {
      return ids.filter(function (o) {
        var a = c.players[id].pos, b = c.players[o].pos;
        return o !== id && Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 22;
      }).length;
    }
    if (!ids.length) return [];
    var first = job.follow && job.names[job.follow] && c.players[job.names[job.follow]] ? String(job.names[job.follow]) :
      ids.slice().sort(function (a, b) { return company(b) - company(a) || a - b; })[0];
    var home = c.players[first].pos;
    var second = ids.slice().sort(function (a, b) {
      function d(id) { var q = c.players[id].pos; return Math.hypot(q[0] - home[0], q[1] - home[1], q[2] - home[2]); }
      return d(b) - d(a) || a - b;
    })[0];
    return [first, second];
  };
  S.look = function (who, cam) {
    S.run.view = cam ? looking(cam) : S.run.behind(who) || S.run.view;
    S.run.frame(1 / 60, true);
  };
  S.light = function () { return S.run.light(); };
  S.leftOn = function () { return S.run.leftOn(); };
  /* Somebody walks in now: the place as it stands, what a new screen is sent
     and nothing of what was said before. */
  S.walkIn = function (when) {
    at = 0;
    T = when;
    var welcome = null, state = null, me = null, last = null;
    while (at < said.length && said[at][0] <= when) {
      var msg = said[at++][1];
      if (msg.t === 'welcome') welcome = msg;
      if (msg.t === 'state') state = msg;
      if (msg.t === 'ame') me = msg;
      if (msg.t === 'snap') last = msg;
    }
    S.run = new Run();
    var hello = {};
    Object.keys(welcome).forEach(function (k) { hello[k] = welcome[k]; });
    hello.state = state ? state.s : welcome.state;
    S.run.hear(hello);
    if (me) S.run.hear(me);
    if (last) S.run.hear(last);
  };
  S.cutShort = function () {
    S.run.hear({ t: 'aend', winner: 'innocents', winner_name: '', reason: 'time', headline: 'the case is closed', rows: [],
                 columns: [['score', 'Points']], area: '', next: '', next_id: '', shuffle: false, 'in': 15, round: 1,
                 area_round: 1, rounds: 2, awards: [], reel: [], roles: {}, side: 'innocents' });
    at = said.length;
  };
  /* A person's own body on each of the place's floors that move, by the real
     physics at its real rate: on from one landing, stood still, off at the
     next, and back.  What went wrong, floor by floor. */
  S.ridesOut = function () {
    var run = S.run, c = run.client, phys = c.physics, extra = ((c.map || {}).markers || {}).extra || {};
    var found = {}, dt = 1 / 120, runNo = 1000;
    function trip(key, a, b) {
      var spec = extra.rides[key], from = spec.stops[a], to = spec.stops[b], me = c.local, wrong = [];
      function say(k, t) {
        var q = [k[0], k[1], t, 0.35 + Math.max(0.4, Math.hypot(from.p[0] - to.p[0], from.p[1] - to.p[1], from.p[2] - to.p[2]) / spec.speed), runNo];
        var rd = {};
        rd[key] = q;
        run.hear({ t: 'wds', s: { wd: { 'case': 0, goal: 1, prev: 0, hints: [], alive: 1, guests: 1, twist: '', on: false, left: 0,
                                        gun: false, rd: rd } } });
        return q[3];
      }
      function note(text) { if (wrong.indexOf(text) < 0) wrong.push(text); }
      function step(goal, speed) {
        T += dt;
        var dx = goal ? goal[0] - me.pos[0] : 0, dz = goal ? goal[2] - me.pos[2] : 0, d = Math.hypot(dx, dz);
        me.vel[0] = d > 0.3 ? dx / d * speed : 0;
        me.vel[2] = d > 0.3 ? dz / d * speed : 0;
        me.vel[1] -= 62 * dt;
        var result = phys.move(me, dt);
        run.arena.afterStep(me, result, dt);
        me.grounded = result.grounded;
        if (phys.blocked(me.pos[0], me.pos[1] + 0.1, me.pos[2])) {
          note('in the map at height ' + me.pos[1].toFixed(1));
        }
        return d;
      }
      runNo++;
      say([a, a], 0);
      me.pos = [from.off[0], from.off[1] + 0.05, from.off[2]];
      me.vel = [0, 0, 0];
      for (var i = 0; i < 40; i++) step(null, 0);
      if (Math.abs(me.pos[1] - from.off[1]) > 0.4) note('no floor on the landing of stop ' + a);
      for (i = 0; i < 360 && step(from.p, 14) > 0.35; i++) { /* on we get */ }
      if (Math.abs(me.pos[1] - from.p[1]) > 0.1) note('cannot be stepped onto at stop ' + a);
      runNo++;
      var secs = say([a, b], 0);
      for (i = 0; i < (secs + 0.1) / dt; i++) step(null, 0);
      runNo++;
      say([b, b], 0);
      for (i = 0; i < 20; i++) step(null, 0);
      if (Math.abs(me.pos[1] - to.p[1]) > 0.15 || Math.hypot(me.pos[0] - to.p[0], me.pos[2] - to.p[2]) > 1.5) {
        note('left behind between stops ' + a + ' and ' + b);
      }
      for (i = 0; i < 360 && step(to.off, 14) > 0.35; i++) { /* and off */ }
      if (Math.hypot(me.pos[0] - to.off[0], me.pos[2] - to.off[2]) > 1.2 || Math.abs(me.pos[1] - to.off[1]) > 0.4) {
        note('cannot be stepped off at stop ' + b);
      }
      return wrong;
    }
    Object.keys(extra.rides || {}).forEach(function (key) {
      var n = extra.rides[key].stops.length, wrong = [];
      for (var k = 0; k + 1 < n; k++) wrong = wrong.concat(trip(key, k, k + 1), trip(key, k + 1, k));
      found[key] = wrong.filter(function (w, i) { return wrong.indexOf(w) === i; });
    });
    return found;
  };
  S.finish = function () {
    // every sound anything asked for, and every sound the place brings
    var known = {}, silent = [];
    (String(GameAudio.prototype.play).match(/case '([a-z0-9_]+)'/g) || []).forEach(function (m) { known[m.slice(6, -1)] = 1; });
    Object.keys(window.__sounds).forEach(function (name) { known[name] = 1; });
    Object.keys(asked).forEach(function (name) { if (!known[name]) silent.push(name); });
    (window.__cues || []).forEach(function (name) { if (!known[name]) silent.push(name + ' (the arrival)'); });
    job.named.forEach(function (name) { if (!known[name] && silent.indexOf(name) < 0) silent.push(name); });
    var band = { tone: function () {}, noise: function () {}, later: function (ms, fn) { fn.call(band); } };
    Object.keys(window.__sounds).forEach(function (name) {
      try { window.__sounds[name].call(band, 1); } catch (e) { silent.push(name + ' (' + e.message + ')'); }
    });
    return { silent: silent, ms: (S.spent || 0) / Math.max(1, S.frames || 1), parts: S.parts || 0, banners: banners };
  };
}

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  var out = arg('out', process.cwd());
  fs.mkdirSync(out, { recursive: true });
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  var page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  var errors = [];
  function heard(text) { if (errors.indexOf(text) < 0) errors.push(text); }
  page.on('pageerror', function (err) { heard(err.message); });
  page.on('console', async function (msg) {
    if (msg.type() !== 'error') return;
    var words = await Promise.all(msg.args().map(function (a) {
      return a.evaluate(function (v) { return v instanceof Error ? v.message + ' ' + String(v.stack).split('\n').slice(1, 2).join('').trim() : String(v); })
        .catch(function () { return ''; });
    }));
    heard(words.join(' ').slice(0, 300) || msg.text());
  });
  await page.setContent(PAGE);
  await page.addStyleTag({ path: path.join(ROOT, 'static/css/game.css') });
  for (var i = 0; i < BEFORE.length; i++) {
    await page.addScriptTag({ path: path.join(ROOT, BEFORE[i]) });
    if (!/audio\.js$/.test(BEFORE[i])) continue;
    // every sound anybody registers from here on: the animals', the world's
    // and the place's
    await page.evaluate(function () {
      window.__sounds = {};
      var register = GameAudio.register;
      GameAudio.register = function (name, fn) { window.__sounds[name] = fn; return register(name, fn); };
    });
  }
  await page.evaluate(function () {
    var scene = AreaIntro.register;
    AreaIntro.register = function (id, spec) { (window.__scenes = window.__scenes || {})[id] = spec; return scene(id, spec); };
  });
  for (var s = 0; s < job.scripts.length; s++) await page.addScriptTag({ path: path.join(ROOT, job.scripts[s]) });
  await page.evaluate(function (id) {
    var spec = (window.__scenes || {})[id];
    window.__cues = spec ? (spec.cues || []).map(function (c) { return c[1]; }) : [];
  }, job.world.prefix + '_' + job.place);
  await page.evaluate(stage, job);

  var times = job.times, files = [];
  var on = times.on, off = times.off, span = off - on;
  var report = { errors: [], late_errors: [], files: files };
  async function shot(name, who, cam) {
    await page.evaluate(function (a) { STAGE.look(a[0], a[1]); }, [who, cam || null]);
    await page.waitForTimeout(30);
    var file = path.join(out, job.place + '_' + String(files.length).padStart(2, '0') + '_' + name + '.png');
    await page.screenshot({ path: file });
    files.push(file);
  }
  async function wind(to) { await page.evaluate(function (t) { STAGE.wind(t); }, to); }
  async function views(label, more) {
    var who = await page.evaluate(function () { return STAGE.guests(); });
    if (who.length) await shot(label + '_guest', who[0]);
    if (who.length > 1 && more) await shot(label + '_other', who[1]);
    if (job.cameras.length) await shot(label + '_room', null, job.cameras[Math.min(1, job.cameras.length - 1)]);
    for (var c = 0; c < job.cams.length; c++) await shot(label + '_cam' + c, null, job.cams[c]);
  }
  await wind((times.warn || on) - 0.6);
  if (job.at.length) await views('before', false);
  var darkest = 0, nearest = 1e9, main = null;
  var marks = job.at.map(function (k) { return on + span * k; });
  var watch = [on + 1, on + span * 0.35, on + span * 0.35 + 3.0, on + span * 0.6, on + span * 0.85].filter(function (t) { return t < off - 0.1; });
  var stops = marks.concat(watch).sort(function (a, b) { return a - b; });
  for (var k = 0; k < stops.length; k++) {
    await wind(stops[k]);
    var l = await page.evaluate(function () { return STAGE.light(); });
    darkest = Math.max(darkest, l.dark);
    nearest = Math.min(nearest, l.far);
    if (Math.abs(stops[k] - watch[2]) < 1e-6) main = l;
    if (marks.indexOf(stops[k]) >= 0) await views('twist' + Math.round((stops[k] - on) / span * 100), true);
  }
  await wind(off + 3.6);
  report.left_on = (await page.evaluate(function () { return STAGE.leftOn(); })).join(', ');
  if (job.at.length) await views('after', false);
  report.errors = errors.slice();
  errors.length = 0;

  // somebody walks in a third of the way through it
  await page.evaluate(function (t) { STAGE.walkIn(t); }, on + span * 0.35);
  await wind(on + span * 0.35 + 3.0);
  var late = await page.evaluate(function () { return STAGE.light(); });
  report.late_same = !main || (Math.abs(late.dark - main.dark) < 0.12 && Math.abs(late.far - main.far) < 40 &&
                               Math.abs(late.veil - main.veil) < 0.25 && Math.abs(late.mask - main.mask) < 0.1);
  report.late = main ? 'dark ' + main.dark.toFixed(2) + ' / ' + late.dark.toFixed(2) + ', veil ' + main.veil.toFixed(2) + ' / ' +
    late.veil.toFixed(2) + ', sees ' + Math.round(main.far) + ' / ' + Math.round(late.far) : '';
  // and the case is closed there and then
  await page.evaluate(function () { STAGE.cutShort(); });
  await page.evaluate(function (t) { STAGE.wind(t); }, on + span * 0.35 + 7.0);
  report.cut_short = (await page.evaluate(function () { return STAGE.leftOn(); })).join(', ');
  report.rides = await page.evaluate(function () { return STAGE.ridesOut(); });
  report.late_errors = errors.slice();
  var end = await page.evaluate(function () { return STAGE.finish(); });
  Object.keys(end).forEach(function (key) { report[key] = end[key]; });
  report.dark = darkest;
  report.far = Math.round(nearest);
  await browser.close();
  console.log(JSON.stringify(report));
})().catch(function (err) { console.error(err); process.exit(1); });
