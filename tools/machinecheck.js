#!/usr/bin/env node
/* Sky Sprint's machines, the browser's copy held against the server's.

   Loads the client's own scripts headless -- its physics, the world's plugin,
   static/js/worlds/sky_machines.js and the course's own -- builds a course's
   machines from the same numbers, and answers what app/game/worlds/
   sky_machines.py was asked:

     poses     where every solid body is at a moment, and its boxes
     touches   what a machine does to a body, touch after touch
     rides     a person's body put down on a solid and left there: does it
               still stand on it some seconds later, sixty frames a second?
     flights   a person's run along a leg, key for key: does it end in the
               same place?

     node tools/machinecheck.js payload.json > result.json

   tools/eventtests.py ("client") is the caller. */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var ROOT = path.resolve(__dirname, '..');
var data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
var problems = [], clock = 0, factory = null;
var sandbox = { Math: Math, Date: Date, performance: { now: function () { return clock * 1000; } }, setTimeout: function () {},
                console: { log: function () {}, warn: function (a) { problems.push(String(a)); },
                           error: function (a, b) { problems.push(String(a) + ' ' + String(b)); } },
                Arena: { register: function (id, make) { factory = make; }, fmt: String },
                document: { querySelector: function () { return null; }, body: { appendChild: function () {} },
                            createElement: function () { return { style: {} }; } } };
sandbox.window = sandbox;
vm.createContext(sandbox);
function load(file) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, file), 'utf8'), sandbox, { filename: file });
}
load('static/js/game/physics.js');
load('static/js/game/rigs.js');
load('static/js/worlds/sky_machines.js');
load('static/js/worlds/sky_sprint.js');
(data.scripts || []).forEach(load);

var SM = sandbox.SkyMachines, Physics = sandbox.Physics;
var GRAVITY = 62, JUMP = 34, WALK = 22, DT = 1 / 120;
var course = new SM.Machinery(data.extra);

function clocks(t, rates) { return { hazard: t, hammer: t, laser: t, beat: t, rates: rates || [1, 1, 1] }; }

// ------------------------------------------------------------------- poses
var poses = data.poses.map(function (q) {
  var m = course.byId[q.id];
  m.mix = q.mix;
  m.twisted = q.mix > 0;
  var out = [];
  for (var k = 0; k < m.bodies; k++) out.push(SM.pose(m, k, q.t));
  var boxes = SM.solids(m, q.t).map(function (b) { return [b[0], b[1], b[3]]; });
  m.mix = 0;
  m.twisted = false;
  return { poses: out, boxes: boxes };
});

// ----------------------------------------------------------------- touches
var touches = data.touches.map(function (run) {
  var m = course.byId[run.id], body = SM.makeBody();
  if (m.def.state && run.state) m.def.state(m, run.state, {});
  return run.steps.map(function (q) {
    body.pos = q.pos.slice();
    body.vy = q.vy;
    body.airborne = q.air;
    body.speed = q.speed;
    body.wish = q.wish;
    body.look = q.look;
    body.pitch = q.pitch;
    body.letgo = q.letgo;
    return m.def.touch ? m.def.touch(m, body, q.t, q.dt) || null : null;
  });
});

// ------------------------------------------------ a person's body, stepped
var quiet = { pushRaw: function () {}, push: function () {}, queueTag: function () {} };
/* The world's own plugin with a body in its hands: a client and an arena as
   far as it asks anything of them, the race under way, and a clock it is told
   the time by twenty times a second, as the server does. */
function Game(start, t, whole) {
  var self = this, nothing = function () {};
  this.told = [];
  this.frames = 0;
  this.t = t;
  this.sent = -1;
  this.physics = new Physics({ parts: data.parts, kill_y: -999 });
  this.local = { pos: start.slice(), vel: [0, 0, 0], grounded: true, yaw: 0, pitch: 0, alive: true };
  var client = { local: this.local, keys: {}, physics: this.physics, constants: { walk: WALK }, players: {}, myId: 1, myTeam: 'red',
                 net: { ping: 0 }, audio: { play: nothing }, hud: { toast: nothing } };
  this.said = [];
  this.chip = '';
  var arena = { client: client, me: {}, phase: 'active', dynamic: {}, dynOn: {}, side: nothing,
                setRole: function (html) { self.chip = html; }, banner: function (head, sub) { self.said.push([head, sub]); },
                flashScreen: nothing, teamName: String,
                send: function (kind, extra) { self.told.push([kind, extra || {}]); } };
  this.client = client;
  this.plugin = factory(arena);
  // (the machines, and what else carries a body: nothing that knocks it about)
  var extra = { machines: data.extra.machines, belts: data.extra.belts || [], twist: '' };
  if (whole) {
    // (or the whole course, to be looked at)
    extra = {};
    Object.keys(data.extra).forEach(function (k) { extra[k] = data.extra[k]; });
    extra.rigs = (extra.rigs || []).filter(function (r) { return r.kind === 'ss_machines'; });
  }
  this.plugin.onMap({ markers: { extra: extra, points: {} } });
  this.plugin.onState({ ss: { m: data.states || {} } });
  this.snapshot();
}
Game.prototype.snapshot = function () {
  this.sent = clock;
  this.plugin.onSnapshot({ ax: { ht: this.t, hc: this.t, lc: this.t, bt: this.t, rate: [1, 1, 1, 1] } });
};
/* Client.step (static/js/game/client.js), with the plugin asked what it is
   asked there: ``want`` is the way to lean and how hard. */
