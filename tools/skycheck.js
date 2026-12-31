#!/usr/bin/env node
/* The browser half of tools/skycheck.py: a Sky Sprint course's own machines
   (static/js/worlds/sky_sprint/<course>.js, SkySprint.machine) as a person's
   browser runs them, without a browser.

     node tools/skycheck.js --job job.json

   It loads the client's own physics, the plugin and the course's script, and:

     parity  works the machines' formulas out for the moments and the bodies
             the job lists, for skycheck.py to hold against the Python's;
     stand   puts a person on every moving deck and leaves them there for a
             whole cycle, at 30, 60 and 144 frames a second and with the
             server's clocks arriving late and uneven: how far they slide,
             whether they ever lose the deck;
     legs    has a person run each leg the machines have a part in, set off at
             moments all round the cycle: how many of them come off;
     draw    draws every machine through a cycle: what throws, how many parts.

   The report is one line of JSON.  ``--pictures dir`` instead opens Chromium
   and takes the job's views of the course with all its machinery on it. */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var ROOT = path.resolve(__dirname, '..');

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}

var SPEED = 22, GRAVITY = 62, JUMP = 34, STEP = 1 / 120;

// ============================================================ the stand-ins
function world(job) {
  var clock = { t: 1000 }, errors = [];
  var element = function () {
    return { style: {}, classList: { add: function () {}, remove: function () {}, toggle: function () {} }, appendChild: function () {} };
  };
  var sandbox = {
    Math: Math, JSON: JSON, Date: Date, parseInt: parseInt, parseFloat: parseFloat, isNaN: isNaN,
    performance: { now: function () { return clock.t * 1000; } },
    document: { querySelector: element, getElementById: element, createElement: element, body: element(),
                documentElement: { getAttribute: function () { return ''; }, style: { setProperty: function () {} } } },
    setTimeout: function () {}, clearTimeout: function () {},
    console: { error: function () { errors.push(Array.prototype.map.call(arguments, String).join(' ')); }, log: function () {} }
  };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  job.scripts.forEach(function (file) {
    vm.runInContext(fs.readFileSync(path.join(ROOT, file), 'utf8'), sandbox, { filename: file });
  });
  return { window: sandbox, clock: clock, errors: errors };
}

/* A person at the screen: client.js's own step, on the client's own physics,
   with the plugin's part after it, its frames, and the server's word on the
   clocks as it would arrive. */
