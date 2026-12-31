#!/usr/bin/env node
/* The browser half of tools/areacheck.py: one map's client scripts, run for
   real in headless Chromium.

     node tools/areacheck.js --job job.json --out dir

   The job names the scripts the Game View would load for a round on this map
   (the world's own and this map's), the map as a client is sent it, its
   arrival scene and its picture.  ``mode: "check"`` loads them, draws ten
   seconds of the rigs from several places while the game's events go off
   round them, plays the arrival scene through and draws the picture, and
   reports everything that threw; ``mode: "shots"`` writes pictures.  The
   report is one line of JSON, the last thing printed. */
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
// the game page's own order (templates/game.html), without the parts of it
// that need the page itself
var BEFORE = ['engine/gl.js', 'engine/geometry.js', 'engine/shapes.js', 'engine/textures.js',
              'engine/world_emblems.js', 'engine/renderer.js', 'engine/avatar.js', 'engine/pet.js',
              'engine/zombies.js', 'engine/particles.js', 'engine/audio.js', 'ui/thumbs.js',
              'game/physics.js', 'game/rigs.js', 'game/fauna.js', 'game/mannequin.js',
              'game/area_intro.js', 'game/arena.js'].map(function (f) { return 'static/js/' + f; });

// what a round tells the rigs about, world by world (the kinds the plugins
// hand to Rigs.notify)
var EVENTS = ['flag_take', 'capture', 'flag_drop', 'flag_return', 'shot', 'boom', 'blast', 'overtime',
              'sudden_death', 'round_start', 'round_end', 'wave_start', 'wave_clear', 'lure', 'tank',
              'twist_warn', 'twist_on', 'twist_off', 'twist', 'kill', 'found', 'taunt', 'finish',
              'checkpoint', 'bonk', 'deposit', 'dig', 'loot', 'idol', 'depot', 'goal'];

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  var out = arg('out', process.cwd());
  fs.mkdirSync(out, { recursive: true });
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
           '--ignore-gpu-blocklist']
  });
  var W = job.width || 960, H = job.height || 540;
  var page = await (await browser.newContext({ viewport: { width: W, height: H } })).newPage();
  var errors = [];
  page.on('pageerror', function (err) { errors.push(err.message); });
  page.on('console', function (msg) { if (msg.type() === 'error') errors.push(msg.text()); });
  await page.setContent('<html><body style="margin:0;background:#000"><canvas id="c" width="' + W +
                        '" height="' + H + '" style="width:' + W + 'px;height:' + H +
                        'px;display:block"></canvas><div id="game-root"><div class="hud" ' +
                        'style="position:fixed;inset:0"></div></div></body></html>');
  var scripts = BEFORE.concat(job.scripts || []);
  if (job.thumb_script && scripts.indexOf(job.thumb_script) < 0) scripts.push(job.thumb_script);
  if (job.own && scripts.indexOf(job.own) < 0) scripts.push(job.own);
  for (var i = 0; i < scripts.length; i++) {
    var file = path.join(ROOT, scripts[i]);
    if (!fs.existsSync(file)) { errors.push('missing script ' + scripts[i]); continue; }
    try { await page.addScriptTag({ path: file }); } catch (e) { errors.push(scripts[i] + ': ' + e.message); }
  }
  var report = { load_errors: errors.slice(), files: [] };
  errors.length = 0;

  await page.evaluate(function (args) {
    var map = args[0], state = args[1];
    window.__cells0 = Object.keys(Textures.slots).length;
    var r = new Renderer(document.getElementById('c'), { antialias: true });
    window.__cells0 = Object.keys(Textures.slots).length;     // what every page paints up front
    r.far = Math.max(1400, map.fog || 0);
    r.setSky(map.sky);
    r.setAmbient(map.ambient);
    var parts = map.parts.slice();
    var dyn = (map.markers || {}).dynamic || {};
    Object.keys(dyn).forEach(function (k) { if (dyn[k].on) parts = parts.concat(dyn[k].parts); });
    window.__unpainted = {};
    parts.forEach(function (p) {
      if (p.dec && !Textures.decal(p.dec)) window.__unpainted[p.dec] = 1;
    });
    r.buildStatic(parts);
    window.__r = r;
    window.__map = map;
    var st = state || {};
    var centre = (map.markers || {}).centre || [0, 0, 0];
    window.__ctx = {
      critters: [],
      players: function () { return st.players || []; },
      flagSpots: function () { return st.flags || []; },
      viewer: function () { return st.viewer || null; },
      round: function () { return st.round || {}; },
      zombies: function () { return st.zombies || []; },
      wave: function () {
        return st.wave || { wave: 3, phase: 'active', left: 0, zleft: 20, alive: 12, lure: false, tank: false };
      },
      twist: function () { return st.twist || {}; },
      sound: function () {}, centre: centre, map: map
    };
    window.__rigs = window.Rigs ? Rigs.build(map, window.__ctx) : [];
  }, [job.map, job.rig_state || {}]);

  if (job.mode === 'check') {
    var found = await page.evaluate(function (args) {
      var job = args[0], EVENTS = args[1];
      var r = window.__r, ctx = window.__ctx, rigs = window.__rigs;
      var res = { missing_kinds: [], dead: [], rig_parts_max: 0, rig_ms: 0, scene: false, scene_errors: [],
                  scene_ms: 0, scene_cues: 0, thumb: false, thumb_errors: [], cells: 0,
                  unpainted: Object.keys(window.__unpainted) };
      (job.kinds || []).forEach(function (k) { if (!Rigs.has(k)) res.missing_kinds.push(k); });
      // somebody to look at, run from and follow
      var c = ctx.centre, T = Date.now() / 1000;
      var crowd = [];
      for (var i = 0; i < 8; i++) {
        crowd.push({ id: i + 1, pid: i + 1, name: 'p' + i, team: i % 2 ? 'red' : 'blue', alive: true, health: 100,
                     yaw: i, pitch: 0, pos: [c[0], 5, c[2]], vel: [0, 0, 0] });
      }
      if (!ctx.players().length) ctx.players = function () { return crowd; };
      ctx.viewer = function () { return { eye: ctx._eye || [c[0], 8, c[2]], dir: [0, 0, 1] }; };
      var frames = 0, spent = 0;
      (job.looks || []).forEach(function (look, v) {
        r.setCameraMatrix(look[0], look[1], look[2] || 60);
        ctx._eye = look[0];
        for (var f = 0; f < 75; f++) {
          var now = T + v * 3 + f / 25;
          Rigs.clock = function () { return now; };
          crowd.forEach(function (p, i) {
            var a = now * 0.6 + i * 0.8, d = 14 + i * 9;
            p.pos = [look[1][0] + Math.sin(a) * d, look[1][1], look[1][2] + Math.cos(a) * d];
            p.yaw = a + Math.PI / 2;
          });
          if (f % 3 === 1) {
            var kind = EVENTS[(f / 3 | 0) % EVENTS.length];
            Rigs.notify(rigs, kind, { kind: kind, from: crowd[f % 8].pos, pos: crowd[f % 8].pos, p: crowd[f % 8].pos,
                                      team: 'red', by: 1, x: crowd[f % 8].pos[0], z: crowd[f % 8].pos[2] }, ctx);
          }
          r.beginFrame(0.04);
          var began = performance.now();
          var n = Rigs.draw(rigs, r, 0.04, look[0], ctx, 900);
          spent += performance.now() - began;
          frames++;
          if (n > res.rig_parts_max) res.rig_parts_max = n;
        }
        r.render();
      });
      res.rig_ms = frames ? +(spent / frames).toFixed(2) : 0;
      rigs.forEach(function (rig) {
        if (rig.dead && res.dead.indexOf(rig.spec.kind) < 0) res.dead.push(rig.spec.kind);
      });
      // the arrival scene, end to end
      res.scene = !!(window.AreaIntro && AreaIntro.has(job.scene));
      if (res.scene) {
        var canvas = document.createElement('canvas');
        canvas.width = 1280; canvas.height = 720;
        var t0 = performance.now(), steps = 0;
        for (var t = 0; t <= AreaIntro.DURATION + 0.01; t += 0.1) {
          try { AreaIntro.still(canvas, job.scene, t, job.info, 7); steps++; } catch (e) {
            res.scene_errors.push('at ' + t.toFixed(1) + ' s: ' + e.message);
            break;
          }
        }
        res.scene_ms = +((performance.now() - t0) / Math.max(1, steps)).toFixed(1);
        var scene = AreaIntro.scene ? AreaIntro.scene(job.scene) : null;
        res.scene_cues = scene && scene.cues ? scene.cues.length : -1;
      }
      res.cells = Object.keys(Textures.slots).length - window.__cells0;
      // the picture
      try {
        res.thumb = !!(window.Thumbs && (!Thumbs.hasWorld || Thumbs.hasWorld(job.thumb)));
        var pic = document.createElement('canvas');
        pic.width = 640; pic.height = 360;
        document.body.appendChild(pic);
        Thumbs.renderWorld(pic, job.thumb, null);
        var small = document.createElement('canvas');
        small.width = 32; small.height = 18;
        small.getContext('2d').drawImage(pic, 0, 0, 32, 18);
        var px = small.getContext('2d').getImageData(0, 0, 32, 18).data, lo = 255, hi = 0;
        for (var q = 0; q < px.length; q += 4) { lo = Math.min(lo, px[q + 1]); hi = Math.max(hi, px[q + 1]); }
        if (hi - lo < 12) res.thumb_errors.push('the picture is blank');
      } catch (e2) { res.thumb_errors.push(e2.message); }
      return res;
    }, [job, EVENTS]);
    Object.keys(found).forEach(function (k) { report[k] = found[k]; });
    report.rig_errors = errors.filter(function (e) { return report.scene_errors.indexOf(e) < 0; });
  } else {
    var prefix = job.prefix || 'map';
    var save = function (name, data) {
      if (!data) { errors.push('nothing drawn for ' + name); return; }
      var file = path.join(out, prefix + '_' + name + '.png');
      fs.writeFileSync(file, Buffer.from(data.split(',')[1], 'base64'));
      report.files.push(file);
    };
    var views = job.views || [];
    for (var v = 0; v < views.length; v++) {
      save(views[v][0], await page.evaluate(function (view) {
        var r = window.__r, eye = view[1], T = 1000 + (Date.now() % 1000) / 1000;
        r.resize();
        // a few seconds of the rigs' lives up to the moment
        for (var i = 90; i >= 0; i--) {
          var now = T - i / 30;
          Rigs.clock = function () { return now; };
          r.beginFrame(1 / 30);
          Rigs.draw(window.__rigs, r, 1 / 30, eye, window.__ctx, 3000);
        }
        r.setCameraMatrix(eye, view[2], view[3] || 60);
        r.render();
        return document.getElementById('c').toDataURL('image/png');
      }, views[v]));
    }
    for (var k = 0; k < (job.intro_times || []).length; k++) {
      save('intro' + job.intro_times[k], await page.evaluate(function (spec) {
        var c = document.createElement('canvas');
        c.width = 1280; c.height = 720;
        if (!AreaIntro.still(c, spec[0], spec[1], spec[2], 7)) return '';
        return c.toDataURL('image/png');
      }, [job.scene, job.intro_times[k], job.info]));
    }
    if (job.picture) {
      save('thumb', await page.evaluate(function (kind) {
        var c = document.createElement('canvas');
        c.width = 960; c.height = 540;
        document.body.appendChild(c);
        Thumbs.renderWorld(c, kind, null);
        return c.toDataURL('image/png');
      }, job.thumb));
    }
    report.errors = errors.slice(0, 20);
  }
  await browser.close();
  console.log(JSON.stringify(report));
})().catch(function (err) { console.error(err); process.exit(1); });