Game.prototype.step = function (want, jump, look, pitch, letgo) {
  var local = this.local, plugin = this.plugin, keys = this.client.keys, dt = DT;
  clock += dt;
  this.t += dt;
  if (clock - this.sent >= 0.05) this.snapshot();
  var free = plugin.moveScale() < 1e-6, size = Math.hypot(want[0], want[1]);
  keys.forward = !free && size > 1e-3;
  keys.jump = !!(free ? letgo : jump);
  local.yaw = free || !keys.forward ? look : Math.atan2(want[0], want[1]);
  local.pitch = pitch;
  var speed = WALK * plugin.moveScale(), accel = local.grounded ? 90 : 26;
  var ease = speed > 1e-6 ? Math.min(1, accel * dt / speed) : 1;
  local.vel[0] += (want[0] * speed - local.vel[0]) * ease;
  local.vel[2] += (want[1] * speed - local.vel[2]) * ease;
  if (size < 1e-3 && local.grounded) {
    var rub = Math.max(0, 1 - 12 * dt);
    local.vel[0] *= rub;
    local.vel[2] *= rub;
  }
  if (jump && local.grounded) { local.vel[1] = JUMP * plugin.jumpScale(); local.grounded = false; }
  local.vel[1] = Math.max(-140, local.vel[1] - GRAVITY * plugin.gravityScale() * dt);
  // (a screen faster than the steps are: two frames drawn between two of them)
  if (++this.frames % 3 === 0) {
    this.plugin.draw(quiet, dt / 3, clock);
    this.plugin.draw(quiet, dt / 3, clock);
  }
  var before = this.told.length, result = this.physics.move(local, dt);
  plugin.afterStep(local, result, dt);
  local.grounded = result.grounded;
  // sent back, or knocked flying: that is the end of a run
  return !this.told.slice(before).some(function (msg) { return msg[1].b || msg[1].h; });
};

// ------------------------------------------------------------------- rides
var rides = data.rides.map(function (q) {
  var m = course.byId[q.id], at = SM.pose(m, q.k, q.t), o = SM.turned(q.off[0], q.off[1], at[3]);
  var game = new Game([at[0] + o[0], at[1], at[2] + o[1]], q.t);
  var frames = Math.round(q.seconds / DT), worst = 0, off = 0, local = game.local;
  for (var f = 0; f < frames; f++) {
    game.step([0, 0], false, 0, 0, false);
    var now = SM.pose(m, q.k, game.t), back = SM.turned(local.pos[0] - now[0], local.pos[2] - now[2], -now[3]);
    worst = Math.max(worst, Math.hypot(back[0] - q.off[0], back[1] - q.off[1]), Math.abs(local.pos[1] - now[1]));
    if (!local.grounded) off++;
  }
  return { worst: worst, off: off, frames: frames };
});

// ----------------------------------------------------------------- flights
var flights = data.flights.map(function (q) {
  var game = new Game(q.start, q.t);
  for (var f = 0; f < q.keys.length; f++) {
    var k = q.keys[f];
    if (!game.step([k[0], k[1]], k[2], k[3], k[4], k[5])) break;
  }
  return { at: game.local.pos.slice(), told: game.told.slice(0, 40) };
});

// ------------------------------------------------------------- the twist, seen
/* The course's twist as somebody in the race has it: the warning, the banner,
   the chip and the bar -- and everything the machines draw, before it, in it and
   after it. */
var kind = data.extra.twist || '', looks = 0;
var renderer = { pushRaw: function () { looks++; }, push: function () { looks++; }, queueTag: function () {} };
var game = new Game(data.start || [0, 0, 0], 60, true), tell = game.plugin.messages.ssx, shown = {};
function watch(seconds) {
  for (var f = 0; f < seconds * 6; f++) {
    // (standing off to one side: it is only watched)
    for (var j = 0; j < 20; j++) { clock += DT; game.t += DT; }
    game.snapshot();
    game.plugin.draw(renderer, 1 / 6, clock);
  }
}
watch(12);
tell({ k: 'twist_warn', twist: kind, 'in': 3 });
shown.warn = game.said.slice(-1)[0];
tell({ k: 'twist', twist: kind, on: true, 'for': 12 });
shown.on = game.said.slice(-1)[0];
game.plugin.onState({ ss: { twist: kind, on: true, left: 9 } });
shown.chip = game.chip;
shown.bars = (game.plugin.hud({}).bars || []).map(function (b) { return b.label; });
shown.scales = [game.plugin.moveScale(), game.plugin.jumpScale(), game.plugin.gravityScale()];
watch(12);
tell({ k: 'twist', twist: kind, on: false });
shown.after = game.plugin.moveScale();
watch(4);
shown.drawn = looks;

process.stdout.write(JSON.stringify({ poses: poses, touches: touches, rides: rides, flights: flights, problems: problems, shown: shown,
                                      kinds: Object.keys(SM.KINDS) }));