function Person(w, map, opts) {
  this.w = w;
  this.map = map;
  this.opts = opts || {};
  var self = this, quiet = function () {};
  this.sent = [];
  this.local = { pos: [0, 0, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, grounded: true, alive: true, size: null };
  this.drawn = 0;
  this.client = {
    myId: 1, myTeam: 'red', players: {}, keys: {}, map: map, thirdPerson: false, constants: { walk: SPEED },
    net: { ping: this.opts.ping === undefined ? 60 : this.opts.ping }, local: this.local, particles: null,
    audio: { play: quiet }, hud: { toast: quiet, setPrompt: quiet }, physics: new w.window.Physics(map, {})
  };
  var dynamic = (map.markers || {}).dynamic || {}, on = {}, boxes = [];
  Object.keys(dynamic).forEach(function (key) {
    on[key] = !!dynamic[key].on && dynamic[key].group !== 'gate';
    if (on[key]) boxes = boxes.concat(dynamic[key].boxes || []);
  });
  this.client.physics.setDynamic(boxes);
  this.arena = { client: this.client, me: {}, phase: 'active', dynamic: dynamic, dynOn: on, side: quiet, banner: quiet, setRole: quiet,
                 flashScreen: quiet, teamName: String, send: function (kind, data) { self.sent.push([kind, data || {}]); } };
  this.plugin = w.window.SkySprint.plugin(this.arena);
  this.plugin.onMap(map);
  this.server = 0;            // the race's clocks (all four alike)
  this.heard = -9;
  this.rest = 0;
  this.noise = 1;
  this.renderer = { pushRaw: function () { self.drawn++; }, push: quiet, queueTag: quiet, dropTag: quiet };
}
Person.prototype.start = function (pos, t, yaw) {
  this.local.pos[0] = pos[0]; this.local.pos[1] = pos[1]; this.local.pos[2] = pos[2];
  this.local.vel = [0, 0, 0];
  this.local.grounded = true;
  this.local.yaw = yaw || 0;
  this.server = t;
  this.sent = [];
  this.client.keys = {};
  this.w.clock.t += 5;
  this.plugin.onArea();
  this.hear(true);
  this.plugin.draw(this.renderer, 0, this.w.clock.t);
};
Person.prototype.hear = function (sure) {
  // (late by half the ping, and not always by the same)
  this.noise = (this.noise * 16807) % 2147483647;
  var late = sure ? 0 : ((this.client.net.ping / 2000) + (this.noise / 2147483647) * (this.opts.uneven === undefined ? 0.02 : this.opts.uneven));
  var t = this.server - late;
  this.plugin.onSnapshot({ ax: { ht: t, hc: t, lc: t, bt: t, rate: [1, 1, 1, 1], pr: {}, own: this.states || [] } });
  this.heard = this.w.clock.t;
};
Person.prototype.step = function (dt) {
  var local = this.local, keys = this.client.keys, plugin = this.plugin;
  var speed = SPEED * plugin.moveScale();
  var fwd = keys.forward ? 1 : 0;
  var wx = Math.sin(local.yaw) * fwd, wz = Math.cos(local.yaw) * fwd;
  var accel = local.grounded ? 90 : 26;
  local.vel[0] += (wx * speed - local.vel[0]) * Math.min(1, accel * dt / Math.max(0.01, speed));
  local.vel[2] += (wz * speed - local.vel[2]) * Math.min(1, accel * dt / Math.max(0.01, speed));
  if (!fwd && local.grounded) {
    var friction = Math.max(0, 1 - 12 * dt);
    local.vel[0] *= friction; local.vel[2] *= friction;
  }
  if (keys.jump && local.grounded) { local.vel[1] = JUMP * plugin.jumpScale(); local.grounded = false; }
  local.vel[1] = Math.max(-140, local.vel[1] - GRAVITY * plugin.gravityScale() * dt);
  var result = this.client.physics.move(local, dt);
  plugin.afterStep(local, result, dt);
  local.grounded = result.grounded;
};
/* A frame: as many steps as have come due, then the picture. */
Person.prototype.frame = function (dt, each) {
  this.w.clock.t += dt;
  this.server += dt;
  if (this.w.clock.t - this.heard >= 0.05) this.hear();
  this.rest += dt;
  var n = 0;
  while (this.rest >= STEP && n < 8) {
    this.step(STEP);
    this.rest -= STEP;
    n++;
    if (each) each();
  }
  this.plugin.draw(this.renderer, dt, this.w.clock.t);
};

// ================================================================ the checks
function parity(w, job) {
  return job.samples.map(function (sample) {
    var k = w.window.SkySprint.machines[sample.kind], s = sample.spec;
    if (!k) return { missing: true };
    return {
      clock: k.clock || 'hammer',
      has: { boxes: !!k.boxes, touch: !!k.touch, ride: !!k.ride },
      moments: sample.moments.map(function (m) {
        var view = { twist: m.twist, time: 0, clocks: m.clocks, rates: { hazard: 1, hammer: 1, laser: 1, beat: 1 },
                     clock: function (name) { return m.clocks[name || 'hammer']; },
                     state: function (of) { var v = m.states[of.id]; return v === undefined ? null : v; }, players: function () { return []; } };
        var out = { boxes: k.boxes ? k.boxes(s, m.t, view) : [], touches: [], rides: [] };
        if (k.touch) {
          m.bodies.forEach(function (b) {
            var fx = k.touch(s, m.t, { p: b.p.slice(), v: b.v.slice(), ground: b.ground, on: b.on, want: b.want.slice(), use: !!b.use }, view);
            out.touches.push(fx || null);
          });
        }
        if (k.ride) {
          (m.rides || []).forEach(function (r) { out.rides.push(k.ride(s, r.r, r.age, m.t, view)); });
        }
        return out;
      })
    };
  });
}

/* Standing on each deck for a whole cycle. */
function stand(w, job) {
  var out = [];
  job.stand.forEach(function (spec) {
    var k = w.window.SkySprint.machines[spec.kind];
    if (!k || !k.boxes) return;
    [30, 60, 144].forEach(function (fps, f) {
      var person = new Person(w, job.map, { ping: [120, 60, 20][f], uneven: [0.04, 0.02, 0.01][f] });
      for (var n = 0; n < Math.min(spec.n, 6); n++) {
        var t0 = spec.starts[n], find = function () {
          var cars = person.plugin.shopNow(spec.id);
          return cars && cars[n];
        };
        person.start([0, -900, 0], t0);
        var car = find();
        if (!car) continue;
        person.start([(car[0][0] + car[1][0]) / 2, car[1][1], (car[0][2] + car[1][2]) / 2], t0);
        var slid = 0, gap = 0, lost = 0, rough = 0, seen = 0, ended = '', last = null, lastStep = null;
        var each = function () {
          if (ended) return;
          var c = find(), p = person.local.pos;
          if (!c) { ended = 'it went'; return; }
          var at = [p[0] - (c[0][0] + c[1][0]) / 2, p[1] - c[1][1], p[2] - (c[0][2] + c[1][2]) / 2];
          if (last && Math.hypot(c[0][0] - last[0], c[1][1] - last[1], c[0][2] - last[2]) > 1.6) { ended = 'it came round'; return; }
          last = [c[0][0], c[1][1], c[0][2]];
          seen++;
          slid = Math.max(slid, Math.hypot(at[0], at[2]));
          gap = Math.max(gap, Math.abs(at[1]));
          if (!person.local.grounded) lost++;
          if (lastStep) rough = Math.max(rough, Math.hypot(at[0] - lastStep[0], at[1] - lastStep[1], at[2] - lastStep[2]));
          lastStep = at;
          if (slid > 3 || gap > 3) ended = 'fell off, at ' + p.map(function (v) { return v.toFixed(1); }).join(',');
        };
        var frames = Math.ceil(Math.min(spec.cycle, 45) * fps);
        for (var i = 0; i < frames && !ended; i++) person.frame(1 / fps, each);
        out.push({ id: spec.id, n: n, fps: fps, slid: +slid.toFixed(4), gap: +gap.toFixed(4), rough: +rough.toFixed(4), lost: lost, steps: seen, ended: ended,
                   squashed: person.sent.some(function (m) { return m[0] === 'squash'; }) });
      }
    });
  });
  return out;
}

/* Would one of the course's machines catch them where they are, and not if
   they jumped now?  (Shop.dodge: what anybody does who sees it coming.) */
Person.prototype.dodge = function () {
  var local = this.local, w = this.w, person = this, caught = false, clear = true;
  if (!local.grounded) return false;
  ((this.map.markers.extra || {}).machines || []).forEach(function (s) {
    var k = w.window.SkySprint.machines[s.kind];
    if (!k || !k.touch || s.tw) return;
    var view = { twist: '', clock: function () { return person.server; }, state: function () { return null; }, players: function () { return []; } };
    [0.07, 0.14, 0.21, 0.28].forEach(function (tau) {
      var p = [local.pos[0] + local.vel[0] * tau, local.pos[1], local.pos[2] + local.vel[2] * tau];
      var fx = k.touch(s, person.server + tau, { p: p, v: [local.vel[0], 0, local.vel[2]], ground: true, on: null, want: [0, 0], use: false }, view);
      if (fx && (fx.knock || fx.back)) caught = true;
      p = [p[0], p[1] + JUMP * tau - GRAVITY / 2 * tau * tau, p[2]];
      fx = k.touch(s, person.server + tau, { p: p, v: [local.vel[0], JUMP - GRAVITY * tau, local.vel[2]], ground: false, on: null, want: [0, 0], use: false }, view);
      if (fx && (fx.knock || fx.back)) clear = false;
    });
  });
  return caught && clear;
};

/* Running the legs, set off at every moment: with no thought at all, and --
   those that were caught that way -- jumping what they see coming. */
function legs(w, job) {
  var person = new Person(w, job.map, { ping: 40, uneven: 0.01 });
  return job.legs.map(function (leg) {
    var plain = run(leg, false), hop = null;
    if (plain.why.knock || plain.why.back) hop = run(leg, true);
    return { i: leg.i, tries: plain.tries, good: plain.good, why: plain.why, hopping: hop ? hop.good : null, pulled: plain.pulled };
  });
  function run(leg, hops) {
    var good = 0, tries = 0, why = {}, pulled = leg.use ? false : undefined;
    var tell = function (text) { why[text] = (why[text] || 0) + 1; };
    leg.moments.forEach(function (m) {
      tries++;
      // stood still a while where the leg begins (a little back from the edge,
      // for the run up), then off
      var on = leg.from.on, local = person.local;
      person.states = m.states || [];
      person.start([0, -900, 0], m.t - 0.4);
      var car = on !== null ? (person.plugin.shopNow(on) || [])[m.car] : null;
      if (on !== null && !car) { tries--; return; }
      var spot = on === null ? leg.from.p : [(car[0][0] + car[1][0]) / 2 + leg.from.off[0], car[1][1], (car[0][2] + car[1][2]) / 2 + leg.from.off[1]];
      person.start(spot, m.t - 0.4);
      var hit = false, done = false, age = 0, jumped = false, target = leg.to.p, moving = leg.to.on, taken = !leg.via;
      var goal = function () {
        if (!taken) return leg.via;
        if (moving === null) return target;
        // as you would: for where the nearest of them is about to be
        var cars = person.plugin.shopNow(moving) || [], best = null, bd = 1e9, eta = local.grounded ? 0.5 : 0.45;
        var soon = person.plugin.shopNow(moving, eta) || cars;
        (leg.to.car === null ? cars.map(function (_, i) { return i; }) : [leg.to.car]).forEach(function (i) {
          var c = soon[i];
          if (!c || (on === moving && i === m.car)) return;
          var q = [(c[0][0] + c[1][0]) / 2 + leg.to.off[0], c[1][1], (c[0][2] + c[1][2]) / 2 + leg.to.off[1]];
          var d = Math.hypot(q[0] - local.pos[0], q[2] - local.pos[2]) + Math.abs(q[1] - local.pos[1]);
          if (d < bd) { bd = d; best = q; }
        });
        return best || local.pos;
      };
      var phase = 'wait', off = 0.4 + (m.wait || 0), hand = !leg.use;
      for (var i = 0; i < 60 * (leg.limit + (m.wait || 0)) && !hit && !done; i++) {
        age += 1 / 60;
        var keys = person.client.keys = {}, g = goal();
        if (!hand && age >= 0.4) { hand = true; person.plugin.useDown(); }
        if (phase === 'wait' && age >= off) phase = 'go';
        if (phase === 'go') {
          var dx = g[0] - local.pos[0], dz = g[2] - local.pos[2], d = Math.hypot(dx, dz);
          local.yaw = Math.atan2(dx, dz);
          keys.forward = d > (local.grounded ? 0.8 : 0.5 + Math.hypot(local.vel[0], local.vel[2]) * 0.12);
          if (leg.jump && !jumped && local.grounded && age >= off + (leg.run || 0)) { keys.jump = true; jumped = true; }
        }
        if (hops && person.dodge()) keys.jump = true;
        person.frame(1 / 60);
        person.sent.forEach(function (msg) {
          if (msg[0] === 'own' && (msg[1].e === 'ride' || msg[1].e === 'to')) taken = true;
          if (msg[0] === 'own' && msg[1].e === 'fire') {
            // (as the server has it: everybody's from the next snapshot on)
            pulled = true;
            person.states = person.states.filter(function (row) { return row[0] !== msg[1].m; }).concat([[msg[1].m, msg[1].v === undefined ? person.server : msg[1].v]]);
          }
          if (msg[0] === 'squash' || (msg[0] === 'own' && (msg[1].e === 'back' || msg[1].e === 'knock'))) { hit = true; tell(msg[0] === 'own' ? msg[1].e : 'squash'); }
        });
        person.sent = [];
        if (local.pos[1] < leg.floor) { hit = true; tell('fell'); }
        if (phase === 'go' && taken && local.grounded && age > off + 0.2) {
          if (moving !== null) done = !!person.plugin.shopUnder() && person.plugin.shopUnder()[0] === moving && (leg.to.car === null || person.plugin.shopUnder()[1] === leg.to.car);
          else done = Math.hypot(local.pos[0] - target[0], local.pos[2] - target[2]) < 2.2 && Math.abs(local.pos[1] - target[1]) < 1.6;
        }
      }
      if (done && !hit) good++;
      else if (!hit) tell('never got there');
    });
    return { tries: tries, good: good, why: why, pulled: pulled };
  }
}

/* Every machine drawn through a cycle, from nearby. */
function draw(w, job) {
  var person = new Person(w, job.map, {}), out = { most: 0, each: {} };
  var c = (job.map.markers || {}).centre || [0, 0, 0];
  for (var i = 0; i < 60; i++) {
    var s = job.stand[i % Math.max(1, job.stand.length)];
    person.start(s ? [s.p[0] + 12, s.p[1] + 4, s.p[2] + 12] : [c[0], 60, c[2]], i * 0.71);
    person.states = i % 3 ? [] : job.stand.map(function (q) { return [q.id, i * 0.71 - (i % 7) * 0.5]; });
    person.hear(true);
    person.drawn = 0;
    person.plugin.draw(person.renderer, 1 / 60, w.clock.t);
    out.most = Math.max(out.most, person.drawn);
  }
  return out;
}

// ============================================================== the pictures
async function pictures(job, out) {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'], pw = null;
  for (var i = 0; i < tries.length && !pw; i++) { try { pw = require(tries[i]); } catch (e) { /* next */ } }
  if (!pw) throw new Error('playwright is not installed');
  fs.mkdirSync(out, { recursive: true });
  var browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  var W = 1280, H = 720, page = await (await browser.newContext({ viewport: { width: W, height: H } })).newPage();
  page.on('pageerror', function (err) { console.error('[page]', err.message); });
  page.on('console', function (msg) { if (msg.type() === 'error') console.error('[page]', msg.text()); });
  await page.setContent('<html><body style="margin:0"><canvas id="c" width="' + W + '" height="' + H + '"></canvas><div id="game-root"><div class="hud"></div></div></body></html>');
  for (var s = 0; s < job.pages.length; s++) await page.addScriptTag({ path: path.join(ROOT, job.pages[s]) });
  await page.evaluate(function (map) {
    var r = window.__r = new Renderer(document.getElementById('c'), { antialias: true });
    r.far = Math.max(1400, map.fog || 0);
    r.setSky(map.sky); r.setAmbient(map.ambient);
    var parts = map.parts.slice(), dyn = (map.markers || {}).dynamic || {};
    Object.keys(dyn).forEach(function (key) { if (dyn[key].on && dyn[key].group !== 'gate') parts = parts.concat(dyn[key].parts); });
    r.buildStatic(parts);
    window.__map = map;
  }, job.map);
  for (var v = 0; v < job.views.length; v++) {
    var data = await page.evaluate(function (view) {
      var r = window.__r, T = view.t;
      r.resize();
      for (var i = 30; i >= 0; i--) {
        var at = T - i / 30;
        Rigs.clock = function () { return 1000 + at; };
        r.beginFrame(1 / 30);
        AreaStills.sky_sprint(r, window.__map, { t: at, eye: view.eye, twist: view.twist, time: 1000 + at, players: view.players || [], dt: 0 });
      }
      r.setCameraMatrix(view.eye, view.at, view.fov || 60);
      r.render();
      return document.getElementById('c').toDataURL('image/png');
    }, job.views[v]);
    var file = path.join(out, job.views[v].name + '.png');
    fs.writeFileSync(file, Buffer.from(data.split(',')[1], 'base64'));
    console.log(file);
  }
  await browser.close();
}

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  if (arg('pictures')) { await pictures(job, arg('pictures')); return; }
  var w = world(job);
  var report = { parity: parity(w, job), stand: stand(w, job), legs: legs(w, job), draw: draw(w, job) };
  report.errors = w.errors.filter(function (e, i, all) { return all.indexOf(e) === i; }).slice(0, 20);
  process.stdout.write(JSON.stringify(report));
})().catch(function (err) { console.error(err); process.exit(1); });
