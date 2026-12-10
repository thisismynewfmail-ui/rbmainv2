/* Prop Panic's shared moving scenery ("rigs": static/js/game/rigs.js) and
   the little drawing helpers every place's own script uses
   (static/js/worlds/prop_panic/<area>.js keeps the rigs that belong to it).

     pp_weather   the sky round the camera: rain, drizzle, snow, mist,
                  fireflies, dust motes, embers, falling leaves, petals --
                  never under a roof (the rain stops at the eaves)
     pp_clouds    low cloud drifting slowly across, far overhead
     pp_moon      a big moon (or a sun) hung in the sky, with its halo
     pp_birds     a flock wheeling round a point: crows, gulls, bats, doves
     pp_smoke     a plume of smoke or steam from a chimney, a pot, a vent
     pp_flag      a flag (or a pennant) flying from the top of a pole
     pp_glow      a light that breathes: a window, a lantern, a sign

   PPRigs (window.PPRigs) holds the helpers: a blocky person to stand in a
   scene, a bird, a flame, a puff of smoke, a twinkle. */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, wander = Rigs.wander;
  var TAU = Math.PI * 2;

  // ============================================================ helpers
  /* A blocky person in the classic build, standing at ``f`` facing +z:
     o.shirt, o.legs, o.skin, o.hat (a function drawing on the head's
     frame), o.walk (a phase: legs and arms swing), o.wave (an arm up),
     o.sit (bent at the knee), o.arms ([left, right] pitch), o.scale. */
  function figure(pen, f, o) {
    o = o || {};
    var skin = o.skin || '#f5cd30', shirt = o.shirt || '#c8402a', legs = o.legs || '#2f5aa8';
    var g = o.scale ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
    var sw = o.walk !== undefined ? Math.sin(o.walk) * 0.6 : 0;
    var sit = o.sit ? 1 : 0;
    if (sit) {
      pen.part(g, 'box', [-0.5, 1.6, 0.6], [0.95, 0.95, 2.0], legs);
      pen.part(g, 'box', [0.5, 1.6, 0.6], [0.95, 0.95, 2.0], legs);
      pen.part(g, 'box', [-0.5, 0.8, 1.6], [0.95, 1.7, 0.95], legs);
      pen.part(g, 'box', [0.5, 0.8, 1.6], [0.95, 1.7, 0.95], legs);
    } else {
      pen.part(child(g, [-0.5, 2.0, 0], sw, 0, 0), 'box', [0, -1.0, 0], [0.95, 2.0, 0.95], legs);
      pen.part(child(g, [0.5, 2.0, 0], -sw, 0, 0), 'box', [0, -1.0, 0], [0.95, 2.0, 0.95], legs);
    }
    var by = sit ? 1.6 : 2.0;
    pen.part(g, 'box', [0, by + 1.0, 0], [2.0, 2.0, 1.0], shirt);
    var arms = o.arms || [o.wave ? -2.6 : -sw, sw];
    pen.part(child(g, [-1.5, by + 1.9, 0], arms[0], 0, 0), 'box', [0, -0.9, 0], [0.95, 2.0, 0.95], o.sleeve || skin);
    pen.part(child(g, [1.5, by + 1.9, 0], arms[1], 0, 0), 'box', [0, -0.9, 0], [0.95, 2.0, 0.95], o.sleeve || skin);
    var head = child(g, [0, by + 2.6, 0], o.nod || 0, o.look || 0, 0);
    pen.part(head, 'cyl', [0, 0.6, 0], [1.2, 1.2, 1.2], skin);
    pen.part(head, 'box', [-0.22, 0.72, 0.6], [0.14, 0.18, 0.04], '#1a1a1a');
    pen.part(head, 'box', [0.22, 0.72, 0.6], [0.14, 0.18, 0.04], '#1a1a1a');
    pen.part(head, 'box', [0, 0.38, 0.6], [0.5, 0.08, 0.04], '#1a1a1a');
    if (o.hat) o.hat(pen, head);
    return head;
  }

  /* A bird in flight (or perched, flap null), its body along +z. */
  function bird(pen, f, flap, colour, o) {
    o = o || {};
    var c = colour || '#2a2a30', s = o.s || 1;
    var g = s !== 1 ? child(f, [0, 0, 0], 0, 0, 0, s) : f;
    pen.part(g, 'sph', [0, 0, 0], [0.7, 0.6, 1.4], c);
    pen.part(g, 'sph', [0, 0.25, 0.75], [0.55, 0.55, 0.55], o.head || c);
    pen.part(g, 'cone', [0, 0.2, 1.15], [0.2, 0.4, 0.2], o.beak || '#e8a83a', { rx: Math.PI / 2 });
    if (flap === null || flap === undefined) {
      pen.part(g, 'box', [-0.4, 0.05, -0.1], [0.12, 0.45, 1.1], o.wing || c);
      pen.part(g, 'box', [0.4, 0.05, -0.1], [0.12, 0.45, 1.1], o.wing || c);
    } else {
      var a = Math.sin(flap) * 0.9;
      pen.part(child(g, [-0.3, 0.1, 0], 0, 0, a), 'box', [-0.9, 0, 0], [1.8, 0.1, 0.9], o.wing || c);
      pen.part(child(g, [0.3, 0.1, 0], 0, 0, -a), 'box', [0.9, 0, 0], [1.8, 0.1, 0.9], o.wing || c);
    }
    pen.part(g, 'box', [0, 0.05, -0.9], [0.5, 0.08, 0.6], o.tail || c);
  }

  /* A flame licking up from ``p`` (world), ``s`` big. */
  function flame(pen, p, t, s, seed, colours) {
    var cols = colours || ['#ff7a2a', '#ffc23a', '#fff2a8'];
    var f = frame(p, 0, s || 1);
    var k = 1 + 0.18 * Math.sin(t * 13 + (seed || 0)) + 0.1 * Math.sin(t * 23 + (seed || 0) * 2);
    pen.part(f, 'cone', [0, 0.55 * k, 0], [0.8, 1.1 * k, 0.8], cols[0], { m: 'neon', a: 0.9 });
    pen.part(f, 'cone', [0.05, 0.5 * k, 0], [0.5, 0.85 * k, 0.5], cols[1], { m: 'neon' });
    pen.part(f, 'sph', [0, 0.2, 0], [0.3, 0.35, 0.3], cols[2], { m: 'neon' });
  }

  /* One puff of a plume: grows, rises, fades over its life ``k`` (0..1). */
  function puff(pen, p, k, size, colour, alpha) {
    var s = size * (0.4 + k * 1.2);
    pen.r.pushRaw('sph', p[0], p[1], p[2], 0, 0, 0, s, s * 0.85, s, Rigs.rgb(colour || '#e8e8e8'),
                  (alpha === undefined ? 0.5 : alpha) * (1 - k) * Math.min(1, k * 5), 0, 0, 0, null);
  }

  /* A twinkle: a small glowing star that winks. */
  function twinkle(pen, p, t, seed, colour, size) {
    var k = Math.max(0, Math.sin(t * 3 + seed * 7.1));
    if (k < 0.05) return;
    var s = (size || 0.3) * (0.4 + k);
    var f = frame(p, t * 2 + seed, 1);
    pen.part(f, 'box', [0, 0, 0], [s * 2.6, s * 0.3, s * 0.3], colour || '#fff6c8', { m: 'neon', a: k });
    pen.part(f, 'box', [0, 0, 0], [s * 0.3, s * 2.6, s * 0.3], colour || '#fff6c8', { m: 'neon', a: k });
  }

  global.PPRigs = { figure: figure, bird: bird, flame: flame, puff: puff, twinkle: twinkle, TAU: TAU };

  // ============================================================ weather
  var WEATHER = {
    rain:     { n: 220, fall: 78, size: [0.07, 2.4, 0.07], colour: '#b8cce0', a: 0.34, slant: 0.12 },
    drizzle:  { n: 140, fall: 46, size: [0.05, 1.4, 0.05], colour: '#c8d8e8', a: 0.28, slant: 0.06 },
    snow:     { n: 170, fall: 7, size: [0.34, 0.34, 0.34], colour: '#ffffff', a: 0.9, drift: 1.6 },
    mist:     { n: 34, fall: 0.15, size: [10.0, 2.4, 10.0], colour: '#dfe6f0', a: 0.09, drift: 1.8, sph: 1 },
    fireflies: { n: 60, fall: 0.3, size: [0.22, 0.22, 0.22], colour: '#e8ff7a', a: 0.95, glow: 1, drift: 2.0, low: 1 },
    motes:    { n: 80, fall: 0.25, size: [0.12, 0.12, 0.12], colour: '#fff4d0', a: 0.7, glow: 1, drift: 0.9 },
    embers:   { n: 60, fall: -5, size: [0.2, 0.2, 0.2], colour: '#ffae4a', a: 0.95, glow: 1, drift: 2.2 },
    leaves:   { n: 70, fall: 4, size: [0.6, 0.08, 0.45], colour: '#d8862a', a: 1, drift: 3.0, tumble: 1,
                colours: ['#d8862a', '#c8502a', '#e8b83a', '#8a5a2a'] },
    petals:   { n: 70, fall: 3, size: [0.4, 0.06, 0.3], colour: '#f4b8c8', a: 1, drift: 2.4, tumble: 1,
                colours: ['#f4b8c8', '#ffd8e4', '#ffffff'] },
    stardust: { n: 90, fall: 0.4, size: [0.16, 0.16, 0.16], colour: '#c8a8ff', a: 0.9, glow: 1, drift: 1.2,
                colours: ['#c8a8ff', '#8ad8ff', '#ffe08a'] }
  };

  Rigs.register('pp_weather', function (spec, ctx) {
    var kinds = String(spec.weather || 'rain').split('+').map(function (k) { return WEATHER[k]; })
      .filter(function (k) { return !!k; });
    if (!kinds.length) return null;
    var layers = kinds.map(function (kind) { return { kind: kind, drops: [] }; });
    var roofs = { at: -10, eye: [1e9, 0, 1e9], cells: {} };
    var clock = 0, step = 1 / 60;
    var wind = spec.wind || [1, 0.3];
    var floor = spec.floor === undefined ? -1e9 : spec.floor;

    function roofAt(x, z) {
      var y = roofs.cells[Math.round((x - roofs.eye[0]) / 8) + ',' + Math.round((z - roofs.eye[2]) / 8)];
      return y === undefined ? -1e9 : y;
    }
    function updateRoofs(at) {
      if (clock - roofs.at < 0.5 && Math.hypot(at[0] - roofs.eye[0], at[2] - roofs.eye[2]) < 4) return;
      roofs.at = clock;
      roofs.eye = at.slice();
      roofs.cells = {};
      var phys = ctx.physics ? ctx.physics() : null;
      if (!phys || !phys.rayDistance) return;
      for (var gx = -5; gx <= 5; gx++) {
        for (var gz = -5; gz <= 5; gz++) {
          var x = at[0] + gx * 8, z = at[2] + gz * 8, top = at[1] + 70;
          roofs.cells[gx + ',' + gz] = top - phys.rayDistance([x, top, z], [0, -1, 0], 180);
        }
      }
    }
    return {
      radius: 1e6,
      at: spec.p,
      update: function (dt) { clock += dt; step = Math.min(0.1, dt); },
      draw: function (pen, t) {
        var r = pen.r, eye = pen.eye || spec.p;
        updateRoofs(eye);
        var dt = step;
        layers.forEach(function (layer, li) {
          var kind = layer.kind, drops = layer.drops;
          var span = kind.sph ? 120 : 80, half = span / 2;
          while (drops.length < kind.n) {
            drops.push({ o: [(Math.random() - 0.5) * span, Math.random() * 46 - (kind.low ? 10 : 14),
                             (Math.random() - 0.5) * span],
                         s: 0.75 + Math.random() * 0.5, p: Math.random() * TAU, c: Math.floor(Math.random() * 4) });
          }
          var slant = kind.slant || 0;
          for (var i = 0; i < drops.length; i++) {
            var d = drops[i];
            d.o[1] -= kind.fall * d.s * dt;
            d.o[0] += wind[0] * kind.fall * slant * dt;
            d.o[2] += wind[1] * kind.fall * slant * dt;
            if (kind.drift) {
              d.o[0] += (Math.sin(t * 0.9 + d.p) * kind.drift + wind[0] * kind.drift * 0.5) * dt;
              d.o[2] += (Math.cos(t * 0.7 + d.p * 1.3) * kind.drift + wind[1] * kind.drift * 0.5) * dt;
            }
            var top = kind.low ? 14 : 34, bottom = kind.low ? -6 : -16;
            if (d.o[1] < bottom || d.o[1] > top || Math.abs(d.o[0]) > half || Math.abs(d.o[2]) > half) {
              d.o = [(Math.random() - 0.5) * span, kind.fall > 0 ? top - 4 + Math.random() * 4 : bottom + Math.random() * 4,
                     (Math.random() - 0.5) * span];
            }
            var x = eye[0] + d.o[0], y = eye[1] + d.o[1], z = eye[2] + d.o[2];
            if (y < floor) continue;
            if (!kind.sph && y < roofAt(x, z) + 0.2) continue;
            var col = kind.colours ? kind.colours[d.c % kind.colours.length] : kind.colour;
            var a = kind.a * (kind.glow ? 0.55 + 0.45 * Math.sin(t * 4 + d.p) : 1);
            var sx = kind.size[0] * (kind.sph ? d.s : 1), sy = kind.size[1] * (kind.sph ? d.s : 1);
            var sz = kind.size[2] * (kind.sph ? d.s : 1);
            var rx = slant ? -wind[1] * slant : 0, rz = slant ? wind[0] * slant : 0, ry = 0;
            if (kind.tumble) { rx = t * 2 + d.p; ry = t * 1.3 + d.p * 2; rz = Math.sin(t * 3 + d.p); }
            r.pushRaw(kind.sph ? 'sph' : 'box', x, y, z, rx, ry, rz, sx, sy, sz, Rigs.rgb(col), a, 0,
                      kind.glow ? 2 : 0, 0, null);
          }
          if (li === 0 && spec.sound && kind.fall > 30 && Math.random() < dt * 0.4 && ctx.sound2d) {
            ctx.sound2d(spec.sound, 0.4);
          }
        });
      }
    };
  });

  // ============================================================ the sky
  /* Low cloud drifting across far overhead: puffs in a band ``h`` up,
     ``span`` across, carried along by the wind. */
  Rigs.register('pp_clouds', function (spec) {
    var n = spec.n || 10, span = spec.span || 600, h = spec.h || 140;
    var colour = spec.colour || '#e8ecf4', a = spec.a === undefined ? 0.75 : spec.a;
    var clouds = [];
    for (var i = 0; i < n; i++) {
      clouds.push({ x: (hash(i * 3.1) - 0.5) * span, z: (hash(i * 7.7) - 0.5) * span,
                    y: h + hash(i * 1.9) * 30, s: 20 + hash(i * 5.3) * 30, k: 2 + Math.floor(hash(i) * 3) });
    }
    return {
      radius: span,
      draw: function (pen, t) {
        var speed = spec.speed || 3;
        for (var i = 0; i < clouds.length; i++) {
          var c = clouds[i];
          var x = ((c.x + t * speed + span / 2) % span + span) % span - span / 2;
          var p = [spec.p[0] + x, c.y, spec.p[2] + c.z];
          for (var k = 0; k < c.k; k++) {
            pen.r.pushRaw('sph', p[0] + (k - c.k / 2) * c.s * 0.55, p[1] + (k % 2) * c.s * 0.12, p[2] + (k % 3 - 1) * c.s * 0.2,
                          0, 0, 0, c.s * (1 - k * 0.12), c.s * 0.4, c.s * 0.7, Rigs.rgb(colour), a, 0, 0, 0, null);
          }
        }
      }
    };
  });

  /* A big moon (or a low sun) hung in the sky with a halo and, for a
     moon, its seas; a planet's ring with ``ring``. */
  Rigs.register('pp_moon', function (spec) {
    var s = spec.s || 60, colour = spec.colour || '#f4f0dc', halo = spec.halo || '#c8d4ff';
    return {
      radius: 4000,
      draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1);
        pen.part(f, 'sph', [0, 0, 0], [s, s, s], colour, { m: 'neon' });
        if (!spec.sun) {
          pen.part(f, 'sph', [s * 0.18, s * 0.12, s * 0.42], [s * 0.3, s * 0.24, s * 0.1], spec.sea || '#d8d0b8', { m: 'neon' });
          pen.part(f, 'sph', [-s * 0.2, -s * 0.15, s * 0.44], [s * 0.22, s * 0.2, s * 0.08], spec.sea || '#d8d0b8', { m: 'neon' });
          pen.part(f, 'sph', [s * 0.05, -s * 0.28, s * 0.4], [s * 0.14, s * 0.12, s * 0.08], spec.sea || '#d8d0b8', { m: 'neon' });
        }
        var k = 1 + 0.04 * Math.sin(t * 0.5);
        pen.part(f, 'sph', [0, 0, 0], [s * 1.7 * k, s * 1.7 * k, s * 1.7 * k], halo, { m: 'neon', a: 0.12 });
        pen.part(f, 'sph', [0, 0, 0], [s * 2.6 * k, s * 2.6 * k, s * 2.6 * k], halo, { m: 'neon', a: 0.05 });
        if (spec.ring) {
          pen.part(child(f, [0, 0, 0], 0.4, 0, 0.3), 'torus', [0, 0, 0], [s * 2.2, s * 0.06, s * 2.2], spec.ring, { m: 'neon', a: 0.7 });
        }
      }
    };
  });

  /* A flock wheeling round ``p``: ``n`` birds of ``kind`` (crow, gull,
     bat, dove, owl) on a circle ``r`` across, rising and falling. */
  var FLOCKS = {
    crow: { c: '#1e1e24', beak: '#3a3a3a', flap: 9, s: 1 },
    gull: { c: '#f4f4f4', wing: '#c8ccd2', beak: '#e8a83a', flap: 5, s: 1.1 },
    bat:  { c: '#2a2030', beak: '#2a2030', flap: 16, s: 0.8 },
    dove: { c: '#f8f8f8', beak: '#e8a0a0', flap: 8, s: 0.9 },
    owl:  { c: '#8a6a4a', head: '#a8865a', beak: '#e8c83a', flap: 6, s: 1.3 },
    pigeon: { c: '#8a909a', head: '#5a7a8a', beak: '#3a3a3a', flap: 10, s: 0.9 }
  };
  Rigs.register('pp_birds', function (spec, ctx) {
    var look = FLOCKS[spec.bird || 'crow'] || FLOCKS.crow;
    var n = spec.n || 6, r = spec.r || 30, scare = 0;
    return {
      radius: r + 40,
      event: function (kind) {
        if (kind === 'pp_shot' || kind === 'pp_found' || kind === 'pp_taunt' || kind === 'pp_tw') scare = 3;
      },
      update: function (dt) { scare = Math.max(0, scare - dt); },
      draw: function (pen, t) {
        var speed = (spec.speed || 0.35) * (1 + scare);
        for (var i = 0; i < n; i++) {
          var a = t * speed * (i % 2 ? 1 : 0.85) + i * TAU / n;
          var rr = r * (0.7 + 0.3 * Math.sin(i * 1.7 + t * 0.2));
          var y = spec.p[1] + Math.sin(t * 0.6 + i) * 4 + (i % 3) * 3 + scare * 3;
          var p = [spec.p[0] + Math.cos(a) * rr, y, spec.p[2] + Math.sin(a) * rr];
          var f = frame(p, -a + (speed > 0 ? 0 : Math.PI), look.s);
          bird(pen, f, t * look.flap + i * 1.3, look.c, { wing: look.wing, beak: look.beak, head: look.head });
        }
      }
    };
  });

  /* A plume rising from ``p``: puffs that grow and fade on the wind. */
  Rigs.register('pp_smoke', function (spec) {
    var n = spec.n || 10, life = spec.life || 5, rise = spec.rise || 3, size = spec.size || 2.4;
    var colour = spec.colour || '#d8d8d8', a = spec.a === undefined ? 0.45 : spec.a;
    var wind = spec.wind || [0.8, 0.2];
    return {
      radius: 40,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var k = ((t / life + i / n) % 1);
          var p = [spec.p[0] + wind[0] * k * life * 1.2 + Math.sin(t + i) * 0.3,
                   spec.p[1] + k * life * rise, spec.p[2] + wind[1] * k * life * 1.2];
          puff(pen, p, k, size, colour, a);
        }
      }
    };
  });

  /* A flag flying from the top of a pole at ``p``: ``w`` by ``h``, in
     ``colours`` stripes along it (or one colour and a ``dec`` decal). */
  Rigs.register('pp_flag', function (spec) {
    var w = spec.w || 6, h = spec.h || 4, segs = spec.segs || 6;
    var colours = spec.colours || ['#c8302a'];
    return {
      radius: w + 20,
      draw: function (pen, t) {
        var yaw = (spec.yaw || 0) + Math.sin(t * 0.13) * 0.3;
        var f = frame(spec.p, yaw, 1);
        var seg = w / segs;
        var prev = child(f, [0, -h / 2, 0], 0, 0, 0);
        for (var i = 0; i < segs; i++) {
          var bend = Math.sin(t * 4.2 - i * 0.9) * 0.22 * (i + 1) / segs;
          prev = child(prev, [0, 0, i === 0 ? 0 : seg], 0, bend, 0);
          pen.part(prev, 'box', [0, 0, seg / 2], [0.08, h, seg + 0.04],
                   colours[Math.min(colours.length - 1, Math.floor(i * colours.length / segs))],
                   spec.dec && i === 0 ? { dec: spec.dec } : null);
        }
      }
    };
  });

  /* A light that breathes: a glow on a window, a lantern, a sign. */
  Rigs.register('pp_glow', function (spec) {
    var size = spec.size || [2, 2, 0.2], colour = spec.colour || '#ffd27a';
    var seed = hash((spec.p[0] * 13.1 + spec.p[2] * 7.3) % 997);
    return {
      radius: 30,
      draw: function (pen, t) {
        var k = 0.55 + 0.25 * Math.sin(t * (spec.rate || 1.3) + seed * 9) + 0.12 * wander(t * 2, seed * 10);
        if (spec.flicker && hash(Math.floor(t * 7) + seed * 100) < 0.08) k *= 0.3;
        pen.part(frame(spec.p, spec.yaw || 0, 1), spec.shape || 'box', [0, 0, 0], size, colour,
                 { m: 'neon', a: Math.max(0.05, Math.min(1, k)) });
      }
    };
  });
})(window);
