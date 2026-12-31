#!/usr/bin/env node
/* The browser half of tools/railrace.py: a recorded race, played back through
   Rail Rivals' own plugin (static/js/worlds/rail_rivals.js), the twists and
   the line's own script, on the engine's own renderer in headless Chromium.

     node tools/railrace.js --job job.json --out dir

   The clocks are the race's (performance.now, Date.now) and Math.random is
   seeded, so the same race draws the same frames every time.  The report is
   one line of JSON, the last thing printed. */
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
// the game page's own order (templates/game.html), less what needs the page
var BEFORE = ['engine/gl.js', 'engine/geometry.js', 'engine/shapes.js', 'engine/textures.js',
              'engine/world_emblems.js', 'engine/renderer.js', 'engine/avatar.js', 'engine/pet.js',
              'engine/zombies.js', 'engine/particles.js', 'engine/audio.js', 'ui/thumbs.js',
              'game/physics.js', 'game/rigs.js', 'game/fauna.js', 'game/mannequin.js',
              'game/area_intro.js', 'game/arena.js'].map(function (f) { return 'static/js/' + f; });

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  var out = arg('out', process.cwd());
  fs.mkdirSync(out, { recursive: true });
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  var W = 1280, H = 720;
  var page = await (await browser.newContext({ viewport: { width: W, height: H } })).newPage();
  var errors = [];
  page.on('pageerror', function (err) { errors.push(err.message); });
  page.on('console', function (msg) { if (msg.type() === 'error') errors.push(msg.text()); });
  await page.setContent('<html><body style="margin:0;background:#000"><canvas id="c" width="' + W +
                        '" height="' + H + '" style="width:' + W + 'px;height:' + H +
                        'px;display:block"></canvas><div id="game-root"><div class="hud" ' +
                        'style="position:fixed;inset:0"><div id="objective"></div></div></div></body></html>');
  // the race's own time, and luck that comes out the same
  await page.evaluate(function () {
    window.BH = { user: { name: 'watcher' } };
    window.__now = 1000;
    window.__tick = performance.now.bind(performance);          // (the real one, for timing)
    performance.now = function () { return window.__now * 1000; };
    // (a town clock asks for new Date())
    var RealDate = Date, stamp = function () { return 1.7e12 + window.__now * 1000; };
    window.Date = function () { return arguments.length ? new RealDate(arguments[0]) : new RealDate(stamp()); };
    window.Date.now = stamp;
    var s = 12345;
    Math.random = function () { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296; };
  });
  var scripts = BEFORE.concat(job.scripts || []);
  for (var i = 0; i < scripts.length; i++) {
    var file = path.join(ROOT, scripts[i]);
    if (!fs.existsSync(file)) { errors.push('missing script ' + scripts[i]); continue; }
    try { await page.addScriptTag({ path: file }); } catch (e) { errors.push(scripts[i] + ': ' + e.message); }
  }

  await page.evaluate(function (job) {
    var map = job.map, C = map.markers.centre || [0, 0, 0];
    var r = new Renderer(document.getElementById('c'), { antialias: true });
    r.far = Math.max(1400, map.fog || 0);
    r.setSky(map.sky);
    r.setAmbient(map.ambient);
    var R = window.__R = { banners: [], hud: [], prompts: [], labels: {}, sounds: {}, held: {}, twist: false,
                           twist_parts: 0, twist_ms: 0, twist_quiet: false, race_parts: 0, race_ms: 0,
                           cart_look: false, hash: 0 };
    function once(list, text) { if (text && list.indexOf(text) < 0 && list.length < 200) list.push(text); }
    function plain(html) { return String(html || '').replace(/<[^>]+>/g, '').replace(/&bull;/g, '·').replace(/&amp;/g, '&'); }
    R.once = once; R.plain = plain;
    // the client a plugin leans on, as much of it as one does
    var client = window.__client = {
      world: job.world, myId: job.me, myTeam: job.team, map: map, players: {}, state: {},
      constants: { gravity: 62, walk: 22, jump: 34, size: [3.2, 5.4, 2.0] }, avatar: { hotbar: [] },
      local: { pos: [C[0], 6, C[2]], vel: [0, 0, 0], yaw: 0, pitch: 0, alive: true },
      settings: { showNames: true }, renderer: r, staticParts: map.parts, rebuildStatic: function () {},
      cameraPosition: function () { return { eye: window.__eye || client.local.pos }; },
      volumeAt: function (p) { return Math.max(0, 1 - Math.hypot(p[0] - client.local.pos[0], p[2] - client.local.pos[2]) / 160); },
      audio: { play: function (name) { R.sounds[name] = (R.sounds[name] || 0) + 1; }, later: function () {} },
      hud: { setRespawn: function () {}, setPrompt: function () {}, setTeam: function () {}, toast: function () {} },
      net: { on: function (t, fn) { (client.on[t] = client.on[t] || []).push(fn); }, send: function () {} }, on: {}
    };
    client.physics = new Physics(map, client.constants);
    AreaIntro.play = function () { return true; };             // (tools/areacheck.py plays the arrivals)
    var Twists = window.RailTwists || {};
    // the twist's half, watched as the plugin calls it
    Object.keys(Twists).forEach(function (kind) {
      if (typeof Twists[kind] !== 'function') return;
      var make = Twists[kind];
      Twists[kind] = function (ctx) {
        var tw = make(ctx);
        R.twist = R.twist || kind === (map.markers.extra || {}).twist;
        R.twist_quiet = !tw.draw;
        if (tw.draw) {
          var draw = tw.draw;
          tw.draw = function (renderer, time, dt) {
            var n0 = window.__pushed, t0 = window.__tick();
            draw.call(tw, renderer, time, dt);
            R.twist_parts = Math.max(R.twist_parts, window.__pushed - n0);
            window.__twistMs += window.__tick() - t0;
          };
        }
        if (tw.held) {
          var held = tw.held;
          tw.held = function (reason) { var w = held.call(tw, reason); if (w) R.held[reason] = w; return w; };
        }
        Object.keys(tw.labels || {}).forEach(function (k) { R.labels[k] = plain(tw.labels[k]); });
        return tw;
      };
    });
    var arena = window.__arena = new Arena(client);
    var banner = arena.banner;
    arena.banner = function (title, sub, kind, ms) {
      if (kind !== 'count') once(R.banners, window.__stamp() + '  ' + plain(title) + (sub ? '  --  ' + plain(sub) : '') +
                                 (kind ? '   [' + kind + ']' : ''));
      return banner.call(arena, title, sub, kind, ms);
    };
    arena.bind(client.net);
    R.cart_look = !!((Twists.cartLooks || {})[(map.markers.extra || {}).cart_style]);
    // the scenery is areacheck's business: drawn for the pictures (and the
    // digest), counted apart from what the race itself draws
    var build = Rigs.build, drawRigs = Rigs.draw;
    Rigs.build = function (m, ctx) { window.__rigCtx = ctx; return build(m, ctx); };
    Rigs.draw = function () {
      if (!window.__scenery && !job.digest) return 0;
      var n0 = window.__pushed, t0 = window.__tick(), n = drawRigs.apply(Rigs, arguments);
      window.__rigParts += window.__pushed - n0;
      window.__rigMs += window.__tick() - t0;
      return n;
    };
    window.__carts = function () { return window.__rigCtx && window.__rigCtx.carts ? window.__rigCtx.carts() : []; };
    // everything drawn, counted (and hashed)
    var raw = r.pushRaw, push = r.push, tag = r.queueTag;
    window.__pushed = window.__rigParts = window.__rigMs = window.__twistMs = 0;
    function mix(v) {
      var text = typeof v === 'number' ? v.toFixed(4) : typeof v === 'string' ? v : JSON.stringify(v) || '';
      for (var i = 0; i < text.length; i++) R.hash = (R.hash * 31 + text.charCodeAt(i)) | 0;
    }
    r.pushRaw = function () {
      window.__pushed++;
      if (job.digest) for (var i = 0; i < 15; i++) mix(arguments[i] === undefined ? '' : arguments[i]);
      return raw.apply(r, arguments);
    };
    r.push = function (part, offset) { window.__pushed++; if (job.digest) mix(part); return push.call(r, part, offset); };
    r.queueTag = function (key, text, colour, sub, position, scale) {
      if (job.digest) { mix(text); mix(sub); mix(position); }
      return tag.call(r, key, text, colour, sub, position, scale);
    };
    window.__stamp = function () {
      var t = Math.max(0, window.__now - job.start);
      return ('  ' + Math.floor(t / 60)).slice(-2) + ':' + ('0' + Math.floor(t % 60)).slice(-2);
    };
    arena.onMap(map);
    r.buildStatic(map.parts);
    // everywhere there might be something to hold E at: the map's marks, and
    // any lone place among what it tells the rules
    window.__marks = [];
    Object.keys(map.markers.points || {}).forEach(function (kind) {
      map.markers.points[kind].forEach(function (m) { window.__marks.push([kind, m.p]); });
    });
    (function look(name, v, depth) {
      if (!v || typeof v !== 'object' || depth > 5) return;
      if (Array.isArray(v) && v.length === 3 && v.every(function (n) { return typeof n === 'number'; })) {
        if (Math.abs(v[0] - C[0]) < 600 && Math.abs(v[2] - C[2]) < 600) window.__marks.push([name, v]);
        return;
      }
      if (Array.isArray(v) && v.length > 12) return;              // (a path, not places)
      Object.keys(v).forEach(function (k) {
        if (depth || (k !== 'lanes' && k !== 'rigs')) look(isNaN(k) ? k : name, v[k], depth + 1);
      });
    })('', map.markers.extra || {}, 0);
  }, job);

  // the log in the order it came, a frame every tenth of a second
  var log = job.log, at = (job.at || []).slice().sort(function (a, b) { return a - b; });
  var files = [], step = job.digest ? 0.5 : 0.1, t = job.start, next = 0;
  while (t < job.end) {
    var until = at.length ? Math.min(job.end, job.start + at[0]) : job.end;
    until = Math.min(until, t + 30);                            // (a page call at a time)
    var batch = [];
    while (next < log.length && log[next][0] <= until) batch.push(log[next++]);
    await page.evaluate(function (args) {
      var batch = args[0], t0 = args[1], until = args[2], step = args[3];
      var c = window.__client, arena = window.__arena, r = c.renderer, R = window.__R, i = 0, frame = 0;
      function play(msg) {
        if (msg.t === 'snap') {
          (msg.ps || []).forEach(function (p) {
            if (p[0] === c.myId) return;
            var who = c.players[p[0]] || (c.players[p[0]] = { id: p[0], name: 'p' + p[0], vel: [0, 0, 0] });
            who.pos = [p[1], p[2], p[3]]; who.yaw = p[4]; who.anim = p[6]; who.alive = !!p[9];
          });
          arena.onSnapshot(msg);
        } else if (msg.t === 'state') {
          c.state = msg.s;
          (msg.s.scoreboard || []).forEach(function (row) { if (c.players[row.id]) c.players[row.id].team = row.team; });
          arena.onState(msg.s);
        }
        (c.on[msg.t] || []).forEach(function (fn) { fn(msg); });
      }
      for (var now = t0 + step; now <= until + 1e-6; now += step, frame++) {
        window.__now = now;
        while (i < batch.length && batch[i][0] <= now) play(batch[i++][1]);
        // stand at every mark in turn, to hear what it says
        if (window.__marks.length) {
          var mark = window.__marks[Math.floor(now * 2) % window.__marks.length];
          c.local.pos = [mark[1][0] + 0.5, mark[1][1], mark[1][2] + 0.5];
          var said = arena.call('prompt');
          if (said) R.once(R.prompts, mark[0] + ': ' + R.plain(said).replace(/\d+s/g, 'Ns'));
        }
        r.beginFrame(step);
        window.__pushed = window.__rigParts = window.__rigMs = 0;
        var began = window.__tick();
        arena.call('draw', r, step, now);
        window.__frames = (window.__frames || 0) + 1;
        window.__raceMs = (window.__raceMs || 0) + window.__tick() - began - window.__rigMs;
        R.race_parts = Math.max(R.race_parts, window.__pushed - window.__rigParts);
        if (frame % 5 === 0) {
          var hud = arena.call('hud', c.state) || {};
          R.once(R.hud, R.plain(hud.sub).replace(/\d+:\d\d/g, 'M:SS').replace(/\b\d+(\.\d+)?/g, 'N'));
        }
      }
      while (i < batch.length) play(batch[i++][1]);
    }, [batch, t, until, step]).catch(function (e) { errors.push(e.message.split('\n')[0]); });
    t = until;
    if (at.length && t >= job.start + at[0] - 1e-6) {
      var when = at.shift();
      for (var v = 0; v < job.look.length; v++) {
        var data = await page.evaluate(function (args) {
          var look = args[0], C = args[1];
          var c = window.__client, arena = window.__arena, r = c.renderer;
          var carts = window.__carts(), eye, target, fov = 62;
          if (/^[-\d.]+,/.test(look)) {
            var n = look.split(',').map(Number);
            eye = [n[0] + C[0], n[1], n[2] + C[2]]; target = [n[3] + C[0], n[4], n[5] + C[2]]; fov = n[6] || 60;
          } else {
            var pick = carts.filter(function (q) { return q.team === look; })[0] ||
              carts.filter(function (q) { return q.held; })[0] ||
              carts.sort(function (a, b) { return b.f - a.f; })[0];
            if (!pick) return '';
            var back = 27, side = 11, s = Math.sin(pick.yaw), k = Math.cos(pick.yaw);
            eye = [pick.pos[0] - s * back + k * side, pick.pos[1] + 15, pick.pos[2] - k * back - s * side];
            target = [pick.pos[0] + s * 12, pick.pos[1] + 3, pick.pos[2] + k * 12];
            var dir = [eye[0] - target[0], eye[1] - target[1], eye[2] - target[2]];
            var len = Math.hypot(dir[0], dir[1], dir[2]);
            var clear = c.physics.rayDistance(target, dir.map(function (d) { return d / len; }), len) - 1;
            if (clear < len) eye = target.map(function (p, i) { return p + dir[i] / len * Math.max(12, clear); });
          }
          window.__eye = eye;
          window.__scenery = true;
          c.local.pos = [eye[0], target[1], eye[2]];
          // a little of it from here, so what is only drawn near the eye is there
          for (var f = 0; f < 6; f++) { r.beginFrame(0.02); arena.call('draw', r, 0.02, window.__now); }
          arena.drawDynamic(r);
          Object.keys(c.players).forEach(function (id) {
            var p = c.players[id];
            if (!p.pos || !p.alive) return;
            var red = p.team === 'red', yaw = p.yaw || 0, x = p.pos[0], y = p.pos[1], z = p.pos[2];
            var parts = [{ t: 'box', p: [x, y + 1.05, z], s: [1.9, 2.1, 0.95], c: '#0d69ac', r: [0, yaw, 0] },
                         { t: 'box', p: [x, y + 3.1, z], s: [2.0, 2.0, 1.0], c: red ? '#c4281c' : '#2f6aa8', r: [0, yaw, 0] },
                         { t: 'box', p: [x, y + 4.75, z], s: [1.2, 1.2, 1.2], c: '#f5cd30', r: [0, yaw, 0] }];
            parts = arena.avatarParts(p, parts, false) || parts;
            parts.forEach(function (q) { r.push(q); });
          });
          r.resize();
          r.setCameraMatrix(eye, target, fov);
          r.render();
          window.__eye = null;
          window.__scenery = false;
          return document.getElementById('c').toDataURL('image/png');
        }, [job.look[v], job.centre]).catch(function (e) { errors.push(e.message.split('\n')[0]); return ''; });
        if (!data) continue;
        var name = path.join(out, job.line + '_' + String(Math.round(when)).padStart(3, '0') + 's_' +
                             (/^[-\d.]+,/.test(job.look[v]) ? 'view' + v : job.look[v]) + '.png');
        fs.writeFileSync(name, Buffer.from(data.split(',')[1], 'base64'));
        files.push(name);
      }
    }
  }
  var said = await page.evaluate(function () {
    var R = window.__R;
    R.twist_ms = window.__twistMs / Math.max(1, window.__frames || 1);
    R.race_ms = (window.__raceMs || 0) / Math.max(1, window.__frames || 1);
    ['signal', 'drift', 'bridge'].forEach(function (k) { R.held[k] = R.held[k] || "the world's own"; });
    R.sounds = Object.keys(R.sounds).sort().map(function (k) { return k + ' x' + R.sounds[k]; });
    R.digest = (R.hash >>> 0).toString(16);
    delete R.once; delete R.plain; delete R.hash;
    return R;
  });
  said.errors = errors.slice(0, 20);
  said.files = files;
  if (!job.digest) delete said.digest;
  await browser.close();
  console.log(JSON.stringify(said));
})().catch(function (err) { console.error(err); process.exit(1); });
