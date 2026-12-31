#!/usr/bin/env node
/* Ride check: the browser's half of what a Blackout Relay map may add.

   Loads the relay's own client scripts headless, with just enough of a game
   round them to run, and answers for tools/relaytests.py.  Given a map and
   its own script (group "client") it plays the map's scenery for a quarter of
   a minute -- a flag out and a flag home, people about, every moment on and
   off, somebody on every ride -- through the plugin itself, weather and all:

     stage    what threw, which is nothing; how much was drawn in a frame

   and with no script (group "rides", on a field of the tests' own):

     lines    where a rider's feet are at each of the times asked about, on
              every ride of the map, by the browser's sums -- the caller has
              the server's to compare them with;
     rides    the plugin taking a rider off a pad: where it had the body as it
              went, where it put it down, what it told the server;
     sky      the sky as the round goes on, what a moment tells the rigs, and
              that all of it is the map's own again when it is over.

     node tools/ridecheck.js payload.json > result.json

   payload.json: {"map": {area payload}, "shares": [0, 0.1, ... 1],
                  "scripts": ["static/js/worlds/blackout_relay/<map>.js"]} */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var ROOT = path.resolve(__dirname, '..');
var job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
var map = job.map;

// ------------------------------------------------- the game, near enough
var clock = 100000;                 // performance.now(), in milliseconds
function node() {
  var n = { style: { setProperty: function () {} }, children: [], className: '', innerHTML: '' };
  n.appendChild = function (c) { n.children.push(c); return c; };
  n.classList = { add: function () {}, remove: function () {}, toggle: function () {} };
  return n;
}
var body = node();
var thrown = [];
var win = { Math: Math, console: { log: function () {}, warn: function () {}, error: function () {
  thrown.push(Array.prototype.map.call(arguments, function (a) { return a && a.message ? a.message : String(a); }).join(' '));
} } };
win.window = win;
win.document = { documentElement: node(), body: body, getElementById: function () { return null; },
                 querySelector: function () { return null; }, createElement: node };
win.document.documentElement.getAttribute = function () { return null; };
win.performance = { now: function () { return clock; } };
win.Date = Date;
win.setTimeout = function () { return 0; };
win.clearTimeout = function () {};
win.Physics = function () {};
vm.createContext(win);
['static/js/game/rigs.js', 'static/js/game/fauna.js', 'static/js/game/mannequin.js',
 'static/js/worlds/blackout_relay_rigs.js', 'static/js/worlds/blackout_relay.js'].concat(job.scripts || [])
  .forEach(function (file) {
    vm.runInContext(fs.readFileSync(path.join(ROOT, file), 'utf8'), win, { filename: file });
  });

