#!/usr/bin/env node
/* The browser half of tools/pbstage.py: what the server said to one pirate,
   played back into Plunder Bay's real plugin with the clock wound by hand.

     node tools/pbstage.js --job job.json --out dir

   Everything round the plugin that is not the plugin is a stand-in here (the
   client, its sockets, its HUD); the engine, the shared arena code, the
   world's scripts and the island's own are the real ones.  The report is one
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
              'engine/world_emblems.js', 'engine/renderer.js', 'engine/avatar.js', 'engine/particles.js',
              'engine/audio.js', 'game/physics.js', 'game/rigs.js', 'game/fauna.js', 'game/mannequin.js',
              'game/area_intro.js', 'game/arena.js'].map(function (f) { return 'static/js/' + f; });
var PAGE = '<html><body style="margin:0;background:#000"><style>*{transition:none!important;animation:none!important}' +
  '#stage-view{position:fixed;left:0;top:0;width:960px;height:540px;display:block}' +
  '#toast-wrap,#objective,#prompt{z-index:20}</style>' +
  '<div id="game-root"><canvas id="stage-view" width="960" height="540"></canvas><div class="hud"></div></div></body></html>';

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
  var pushed = 0, mine = 0, inTwist = false, push = r.push.bind(r), pushRaw = r.pushRaw.bind(r);
  r.push = function (part, offset) { pushed++; if (inTwist) mine++; return push(part, offset); };
  r.pushRaw = function () { pushed++; if (inTwist) mine++; return pushRaw.apply(null, arguments); };
  var asked = {}, banners = [], prompts = [];
  S.errors = [];
  /* A throw is written down once, with where it came from, and the run goes on. */
  function safely(what, fn) {
    try { return fn(); } catch (e) {
      var text = what + ': ' + e.message + ' ' + String(e.stack).split('\n').slice(1, 3).map(function (l) {
        return l.trim().replace(/^at /, '').replace(/^.*\(/, '(').replace(/^.*static\/js\//, '').replace(/\)$/, '');
      }).join(' < ');
      if (S.errors.indexOf(text) < 0) S.errors.push(text);
      return undefined;
    }
  }
  // what the twist itself draws is counted apart from everything else
  var kinds = (window.PBTwists && PBTwists.kinds) || {}, def = kinds[job.kind];
  if (def) {
    ['draw', 'drawNpc'].forEach(function (name) {
      var fn = def[name];
      if (!fn) return;
      def[name] = function () {
        inTwist = true;
        try { return fn.apply(def, arguments); } finally { inTwist = false; }
      };
    });
  }

  // -------------------------------------------------- a run of the plugin
  function Run() {
    timers = [];
    document.querySelector('#game-root .hud').innerHTML =
      '<div id="objective"></div><div id="toast-wrap"></div><div id="prompt"></div>';
    var self = this, handlers = {};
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
        if (text && prompts.indexOf(text) < 0) prompts.push(text);
        node.innerHTML = text || '';
        node.classList.toggle('on', !!text);
      }
    };
    ['setRespawn', 'buildHotbar', 'setSlot', 'setScope', 'setTeam', 'setHealth'].forEach(function (k) { hud[k] = function () {}; });
    var particles = null;
    try { particles = new Particles(r.gl); particles.enabled = true; } catch (e) { particles = null; }
    this.client = {
      world: job.world, avatar: { hotbar: [], colors: {}, items: {} }, myId: 0, myTeam: '', players: {}, keys: {},
      local: { pos: [0, 0, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, alive: true, health: 100, grounded: true, anim: 'idle' },
      renderer: r, hud: hud, tracers: [], recoil: 0, ammo: [], reserve: [], map: null, physics: null, constants: {},
      audio: { play: function (name) { asked[name] = (asked[name] || 0) + 1; } },
      particles: particles || { burst: function () {}, spawn: function () {} },
      net: { on: function (type, fn) { (handlers[type] = handlers[type] || []).push(fn); }, send: function () {} },
      updateAmmoHud: function () {}, muzzleFor: function (id, at) { return at.slice(); }, volumeAt: function () { return 1; },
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
    if (data.id === this.client.myId) { this.client.myTeam = data.team || this.client.myTeam; return; }
    var p = this.client.players[data.id] = JSON.parse(JSON.stringify(data));
    p.pos = (data.p || data.pos || [0, 0, 0]).slice();
    p.target = p.pos.slice();
    p.alive = data.alive !== false;
  };
  Run.prototype.hear = function (msg, when) {
    var c = this.client, self = this;
    if (msg.t === 'welcome') {
      c.myId = msg.you.id;
      c.myTeam = msg.you.team || c.myTeam;
      c.constants = msg.constants || {};
      this.map(msg.map);
      (msg.players || []).forEach(function (p) { self.person(p); });
      c.local.pos = (msg.you.p || msg.you.pos).slice();
      this.arena.onState(msg.state);
    } else if (msg.t === 'snap') {
      (msg.ps || []).forEach(function (row) {
        if (row[0] === c.myId) {
          var there = [row[1], row[2], row[3]];
          c.local.alive = !!row[9];
          self.anim = row[6];
          if (self.board) {
            // on a ride the browser goes by its own sums: they had better be the server's
            var at = self.board.line.at(when - self.board.t);
            if (!at.done) {
              S.rideGap = Math.max(S.rideGap || 0, Math.hypot(at.p[0] - there[0], at.p[1] - there[1], at.p[2] - there[2]));
              S.rideSeen = (S.rideSeen || 0) + 1;
              return;
            }
            self.board = null;
          }
          c.local.pos = there;
          return;
        }
        var p = c.players[row[0]];
        if (!p) return;
        p.target = [row[1], row[2], row[3]];
        p.yaw = row[4]; p.pitch = row[5]; p.anim = row[6]; p.health = row[7]; p.slot = row[8]; p.alive = !!row[9];
      });
      this.snap = msg;
      this.arena.onSnapshot(msg);
    } else if (msg.t === 'state') {
      this.arena.onState(msg.s);
      this.arena.updateObjective(msg.s);
      this.state = msg.s;
    } else if (msg.t === 'spawn') {
      c.local.pos = msg.p.slice();
      c.local.alive = true;
    } else if (msg.t === 'team') {
      c.myTeam = msg.team;
    } else if (msg.t === 'slot') {
      if (c.players[msg.id]) c.players[msg.id].slot = msg.i;
    } else if (msg.t === 'join' && msg.player) {
      this.person(msg.player);
    } else if (msg.t === 'pbx' && msg.k === 'ride' && msg.id === c.myId && window.PBRides) {
      var spec = msg.r || (((c.map.markers || {}).extra || {}).rides || [])[msg.i];
      if (spec) this.board = { line: PBRides.make(spec), t: when };
    }
    (this.handlers[msg.t] || []).forEach(function (fn) { fn(msg); });
  };
  /* Behind somebody's shoulder, pulled in by whatever wall is there; with a
     creature of the island's own close by, on the far side of them from it,
     looking at the both of them. */
  Run.prototype.behind = function (id) {
    var c = this.client, p = id === c.myId ? { pos: c.local.pos, yaw: this.view.yaw } : c.players[id], phys = c.physics;
    if (!p) return null;
    var beast = null, near = 60;
    (((this.snap || {}).ax || {}).np || []).forEach(function (n) {
      var d = Math.hypot(n[2] - p.pos[0], n[4] - p.pos[2]);
      if (d < near && d > 3) { near = d; beast = [n[2], n[3] + 5, n[4]]; }
    });
    var facing = beast ? Math.atan2(beast[0] - p.pos[0], beast[2] - p.pos[2]) : (p.yaw || 0);
    var pivot = [p.pos[0], p.pos[1] + 5.4, p.pos[2]], best = null;
    [0, 0.6, -0.6, 1.2, -1.2, 2.2].forEach(function (turn) {
      var yaw = facing + turn, dir = [-Math.sin(yaw) * 0.93, 0.36, -Math.cos(yaw) * 0.93];
      var clear = phys.rayDistance(pivot, dir, beast ? 24 : 19) - 1.0;
      if (!best || clear > best.clear + 2.5) best = { clear: clear, yaw: yaw, dir: dir };
    });
    var d = Math.max(2.5, best.clear);
    var eye = [pivot[0] + best.dir[0] * d, pivot[1] + best.dir[1] * d, pivot[2] + best.dir[2] * d];
    var at = [p.pos[0], p.pos[1] + 3.6, p.pos[2]];
    if (beast) for (var i = 0; i < 3; i++) at[i] = at[i] * 0.55 + beast[i] * 0.45;
    var dx = at[0] - eye[0], dy = at[1] - eye[1], dz = at[2] - eye[2];
    return { eye: eye, yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) };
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
    // your own body: standing where the server has you, and whatever the
    // island does to it
    var result = { grounded: true, landed: false };
    c.local.vel = [0, 0, 0];
    arena.moveScale(); arena.canJump(); arena.gravityScale(); arena.jumpScale(); arena.forcesThird();
    arena.canFire(null); arena.camera();
    arena.afterStep(c.local, result, dt);
    pushed = mine = 0;
    r.beginFrame(dt);
    var view = this.view, jolt = arena.jolt();
    var eye = jolt ? [view.eye[0] + jolt[0], view.eye[1] + jolt[1], view.eye[2] + jolt[2]] : view.eye;
    r.setCamera(eye, view.yaw + (jolt ? jolt[3] || 0 : 0), view.pitch, view.fov || 68);
    arena.drawDynamic(r);
    Object.keys(c.players).forEach(function (id) {
      var p = c.players[id], k = Math.min(1, dt * 16);
      for (var i = 0; i < 3; i++) p.pos[i] += (p.target[i] - p.pos[i]) * k;
      if (!p.alive || arena.hidden(p)) { r.dropTag('p' + id); return; }
      var parts = shown ? Avatar.build(p.avatar, { position: p.pos, yaw: p.yaw || 0, pitch: p.pitch || 0, time: self.time,
                                                   holding: (p.avatar.hotbar || [])[p.slot] || null,
                                                   pose: Avatar.smoothPose(p, p.anim || 'idle', self.time + p.id, 0, p.avatar, dt) })
        : [{ t: 'box', p: [p.pos[0], p.pos[1] + 3, p.pos[2]], s: [2, 2, 1], c: '#888888' }];
      parts = arena.avatarParts(p, parts, false);
      if (shown) parts.forEach(function (part) { r.push(part); });
      var tag = arena.nameTag(p);
      if (tag && tag.hide) { r.dropTag('p' + id); return; }
      var far = Math.hypot(p.pos[0] - eye[0], p.pos[1] - eye[1], p.pos[2] - eye[2]);
      r.queueTag('p' + id, p.name, (tag && tag.colour) || (p.team === 'red' ? '#ff8a7a' : '#8ac8ff'), (tag && tag.sub) || '',
                 [p.pos[0], p.pos[1] + 7.6, p.pos[2]], Math.max(0.85, Math.min(3.4, 0.85 + far * 0.011)));
    });
    if (shown && c.local.alive) {
      // and you, whom your own screen never shows
      var me = { avatar: { colors: {}, items: {}, hotbar: [] }, id: c.myId, team: c.myTeam, pos: c.local.pos, name: 'You' };
      this.body = this.body || {};
      arena.avatarParts(me, Avatar.build(me.avatar, { position: me.pos, yaw: view.yaw, pitch: 0, time: this.time, holding: null,
        pose: Avatar.smoothPose(this.body, this.anim || 'idle', this.time, 0, me.avatar, dt) }), true).forEach(function (part) { r.push(part); });
    }
    var others = pushed, began = realNow();
    arena.update(dt);
    arena.call('draw', r, dt, this.time);
    S.spent = (S.spent || 0) + realNow() - began;
    S.frames = (S.frames || 0) + 1;
    S.parts = Math.max(S.parts || 0, pushed - others);
    this.mine = mine;
    if (c.particles.update) c.particles.update(dt);
    if (shown) {
      r.render();
      if (c.particles.draw) c.particles.draw(r);
      if (r.drawTags) r.drawTags();
    }
  };

  // ------------------------------------------------------------ the play
  var said = job.said.map(function (row) { return [row[0], JSON.parse(row[1])]; });
  var at = 0;
  T = said[0][0];
  S.run = new Run();
  S.whose = function () {
    var who = job.me;
    job.focus.forEach(function (f) { if (f[0] <= T) who = f[1]; });
    return who;
  };
  /* Wind the clock on to ``until``, hearing everything said on the way; the
     most the twist drew of itself on any frame of it. */
  S.wind = function (until) {
    var most = 0;
    while (T < until - 1e-6) {
      T = Math.min(until, T + 1 / 30);
      while (at < said.length && said[at][0] <= T) {
        var row = said[at++];
        safely('hearing ' + row[1].t + ' ' + (row[1].k || ''), function () { S.run.hear(row[1], row[0]); });
      }
      var v = S.run.behind(S.run.board ? job.me : S.whose());
      if (v) S.run.view = v;
      safely('drawing', function () { S.run.frame(1 / 30, false); });
      most = Math.max(most, S.run.mine);
    }
    return most;
  };
  S.look = function (who, cam) {
    S.run.view = cam ? looking(cam) : S.run.behind(who === undefined || who === null ? S.whose() : who) || S.run.view;
    safely('drawing', function () { S.run.frame(1 / 60, true); });
  };
  /* Somebody comes aboard half way through it: a new screen, and what the
     server says to them from then on. */
  S.walkIn = function () {
    said = job.late.map(function (row) { return [row[0], JSON.parse(row[1])]; });
    at = 0;
    T = said[0][0] - 0.01;
    S.run = new Run();
  };
  S.leave = function () {
    // the server moves on in the middle of it: the same island again will do
    S.run.hear({ t: 'aphase', phase: 'intermission', left: 5 }, T);
    S.run.arena.swapMap(S.run.client.map);
    at = said.length;
  };
  S.finish = function () {
    // every sound anything asked for, and every sound the island brings
    var known = {}, silent = [];
    (String(GameAudio.prototype.play).match(/case '([a-z0-9_]+)'/g) || []).forEach(function (m) { known[m.slice(6, -1)] = 1; });
    Object.keys(window.__sounds).concat(window.__shared).forEach(function (name) { known[name] = 1; });
    Object.keys(asked).forEach(function (name) { if (!known[name]) silent.push(name); });
    (window.__cues || []).forEach(function (name) { if (!known[name]) silent.push(name + ' (the arrival)'); });
    var band = { tone: function () {}, noise: function () {}, later: function (ms, fn) { fn.call(band); } };
    Object.keys(window.__sounds).forEach(function (name) {
      try { window.__sounds[name].call(band, 1); } catch (e) { silent.push(name + ' (' + e.message + ')'); }
    });
    return { silent: silent, ms: (S.spent || 0) / Math.max(1, S.frames || 1), parts: S.parts || 0, banners: banners,
             prompts: prompts, ride_gap: S.rideGap === undefined ? null : +S.rideGap.toFixed(3), ride_seen: S.rideSeen || 0 };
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
  var page = await (await browser.newContext({ viewport: { width: 960, height: 540 } })).newPage();
  var errors = [];
  function heard(text) { if (errors.indexOf(text) < 0) errors.push(text); }
  page.on('pageerror', function (err) { heard(err.message + ' ' + String(err.stack).split('\n').slice(1, 2).join('').trim()); });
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
    // what is registered up to here is everybody's, from there on the
    // world's and the island's
    if (/audio\.js$/.test(BEFORE[i])) {
      await page.evaluate(function () {
        window.__shared = [];
        var register = GameAudio.register;
        GameAudio.register = function (name, fn) {
          if (window.__sounds) window.__sounds[name] = fn; else window.__shared.push(name);
          return register(name, fn);
        };
      });
    }
  }
  await page.evaluate(function () {
    window.__sounds = {};
    var scene = AreaIntro.register;
    AreaIntro.register = function (id, spec) { (window.__scenes = window.__scenes || {})[id] = spec; return scene(id, spec); };
  });
  for (var s = 0; s < job.scripts.length; s++) await page.addScriptTag({ path: path.join(ROOT, job.scripts[s]) });
  await page.evaluate(function (id) {
    var spec = (window.__scenes || {})[id];
    window.__cues = spec ? (spec.cues || []).map(function (c) { return c[1]; }) : [];
  }, job.world.prefix + '_' + job.island);

  /* A throw anywhere in the page ends the call it was in, not the run. */
  async function run(fn, a) {
    try { return await page.evaluate(fn, a); } catch (e) {
      var lines = String(e.message).split('\n');
      heard(lines.slice(0, 2).join(' ').trim().slice(0, 300));
      return null;
    }
  }
  await run(stage, job);

  var times = job.times, files = [];
  var on = times.on, off = times.off, span = off - on;
  var report = { files: files, before_parts: 0, twist_parts: 0, after_parts: 0, late_parts: 0, same_parts: 0 };
  async function shot(name, who, cam) {
    await run(function (a) { STAGE.look(a[0], a[1]); }, [who, cam || null]);
    await page.waitForTimeout(30);
    var file = path.join(out, job.island + '_' + String(files.length).padStart(2, '0') + '_' + name + '.png');
    await page.screenshot({ path: file });
    files.push(file);
  }
  async function wind(to) { return (await run(function (t) { return STAGE.wind(t); }, to)) || 0; }

  // the rides first: a picture from the middle of each kind of one
  if (job.at.length) {
    var seen = {};
    for (var q = 0; q < job.said.length; q++) {
      if (job.said[q][1].indexOf('"k": "ride"') < 0) continue;
      var m = JSON.parse(job.said[q][1]);
      if (m.t !== 'pbx' || m.id !== job.me || seen[m.i] || job.said[q][0] > (times.warn || on)) continue;
      seen[m.i] = 1;
      if (Object.keys(seen).length > 4) break;
      await wind(job.said[q][0] + 1.0);
      await shot('ride' + m.i, job.me);
    }
  }
  report.before_parts = await wind((times.warn || on) - 0.6);
  if (job.cameras.length && job.at.length) await shot('before', null, job.cameras[0]);
  var stops = job.at.map(function (k) { return on + span * k; }).sort(function (a, b) { return a - b; });
  var halfway = times.late || on + span * 0.45;
  for (var k = 0; k < stops.length; k++) {
    report.twist_parts = Math.max(report.twist_parts, await wind(stops[k]));
    var pct = Math.round((stops[k] - on) / span * 100);
    await shot('twist' + pct, null);
    if (job.cameras.length) await shot('twist' + pct + '_view', null, job.cameras[k % job.cameras.length]);
    for (var c = 0; c < job.cams.length; c++) await shot('twist' + pct + '_cam' + c, null, job.cams[c]);
  }
  report.twist_parts = Math.max(report.twist_parts, await wind(Math.min(off, Math.max(halfway + 3, stops.length ? stops[stops.length - 1] : 0))));
  await wind(off + 8.0);
  report.after_parts = await wind(off + 8.3);
  // (what was written down in the page, and anything that got out of it)
  async function gather() {
    var inside = (await run(function () { return STAGE.errors.splice(0); })) || [];
    return inside.concat(errors.splice(0));
  }
  report.errors = await gather();

  // somebody comes aboard half way through it
  if (job.late.length) {
    await run(function () { STAGE.walkIn(); });
    report.late_parts = await wind(halfway + 4.0);
  }
  report.same_parts = report.twist_parts;
  report.late_errors = await gather();
  // and the server moves on there and then
  await run(function () { STAGE.leave(); });
  await wind(halfway + 5.0);
  report.leave_errors = await gather();
  var end = (await run(function () { return STAGE.finish(); })) || { silent: ['(the page is gone)'], ms: 0, parts: 0, banners: [], prompts: [], ride_gap: null, ride_seen: 0 };
  Object.keys(end).forEach(function (key) { report[key] = end[key]; });
  await browser.close();
  console.log(JSON.stringify(report));
})().catch(function (err) { console.error(err); process.exit(1); });