var handlers = {}, sent = [], heard = [], skies = [];
var client = {
  map: map, myId: 1, myTeam: 'red', players: {}, state: { time_left: 900 }, constants: {},
  local: { pos: [0, 0, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, alive: true, grounded: true, anim: 'idle' },
  audio: { play: function (name) { heard.push(name); } }, volumeAt: function () { return 1; },
  net: { on: function (k, fn) { (handlers[k] || (handlers[k] = [])).push(fn); },
         send: function (msg) { sent.push(msg); } },
  physics: { rayDistance: function () { return 160; } }, extras: { flags: {}, setFlags: function () {} },
  cameraPosition: function () { return { eye: client.local.pos.slice() }; }, rebuildStatic: function () {}
};
function tell(kind, msg) { (handlers[kind] || []).forEach(function (fn) { fn(msg); }); }
var renderer = {
  drawn: 0, pushRaw: function () { renderer.drawn++; },
  setSky: function (sky) { skies.push(sky); }, setAmbient: function (hex) { skies[skies.length - 1].ambient = hex; }
};
if (job.scripts) {
  process.stdout.write(JSON.stringify({ stage: stage() }));
  process.exit(0);
}

/* A quarter of a minute of the map, through the plugin. */
function stage() {
  // (a rig whose event hook throws is switched off without a word: ask them)
  var rigs = [], build = win.Rigs.build;
  win.Rigs.build = function (m, ctx) { rigs = build(m, ctx); return rigs; };
  var plugin = win.WorldPlugins.blackout_relay(client), most = 0, frames = 0;
  var c = map.markers.centre || [0, 0, 0], flags = map.markers, moments = map.markers.moments || [];
  var rides = map.markers.rides || [], people = {};
  plugin.bind(client.net);
  plugin.onMap(map, true);
  for (var i = 2; i < 10; i++) {
    people[i] = { id: i, alive: true, team: i % 2 ? 'red' : 'blue', pos: [c[0], 5, c[2]] };
  }
  client.players = people;
  var home = { red: flags.flag_red.p, blue: flags.flag_blue.p };
  for (var f = 0; f < 15 * 12; f++) {
    var t = f / 12, u = t / 15;
    Object.keys(people).forEach(function (id, k) {
      var a = t * 0.8 + k, d = 10 + k * 22;
      people[id].pos = [c[0] + Math.sin(a) * d, 4 + k, c[2] + Math.cos(a) * d];
    });
    client.local.pos = [c[0] + (u - 0.5) * 400, 8, c[2] + Math.sin(t) * 60];
    client.extras.flags = {
      red: { p: home.red, state: t > 4 && t < 9 ? 'carried' : 'home', carrier: 4 },
      blue: { p: t > 6 && t < 11 ? people[5].pos.slice() : home.blue, state: t > 6 && t < 11 ? 'dropped' : 'home' }
    };
    client.state = { time_left: Math.round((map.markers.round_seconds || 900) * (1 - u)),
                     overtime: t > 13, sudden_death: t > 14, own: {} };
    if (f % 12 === 5) {
      var m = moments[Math.floor(t / 4) % Math.max(1, moments.length)];
      if (m && Math.floor(t) % 4 === 0) {
        tell('evt', { k: 'moment', m: m.id, what: m.title, line: m.line, lasts: Math.min(3, m.lasts), n: 1 });
      } else if (m && Math.floor(t) % 4 === 3) {
        tell('evt', { k: 'moment_end', m: m.id });
      }
      ['flag_take', 'flag_drop', 'flag_return', 'flag_capture', 'lockdown', 'overtime', 'sudden_death'].forEach(function (k, n) {
        if (Math.floor(t) % 7 === n) tell('evt', { k: k, team: n % 2 ? 'red' : 'blue', by: 'x', pid: 3, on: true, p: people[3].pos });
      });
      plugin.notify('shot', { id: 3, from: people[3].pos });
      if (rides.length) tell('brride', { id: 3, r: Math.floor(t) % rides.length });
    }
    renderer.drawn = 0;
    clock += 1000 / 12;
    plugin.draw(renderer, 1 / 12, clock / 1000);
    most = Math.max(most, renderer.drawn);
    frames++;
  }
  rigs.forEach(function (rig) {
    var name = 'rig ' + rig.spec.kind;
    if (rig.dead && !thrown.some(function (line) { return line.indexOf(name + ':') === 0; })) {
      thrown.push(name + ': its event hook threw');
    }
  });
  return { thrown: thrown.slice(0, 12), most: most, frames: frames };
}

// a rig of the test's own, to say what the rigs are told
var told = { events: [], moment: [], shook: false };
win.Rigs.register('ridecheck', function () {
  return { radius: 1e6, at: [0, 0, 0],
           event: function (kind, msg) { told.events.push([kind, msg && (msg.m || msg.r)]); },
           draw: function (pen, t, ctx) {
             var on = ctx.moment('show');
             told.moment.push(on ? on.k : -1);
             if (on && ctx.sky) ctx.sky({ top: '#ff0000' }, 1);
             if (on) ctx.shake(0.5, 0.4);
             told.own = ctx.own();
           } };
});
map.markers.extra.rigs = (map.markers.extra.rigs || []).concat([{ kind: 'ridecheck', p: [0, 0, 0] }]);

var plugin = win.WorldPlugins.blackout_relay(client);
plugin.bind(client.net);
plugin.onMap(map, false);
function frame(ms) {
  clock += ms;
  plugin.draw(renderer, ms / 1000, clock / 1000);
}

// ---------------------------------------------------------------- the lines
var rides = map.markers.rides || [];
var out = { lines: rides.map(function (spec) {
  var line = win.RelayRides.make(spec);
  return { time: line.time, points: job.shares.map(function (s) { return line.at(s * line.time).p; }) };
}) };

// ------------------------------------------------------------ taking a rider
out.rides = rides.map(function (spec, i) {
  var line = win.RelayRides.make(spec), worst = 0, highest = -1e9;
  sent.length = 0;
  client.local.alive = true;
  client.local.pos = [spec.a[0] + 1.5, spec.a[1], spec.a[2] - 1.0];
  tell('brride', { id: 1, r: i });
  var from = clock;
  for (var k = 0; k < 2000 && !sent.length; k++) {
    clock += 1000 / 120;
    var before = client.local.pos.slice();
    client.local.grounded = true;
    plugin.afterStep(client.local, 1 / 120);
    highest = Math.max(highest, client.local.pos[1]);
    worst = Math.max(worst, Math.hypot(client.local.pos[0] - before[0], client.local.pos[1] - before[1],
                                       client.local.pos[2] - before[2]) * 120);
  }
  var down = client.local.pos.slice(), took = (clock - from) / 1000;
  clock += 50;
  plugin.afterStep(client.local, 1 / 120);
  return { time: line.time, took: took, down: down, sent: sent.slice(), fastest: worst, highest: highest,
           let_go: client.local.pos.join() === down.join() };
});
// somebody else's ride is not yours, and one that ends in a respawn is over
client.local.pos = [5, 0, 5];
if (rides.length) {
  tell('brride', { id: 2, r: 0 });
  plugin.afterStep(client.local, 1 / 120);
  out.not_mine = client.local.pos.join() === '5,0,5';
  tell('brride', { id: 1, r: 0 });
  tell('spawn', { p: [5, 0, 5] });
  client.local.pos = [5, 0, 5];
  clock += 60000;
  plugin.afterStep(client.local, 1 / 120);
  out.respawned = client.local.pos.join() === '5,0,5';
}

// ------------------------------------------------------------------ the sky
frame(300);
var at = function (left, extra) {
  client.state = { time_left: left };
  Object.keys(extra || {}).forEach(function (k) { client.state[k] = extra[k]; });
  skies.length = 0;
  for (var i = 0; i < 3; i++) frame(300);
  return skies.length ? skies[skies.length - 1] : null;
};
var length = map.markers.round_seconds;
out.sky = { start: at(length), half: at(length * 0.5), end: at(0) };
told.moment.length = 0;
tell('evt', { k: 'moment', m: 'show', what: 'THE SHOW', line: 'It is on.', lasts: 5, n: 1 });
frame(100);
out.moment = { on: told.moment[told.moment.length - 1], sky: skies[skies.length - 1].top, banner: body.children.length > 0,
               shook: !!plugin.jolt() };
tell('evt', { k: 'moment_end', m: 'show' });
skies.length = 0;
frame(300);
out.moment.off = told.moment[told.moment.length - 1];
out.moment.sky_after = skies.length ? skies[skies.length - 1].top : null;
out.moment.quiet = plugin.jolt() && (clock += 2000, plugin.jolt()) === null;
// somebody who comes in half way through one finds it going
at(length, { moments: { show: 2.0 }, own: { n: 7 } });
out.joined = { on: told.moment[told.moment.length - 1], own: told.own };
out.events = told.events;
out.drawn = renderer.drawn;
process.stdout.write(JSON.stringify(out));
