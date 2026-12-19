/* Sky Sprint's moving scenery ("rigs": static/js/game/rigs.js).

   A course names what moves round it in markers.extra.rigs
   (ArenaArea.rig()); the plugin (sky_sprint.js) builds and draws them every
   frame.  Nothing here collides or reaches the server.  Plunder Bay's and
   Rail Rivals' rigs are loaded alongside (the gulls, flags, smoke, falls,
   bunting, fireworks...); these are the courses' own:

     ss_balloons   hot-air balloons drifting round, their burners flaring
     ss_dragon     a dragon flying its loop round the peak, breathing fire
     ss_earth      the Earth hanging in a black sky, turning, clouds and all
     ss_chairlift  chairs going up and down a cable between two stations
     ss_skiers     skiers zig-zagging down a slope, over and over
     ss_sunrays    the sun, its rays turning slowly behind the temple
     ss_orbiter    a satellite going round, its panels catching the light
     ss_chase      bulbs chasing along a path (a lane, a marquee's edge)
     ss_gear       a great gear turning in a wall, its teeth and spokes
     ss_torch      a torch's or a brazier's fire, sparks off the top, no smoke
     ss_cloudsea   a floor of cloud drifting under the course, wrapping round
     ss_snowfall   snow coming down round a spot, flakes swaying as they fall

   Everybody the courses have about them -- the riders on the chairlift and
   the skiers here, the airship crews, the beekeeper, the conductors, the
   ice queen, the witch on her broom, the giant asleep in his chair -- is
   one of the maps' mannequins (static/js/game/mannequin.js): faceless, in
   the mannequin's own colours, saying what they do with a hat, a little
   kit and what they hold.  What the course scripts share for them is
   SkySprintFolk, below. */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
  var TAU = Math.PI * 2;

  // ============================================================ the folk
  /* SkySprintFolk, for this script and the courses' own (loaded after it):

       person(pen, f, o)  Mannequin.draw (nobody at all without it), never
                          squared off into blocks by an animal's rig
       waist(o)           how high the pose ``o`` puts the waist
       trunk(p, o)        a point in the figure's frame (feet at the origin,
                          facing +z, in its own unscaled units) as the trunk
                          sees it -- what aimL / aimR take -- for pose ``o``
       inFrame(f, w)      a world point in frame f's own units
       leg(y, z)          the swing and knee that put an ankle at (y, z)
                          from its hip
       feet(fr, o)        the frames of the two feet, from what draw()
                          returned for the (standing) pose ``o``
       HATS               hats the library has not got: sailor, bicorne,
                          veil (a beekeeper's), crown (of ice), tiara, witch,
                          souwester, nightcap
       wear.*(pen, fr, c) bits worn the library has not got, on the frames
                          draw() returns: bowtie, cape, tutu, epaulettes */
  var Folk = (function () {
    function M() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function sm(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function shade(c, k) { var m = M(); return m ? m.shade(c, k) : c; }
    function place(pen, f, t, at, k, c, anchor, o) { var m = M(); if (m) m.place(pen, f, t, at, k, c, anchor, o); }

    function person(pen, f, o) {
      var m = M();
      if (!m || !o) return null;
      var blocks = pen.blocks;
      pen.blocks = false;
      try { return m.draw(pen, f, o); } finally { pen.blocks = blocks; }
    }
    function waist(o) {
      var B = M().body(), bob = o.bob || 0, w = B.waist + bob;
      if (o.sit === 'astride') return (o.seat || 0) + 0.32 + bob;
      if (o.sit) {
        var e = sm(o.sitK === undefined ? 1 : o.sitK), deep = B.leg.size[2] / 2;
        var sw = o.sit === 'chair' ? (o.seat === undefined ? 1.2 : o.seat) + deep : deep + (o.seat || 0);
        w = w + (sw - w) * e;
      }
      return w;
    }
    function trunk(p, o) {
      var v = [p[0], p[1] - waist(o), p[2]];
      if (o.hipTurn) v = Rigs.local({ r: Rigs.rot(0, o.hipTurn, 0) }, v);
      if (o.lean || o.twist || o.sway) v = Rigs.local({ r: Rigs.rot(o.lean || 0, o.twist || 0, o.sway || 0) }, v);
      return v;
    }
    function inFrame(f, w) {
      var v = Rigs.local(f, [w[0] - f.p[0], w[1] - f.p[1], w[2] - f.p[2]]);
      return [v[0] / f.s, v[1] / f.s, v[2] / f.s];
    }
    /* The swing and knee that put a foot's ankle (the foot's own frame,
       the foot drawn a little ahead of it) at (y, z) from its hip, in the
       plane the leg swings in: two links, the thigh and the shin. */
    function leg(y, z) {
      var B = M().body(), half = B.leg.size[1] / 2;
      var a = half, b = B.leg.size[1] - B.foot.size[1] / 2 - half;
      var d = clamp(Math.hypot(y, z), Math.abs(a - b) + 1e-3, a + b - 1e-3);
      var phi = Math.atan2(-z, -y);
      var alpha = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
      var inner = Math.acos(clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1));
      return { s: phi - alpha, k: Math.PI - inner };
    }

    /* Where the feet are, for whatever goes under them (a skater's
       blades): the frame of each foot as draw() puts it, from the pelvis
       frame it returns and the same pose -- [left, right], each level with
       the sole at -B.foot.size[1] / 2 and the toe toward +z. */
    function feet(fr, o) {
      var B = M().body(), out = [], half = B.leg.size[1] / 2, len = B.leg.size[1];
      var spread = o.spread || 0;
      var legs = [[1, o.ll || 0, o.lk || 0], [-1, o.rl || 0, o.rk || 0]];
      for (var i = 0; i < 2; i++) {
        var sd = legs[i][0], sw = legs[i][1], kn = legs[i][2];
        var L = child(fr.pelvis, [sd * B.leg.x, 0, 0], sw, 0, sd * spread);
        if (Math.abs(kn) > 0.02) {
          var K = child(L, [0, -half, 0], kn, 0, 0);
          out.push(child(K, [0, -(len - B.foot.size[1] / 2 - half), 0], -(sw + kn), 0, 0));
        } else {
          out.push(child(L, [0, -(len - B.foot.size[1] / 2), 0], -sw, 0, 0));
        }
      }
      return out;
    }

    // ------------------------------------------------------------- hats
    /* Each on ``top``, the crown of the head (y up, the face toward +z);
       the head is 1.46 across and 1.40 deep, its top at y = 0. */
    var HATS = {
      // a rating's white cap, its brim turned up, a navy ring round the top
      sailor: function (pen, f, o) {
        var c = o.hatColour || '#f6f6f2';
        pen.part(f, 'cyl', [0, -0.1, 0], [1.88, 0.66, 1.82], c);
        pen.part(f, 'cyl', [0, -0.3, 0], [2.14, 0.3, 2.08], shade(c, -0.06));
        pen.part(f, 'cyl', [0, 0.235, 0], [1.6, 0.05, 1.56], o.band || '#1e3a6a');
      },
      // an admiral's cocked hat worn athwartships, gold-edged, a cockade
      bicorne: function (pen, f, o) {
        var c = o.hatColour || '#1a1a2a';
        pen.part(f, 'rbox', [0, -0.22, 0], [1.56, 0.34, 1.5], c);
        pen.part(f, 'cyl', [0, 0.16, 0], [3.1, 0.56, 1.5], c, { rx: Math.PI / 2 });
        pen.part(f, 'cyl', [0, 0.16, 0], [3.22, 0.44, 1.62], o.band || '#d8a838', { rx: Math.PI / 2, m: 'metal' });
        if (pen.near !== false) {
          pen.part(f, 'cyl', [-0.78, 0.3, 0.3], [0.42, 0.06, 0.42], '#d8a838', { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [-0.78, 0.3, 0.33], [0.24, 0.06, 0.24], '#c8302a', { rx: Math.PI / 2 });
        }
      },
      // a beekeeper's: a wide straw brim, the crown, and the veil of dark
      // mesh hanging from the brim to the shoulders
      veil: function (pen, f, o) {
        var c = o.hatColour || '#e8e0c8';
        place(pen, f, 'brim', [0, -0.12, 0], [2.9, 1.1, 2.86], shade(c, -0.05), [0, 0, 0]);
        pen.part(f, 'cyl', [0, 0.18, 0], [1.88, 0.62, 1.82], c);
        pen.part(f, 'cyl', [0, -0.96, 0], [2.36, 1.66, 2.3], '#2a2a2e', { a: 0.38, m: 'glass' });
      },
      // a crown of ice: a band, and spires of crystal standing round it
      crown: function (pen, f, o) {
        var c = o.hatColour || '#a8e0ff';
        pen.part(f, 'rbox', [0, -0.16, 0], [1.6, 0.34, 1.54], shade(c, 0.3), { m: 'glass' });
        for (var k = 0; k < 7; k++) {
          var a = k / 7 * TAU, front = Math.cos(a), h = 0.55 + (front > 0.9 ? 0.45 : front > 0.3 ? 0.2 : 0);
          pen.part(f, 'cone', [Math.sin(a) * 0.74, 0.05 + h / 2, front * 0.71], [0.2, h, 0.2], c, { m: 'neon' });
        }
      },
      // a slim circlet with a stone at the front
      tiara: function (pen, f, o) {
        var c = o.hatColour || '#e8c060';
        pen.part(f, 'rbox', [0, -0.2, 0], [1.54, 0.12, 1.48], c, { m: 'metal' });
        pen.part(f, 'cone', [0, 0.02, 0.72], [0.3, 0.4, 0.08], c, { m: 'metal' });
        if (pen.near !== false) pen.part(f, 'sph', [0, -0.06, 0.76], [0.16, 0.16, 0.08], o.band || '#ff8ab8', { m: 'glass' });
      },
      // the witch's: a broad brim, the tall crown bent over at its tip, a
      // violet band and its buckle (the catalogue's Hexed Witch's Hat)
      witch: function (pen, f, o) {
        var c = o.hatColour || '#2a1f3d';
        place(pen, f, 'brim', [0, -0.06, 0], [2.5, 1.5, 2.5], shade(c, -0.15), [0, 0, 0]);
        place(pen, f, 'bell', [0, -0.02, 0], [1.34, 1.5, 1.34], c, [0, 0, 0]);
        place(pen, f, 'hook', [0, 1.42, 0], 0.8, c, [0, 0, 0], { ry: Math.PI / 2 });
        place(pen, f, 'ring', [0, 0.06, 0], [1.26, 1.0, 1.26], o.band || '#6b2fa3', [0, 0, 0]);
        if (pen.near !== false) pen.part(f, 'rbox', [0, 0.16, 0.63], [0.34, 0.28, 0.07], '#c9ced6', { m: 'metal' });
      },
      // a sou'wester: the oilskin crown, the brim long at the back
      souwester: function (pen, f, o) {
        var c = o.hatColour || '#ffd23a';
        place(pen, f, 'hemi', [0, -0.34, 0], [1.88, 1.8, 1.84], c, [0, 0, 0]);
        place(pen, f, 'brim', [0, -0.3, -0.22], [2.4, 1.0, 2.9], shade(c, -0.08), [0, 0, 0], { rx: -0.2 });
      },
      // a nightcap, flopped over to one side, a bobble on the end
      nightcap: function (pen, f, o) {
        var c = o.hatColour || '#c8302a', t = o.t || 0;
        pen.part(f, 'cyl', [0, -0.22, 0], [1.9, 0.36, 1.84], o.band || '#f4f0e8');
        var flop = child(f, [0, 0.0, 0], -0.25, 0, 0.55 + Math.sin(t * 0.8) * 0.04);
        pen.part(flop, 'cone', [0, 0.7, 0], [1.8, 1.5, 1.74], c);
        pen.part(child(flop, [0, 1.35, 0], 0, 0, 0.9), 'cone', [0, 0.45, 0], [0.7, 1.0, 0.68], c);
        pen.part(flop, 'sph', [0.42, 1.78, 0], [0.5, 0.5, 0.5], o.band || '#f4f0e8');
      }
    };

    // ------------------------------------------------------------- wear
    var wear = {
      bowtie: function (pen, fr, c) {
        var B = M().body();
        place(pen, fr.trunk, 'bowtie', [0, B.neck.y - 0.24, B.torso[0].size[2] / 2 + 0.06], [0.62, 0.62, 0.9],
              c || '#16161c', [0, 0, 0]);
      },
      // a cape from the shoulders (the avatar's back anchor), ``lift``
      // swinging it out behind
      cape: function (pen, fr, c, lift, a) {
        place(pen, fr.trunk, 'cape', [0, 1.98, -0.62], [1.62, 1.86, 1.4], c || '#2a1f3d', [0, 0, 0],
              { rx: -(lift || 0), a: a });
      },
      tutu: function (pen, fr, c) {
        var B = M().body(), y = B.hips.y + 0.1;
        pen.part(fr.pelvis, 'cyl', [0, y, 0], [3.3, 0.18, 3.1], c || '#ffc8dc');
        pen.part(fr.pelvis, 'cyl', [0, y + 0.16, 0], [2.7, 0.16, 2.5], shade(c || '#ffc8dc', 0.4));
      },
      epaulettes: function (pen, fr, c) {
        var B = M().body(), top = B.torso[0].y + B.torso[0].size[1] / 2;
        for (var s = -1; s <= 1; s += 2) {
          pen.part(fr.trunk, 'rbox', [s * 1.08, top + 0.04, 0], [0.84, 0.14, 1.04], c || '#d8a838', { m: 'metal' });
          if (pen.near !== false) pen.part(fr.trunk, 'rbox', [s * 1.42, top - 0.1, 0], [0.18, 0.3, 1.0], c || '#d8a838', { m: 'metal' });
        }
      }
    };

    return { person: person, waist: waist, trunk: trunk, inFrame: inFrame, leg: leg, feet: feet, HATS: HATS, wear: wear,
             clamp: clamp, smooth: sm };
  })();
  global.SkySprintFolk = Folk;
  var inFrame = Folk.inFrame, leg = Folk.leg;

  /* Hot-air balloons drifting round a wide loop at their own heights, each
     striped in two colours, a basket under it on its ropes, and now and
     then its burner flaring. */
  Rigs.register('ss_balloons', function (spec) {
    var n = spec.n || 8, R = spec.r || 160, h0 = spec.h0 || 40, h1 = spec.h1 || 120, seed = spec.seed || 0;
    var pairs = [['#e8302a', '#ffd84a'], ['#2a8ae8', '#f4f0e8'], ['#3ac85a', '#ffd84a'], ['#ff5ab8', '#ffffff'],
                 ['#ff8a2a', '#2a3a8a'], ['#8a3ac8', '#ffd84a'], ['#2ac8c8', '#e8302a'], ['#f4f0e8', '#e8302a']];
    return {
      radius: R + 300,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.01 + hash(i + seed) * 0.012) + i * TAU / n;
          var rr = R * (0.6 + 0.4 * hash(i * 3.1 + seed));
          var x = spec.p[0] + Math.cos(a) * rr, z = spec.p[2] + Math.sin(a) * rr;
          var y = spec.p[1] + h0 + (h1 - h0) * hash(i * 7.7 + seed) + Math.sin(t * 0.3 + i) * 3;
          var D = 12 + hash(i * 2.2) * 6, col = pairs[i % pairs.length];
          var f = frame([x, y, z], t * 0.05 + i, 1);
          pen.part(f, 'sph', [0, 0, 0], [D, D * 1.15, D], col[0]);
          for (var b = 0; b < 3; b++) {
            pen.part(f, 'cyl', [0, -D * 0.25 + b * D * 0.25, 0], [D * (b === 1 ? 1.01 : 0.9), D * 0.08, D * (b === 1 ? 1.01 : 0.9)], col[1]);
          }
          pen.part(f, 'cone', [0, -D * 0.62, 0], [D * 0.55, D * 0.3, D * 0.55], col[0], { rx: Math.PI });
          for (var k = 0; k < 4; k++) {
            var ra = k * TAU / 4 + 0.785;
            pen.part(f, 'box', [Math.cos(ra) * D * 0.18, -D * 0.82, Math.sin(ra) * D * 0.18], [0.12, D * 0.3, 0.12], '#4a3a2a');
          }
          pen.part(f, 'box', [0, -D * 1.0, 0], [D * 0.3, D * 0.16, D * 0.3], '#8a5a2a');
          var burn = Math.max(0, Math.sin(t * 0.9 + i * 2.1) - 0.7) * 3.3;
          if (burn > 0) {
            pen.part(f, 'flame', [0, -D * 0.82 + burn * 0.8, 0], [1.4, 2.4 * burn, 1.4], '#ffb84a', { m: 'neon', a: 0.9 });
          }
        }
      }
    };
  });

  /* A dragon flying a slow loop round the peak at ``r``, its body following
     its head, wings beating, tail streaming -- and every so often it turns
     its head and breathes a gout of fire. */
  Rigs.register('ss_dragon', function (spec, ctx) {
    var R = spec.r || 110, H = spec.h || 60, speed = spec.speed || 0.09, col = spec.colour || '#8a2a5a';
    var belly = spec.belly || '#e8b830', wing = spec.wing || '#5a1a3a', last = -10;
    function at(s) {
      var a = s * speed;
      return [spec.p[0] + Math.cos(a) * R, spec.p[1] + H + Math.sin(a * 2.3) * 10, spec.p[2] + Math.sin(a) * R * 0.8];
    }
    return {
      radius: R + 400,
      update: function (dt, t) {
        var fire = Math.sin(t * 0.21) > 0.93;
        if (fire && t - last > 6 && ctx && ctx.sound) { last = t; ctx.sound('ss_burn', at(t), 0.6); }
      },
      draw: function (pen, t) {
        var segs = 14;
        var prev = at(t);
        for (var k = 0; k < segs; k++) {
          var p = at(t - k * 0.55), q = at(t - k * 0.55 - 0.3);
          var size = k < 2 ? 5.2 : 5.2 * (1 - (k - 2) / (segs + 2));
          var yaw = Math.atan2(prev[0] - p[0], prev[2] - p[2]);
          var f = frame(p, yaw, 1);
          pen.part(f, 'sph', [0, 0, 0], [size, size * 0.9, size * 1.5], k % 2 ? col : '#9a3a6a');
          pen.part(f, 'sph', [0, -size * 0.25, 0], [size * 0.8, size * 0.5, size * 1.3], belly);
          if (k > 1 && k % 2 === 0) pen.part(f, 'cone', [0, size * 0.5, 0], [size * 0.3, size * 0.5, size * 0.3], belly);
          if (k === 0) {
            pen.part(f, 'box', [0, 0.6, 3.6], [3.2, 2.4, 4.0], col);
            pen.part(f, 'box', [0, -0.2, 5.4], [2.6, 1.4, 2.2], col);
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'cone', [e * 1.1, 2.4, 2.6], [0.6, 2.4, 0.6], belly, { rx: -0.6 });
              pen.part(f, 'sph', [e * 1.0, 1.2, 4.8], [0.6, 0.6, 0.6], '#ffe84a', { m: 'neon' });
            }
            if (Math.sin(t * 0.21) > 0.93) {
              for (var fl = 0; fl < 6; fl++) {
                var u = (t * 3 + fl / 6) % 1;
                pen.part(f, 'sph', [0, -0.4 - u * 2, 7 + u * 16], [2 + u * 5, 2 + u * 5, 2 + u * 5], fl % 2 ? '#ffb84a' : '#ff5a1a',
                         { m: 'neon', a: 0.8 * (1 - u) });
              }
            }
          }
          if (k === 3) {
            var beat = Math.sin(t * 2.6) * 0.7;
            for (var side = -1; side <= 1; side += 2) {
              var wf = child(f, [side * size * 0.4, size * 0.3, 0], 0, 0, side * beat);
              pen.part(wf, 'box', [side * 9, 0, 0], [18, 0.4, 9], wing);
              for (var rb = 0; rb < 4; rb++) pen.part(wf, 'box', [side * (3 + rb * 4.5), 0.3, 0], [0.4, 0.5, 9.4], col);
            }
          }
          prev = p;
        }
      }
    };
  });

  /* The Earth hanging in a black sky: blue seas, green and sand continents,
     white cloud drifting over them, the thin blue of its air round it. */
  Rigs.register('ss_earth', function (spec) {
    var R = spec.r || 60, conts = [];
    for (var i = 0; i < 14; i++) conts.push([hash(i * 1.7) * TAU, (hash(i * 3.3) - 0.5) * 2.4, 0.25 + hash(i * 5.1) * 0.35]);
    return {
      radius: R + 2000,
      draw: function (pen, t) {
        var spin = t * 0.02;
        var f = frame(spec.p, spin, 1);
        pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#2a6ac8', { m: 'neon', a: 1 });
        conts.forEach(function (c, i) {
          var lat = c[1] * 0.5, lon = c[0];
          var x = Math.cos(lat) * Math.cos(lon) * R * 0.97, y = Math.sin(lat) * R * 0.97, z = Math.cos(lat) * Math.sin(lon) * R * 0.97;
          pen.part(f, 'sph', [x, y, z], [R * c[2], R * c[2] * 0.8, R * c[2]], i % 3 ? '#3a9a4a' : '#c8b070', { m: 'neon' });
        });
        for (var k = 0; k < 10; k++) {
          var lon2 = hash(k * 9.1) * TAU + t * 0.01, lat2 = (hash(k * 4.4) - 0.5) * 1.8;
          pen.part(f, 'sph', [Math.cos(lat2) * Math.cos(lon2) * R * 1.01, Math.sin(lat2) * R * 1.01, Math.cos(lat2) * Math.sin(lon2) * R * 1.01],
                   [R * 0.5, R * 0.12, R * 0.3], '#ffffff', { m: 'neon', a: 0.8 });
        }
        pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [R * 2.12, R * 2.12, R * 2.12], '#8ad8ff', { m: 'neon', a: 0.18 });
      }
    };
  });

  /* A chairlift: chairs going round a cable loop between ``p`` (the bottom
     station) and ``q`` (the top), up one side and down the other, riders
     in some of them, legs dangling: skiers going up with their skis on and
     their poles in their hands, and coming back down now and then somebody
     who only came up for the view.  The hanger comes down behind the back
     rest and the seat hangs low enough under the grip for whoever sits in
     it to sit clear of both; the riders are sized to the chairs. */
  Rigs.register('ss_chairlift', function (spec) {
    var a = spec.p, b = spec.q || spec.p, n = spec.n || 12, gap = spec.gap || 2.2;
    var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    var dx = (b[0] - a[0]) / len, dz = (b[2] - a[2]) / len, sx = -dz * gap, sz = dx * gap;
    var yaw = Math.atan2(dx, dz);
    var S = 0.62, CAPS = ['#e8302a', '#2a8ae8', '#ffd84a', '#3ac85a', '#ff5ab8', '#8a3ac8'];
    function rider(pen, f, t, i, up) {
      var M = global.Mannequin;
      if (!M) return;
      var k = i * 7.3, c0 = CAPS[i % CAPS.length], c1 = CAPS[(i + 2) % CAPS.length];
      var seat = child(f, [0, -3.225, -0.02], 0, 0, 0);
      var o = M.merge(M.idle(t, k), { sit: 'chair', seat: 0, scale: S, t: t, lean: -0.06, hat: 'beanie',
                                      hatColour: c0, kit: [{ k: 'scarf', c: c1 }] });
      if (up) {
        // poles in both hands on the knees, the skis on and hanging still
        o.aimL = [0.55, 0.2, 1.75]; o.aimR = [-0.55, 0.2, 1.75];
        o.ll = 0; o.rl = 0; o.nod = (o.nod || 0) - 0.05;
        o.kit.push('sunnies');
      } else {
        // only up for the view: legs swinging, and now and then a point at it
        var sw = Math.sin(t * 1.7 + k) * 0.2, pt = Math.sin(t * 0.31 + k);
        o.lk = sw; o.rk = -sw;
        o.aimR = [-0.6, 0.25, 1.6];
        if (pt > 0.55) { o.aimL = [1.6, 2.7, 1.5]; o.turn = 0.55; o.tilt = 0.08; } else { o.aimL = [0.6, 0.25, 1.6]; }
      }
      var fr = Folk.person(pen, seat, o);
      if (!up || !fr || !pen.near) return;
      var g = child(seat, [0, 0, 0], 0, 0, 0, S);
      for (var e = -1; e <= 1; e += 2) {
        pen.part(g, 'box', [e * 0.52, -0.53, 1.3], [0.34, 0.07, 3.4], c1);
        pen.part(g, 'box', [e * 0.52, -0.45, 3.1], [0.34, 0.07, 0.42], c1, { rx: -0.5 });
        pen.part(g, 'box', [e * 0.52, -0.43, 1.1], [0.4, 0.16, 0.56], '#2a2a32');
        var h = fr.hand[e > 0 ? 'l' : 'r'];
        pen.rod(point(h, [0, 0.25, 0]), point(h, [e * 0.15, -2.6, 0.55]), 0.06, '#c8ccd4', { m: 'metal' });
        pen.part(child(h, [e * 0.14, -2.35, 0.5], 0, 0, 0), 'cyl', [0, 0, 0], [0.34, 0.05, 0.34], '#2a2a32');
      }
    }
    return {
      radius: len / 2 + 120,
      draw: function (pen, t) {
        for (var side = -1; side <= 1; side += 2) {
          var o = [sx * side, 0, sz * side];
          pen.rod([a[0] + o[0], a[1], a[2] + o[2]], [b[0] + o[0], b[1], b[2] + o[2]], 0.12, '#2a2a32');
        }
        for (var i = 0; i < n; i++) {
          var u = (t * 0.02 + i / n) % 1, up = u < 0.5, v = up ? u * 2 : 2 - u * 2;
          var side2 = up ? 1 : -1;
          var x = a[0] + (b[0] - a[0]) * v + sx * side2, y = a[1] + (b[1] - a[1]) * v, z = a[2] + (b[2] - a[2]) * v + sz * side2;
          var f = child(frame([x, y, z], yaw + (up ? 0 : Math.PI), 1), [0, 0, 0], Math.sin(t * 1.3 + i) * 0.05, 0, 0);
          pen.part(f, 'box', [0, -1.5, -0.75], [0.12, 3.0, 0.12], '#4a4a52');
          pen.part(f, 'box', [0, -0.03, -0.38], [0.12, 0.12, 0.76], '#4a4a52');
          pen.part(f, 'box', [0, -3.35, 0], [2.6, 0.25, 1.2], '#e8302a');
          pen.part(f, 'box', [0, -2.75, -0.55], [2.6, 1.2, 0.2], '#e8302a');
          if (i % 3 !== 1) rider(pen, f, t, i, up);
        }
      }
    };
  });

  /* Skiers carving down a slope from ``p`` to ``q``, a spray of snow at
     every turn; each gone at the bottom comes back at the top.  The skis
     lie on the snow, heading the way the skier is really going; the skier
     stands over them upright, crouched, leaning into the turn, the uphill
     knee bent more than the downhill one so both skis stay on the snow
     across the slope, and plants the inside pole as each turn begins. */
  Rigs.register('ss_skiers', function (spec) {
    var a = spec.p, b = spec.q || spec.p, n = spec.n || 4, W = spec.w || 20;
    var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
    var fx = (b[0] - a[0]) / len, fz = (b[2] - a[2]) / len, rx = -fz, rz = fx;
    var slope = Math.atan2(a[1] - b[1], len);
    var nrm = [fx * Math.sin(slope), Math.cos(slope), fz * Math.sin(slope)];
    var cols = ['#e8302a', '#2a8ae8', '#ffd84a', '#3ac85a', '#ff5ab8'];
    // the snow under a skier at p heading (hx, hz): y the slope's normal
    function onSnow(p, hx, hz) {
      var d = hx * nrm[0] + hz * nrm[2];
      var zf = [hx - d * nrm[0], -d * nrm[1], hz - d * nrm[2]], l = Math.hypot(zf[0], zf[1], zf[2]) || 1;
      zf = [zf[0] / l, zf[1] / l, zf[2] / l];
      var xl = [nrm[1] * zf[2] - nrm[2] * zf[1], nrm[2] * zf[0] - nrm[0] * zf[2], nrm[0] * zf[1] - nrm[1] * zf[0]];
      return { p: p, r: [xl[0], nrm[0], zf[0], xl[1], nrm[1], zf[1], xl[2], nrm[2], zf[2]], s: 1 };
    }
    return {
      radius: len / 2 + 80,
      draw: function (pen, t) {
        if (!pen.near) return;
        var M = global.Mannequin, B = M && M.body();
        for (var i = 0; i < n; i++) {
          var life = 9 + hash(i) * 4, u = ((t + i * life / n) % life) / life;
          var ph = u * TAU * 4 + i, sn = Math.sin(ph), cs = Math.cos(ph);
          var swing = sn * W / 2;
          var x = a[0] + (b[0] - a[0]) * u + rx * swing, y = a[1] + (b[1] - a[1]) * u, z = a[2] + (b[2] - a[2]) * u + rz * swing;
          // the way the skier is really going: down the slope and across it
          var across = cs * W * TAU * 2;
          var hx = fx * len + rx * across, hz = fz * len + rz * across, hl = Math.hypot(hx, hz);
          hx /= hl; hz /= hl;
          var g = onSnow([x, y, z], hx, hz);
          var c0 = cols[i % cols.length], c1 = cols[(i + 2) % cols.length];
          for (var e = -1; e <= 1; e += 2) {
            pen.part(g, 'box', [e * 0.52, 0.035, 0.3], [0.32, 0.07, 3.6], c1);
            pen.part(g, 'box', [e * 0.52, 0.12, 2.24], [0.32, 0.07, 0.5], c1, { rx: -0.45 });
            pen.part(g, 'box', [e * 0.52, 0.1, 0.17], [0.38, 0.16, 0.6], '#2a2a32');
          }
          if (M) {
            // upright over the skis, leaning into the turn
            var f = child(frame([x, y, z], Math.atan2(hx, hz), 1), [0, 0, 0], 0, 0, -0.3 * sn);
            // each ankle over its ski, the waist low enough for both knees to bend
            var ank = [], low = 1e9;
            for (var s2 = 0; s2 < 2; s2++) {
              var q = inFrame(f, point(g, [(s2 ? -1 : 1) * 0.52, 0.07 + B.foot.size[1] / 2, 0.17 - B.foot.z]));
              ank.push(q);
              low = Math.min(low, q[1]);
            }
            var hip = Math.min(ank[0][1], ank[1][1]) + 1.68;
            var L = leg(ank[0][1] - hip, ank[0][2]), R = leg(ank[1][1] - hip, ank[1][2]);
            // the inside pole goes in as each turn begins
            var plantL = Math.pow(Math.max(0, cs), 6), plantR = Math.pow(Math.max(0, -cs), 6);
            var o = { ll: L.s, lk: L.k, rl: R.s, rk: R.k, bob: hip - B.waist, lean: 0.3, nod: -0.28,
                      turn: -0.2 * sn, t: t, hat: 'beanie', hatColour: c0,
                      kit: ['sunnies', { k: 'scarf', c: c1 }],
                      aimL: [1.05, 0.55 + plantL * 0.25, 1.45 + plantL * 0.5],
                      aimR: [-1.05, 0.55 + plantR * 0.25, 1.45 + plantR * 0.5] };
            var fr = Folk.person(pen, f, o);
            if (fr) {
              var plants = [plantL, plantR];
              for (var s = 0; s < 2; s++) {
                var hand = fr.hand[s ? 'r' : 'l'], pl = plants[s];
                // trailing behind, or swung forward and down into the snow
                var tip = point(hand, [(s ? -1 : 1) * 0.25, -2.3 - pl * 0.6, -1.9 + pl * 2.5]);
                pen.rod(point(hand, [0, 0.28, 0]), tip, 0.07, '#c8ccd4', { m: 'metal' });
                pen.part(frame(tip, 0, 1), 'cyl', [0, 0.25, 0], [0.4, 0.05, 0.4], '#2a2a32');
              }
            }
          }
          if (Math.abs(cs) < 0.2) {
            pen.part(frame([x, y + 0.4, z], 0, 1), 'sph', [0, 0, 0], [2.2, 1.2, 2.2], '#ffffff', { a: 0.5 });
          }
        }
      }
    };
  });

  /* The sun behind the temple: a hot disc, its rays turning slowly round it
     in two rings, a halo breathing. */
  Rigs.register('ss_sunrays', function (spec) {
    var R = spec.r || 40, n = spec.n || 16, yaw = spec.yaw || 0;
    return {
      radius: R * 4 + 2000,
      draw: function (pen, t) {
        var f = frame(spec.p, yaw, 1);
        pen.part(f, 'cyl', [0, 0, 0], [R * 2, 0.6, R * 2], '#fff0a0', { rx: Math.PI / 2, m: 'neon' });
        pen.part(f, 'cyl', [0, 0, -0.4], [R * 2.6, 0.4, R * 2.6], '#ffc84a', { rx: Math.PI / 2, m: 'neon', a: 0.5 + 0.15 * Math.sin(t * 0.8) });
        for (var ring = 0; ring < 2; ring++) {
          var spin = t * (ring ? -0.04 : 0.06);
          for (var k = 0; k < n; k++) {
            var a = spin + (k + ring * 0.5) * TAU / n, L = R * (ring ? 0.9 : 1.4);
            pen.part(f, 'tri', [Math.cos(a) * (R * 1.3 + L / 2), Math.sin(a) * (R * 1.3 + L / 2), -0.8 - ring * 0.3],
                     [R * 0.36, L, 0.4], ring ? '#ffb84a' : '#ffd86a', { rz: a - Math.PI / 2, m: 'neon', a: 0.85 });
          }
        }
      }
    };
  });

  /* A satellite going round ``p`` at ``r``, turning as it goes, its solar
     wings catching the light, a light winking on its mast. */
  Rigs.register('ss_orbiter', function (spec) {
    var R = spec.r || 120, speed = spec.speed || 0.05, tilt = spec.tilt || 0.3, seed = spec.seed || 0;
    return {
      radius: R + 400,
      draw: function (pen, t) {
        var a = t * speed + seed;
        var x = spec.p[0] + Math.cos(a) * R, y = spec.p[1] + Math.sin(a) * R * tilt, z = spec.p[2] + Math.sin(a) * R;
        var f = child(frame([x, y, z], a, 1), [0, 0, 0], t * 0.1, 0, 0.2);
        pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 3.6], '#d8dce4', { m: 'metal' });
        pen.part(f, 'box', [0, 0, 1.9], [1.6, 1.6, 0.3], '#c8a040', { m: 'metal' });
        for (var e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [e * 5.4, 0, 0], [7.6, 0.1, 2.8], '#2a4a9a', { m: 'metal' });
          pen.part(f, 'box', [e * 1.6, 0, 0], [0.8, 0.2, 0.2], '#a8acb4');
        }
        pen.part(f, 'bowl', [0, 1.8, -0.6], [2.2, 1.0, 2.2], '#f4f6f8', { rx: -0.6 });
        pen.part(f, 'sph', [0, 2.6, 1.0], [0.4, 0.4, 0.4], Math.sin(t * 4) > 0 ? '#ff3a3a' : '#5a1a1a', { m: 'neon' });
      }
    };
  });

  /* Bulbs chasing along a path: ``path`` offsets from ``p`` (``loop``
     closes it), ``n`` bulbs a stretch, every third lit and the lit ones
     running along it. */
  Rigs.register('ss_chase', function (spec) {
    var pts = (spec.path || []).map(function (o) { return [spec.p[0] + o[0], spec.p[1] + o[1], spec.p[2] + o[2]]; });
    if (spec.loop && pts.length) pts.push(pts[0]);
    var cols = spec.colours || ['#fff0a0', '#ff4ad8', '#3ad8ff'], size = spec.size || 0.5, every = spec.every || 1.6;
    var bulbs = [];
    for (var k = 1; k < pts.length; k++) {
      var a = pts[k - 1], b = pts[k], len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      var m = Math.max(1, Math.round(len / every));
      for (var j = 0; j < m; j++) {
        var u = j / m;
        bulbs.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]);
      }
    }
    var span = 0;
    bulbs.forEach(function (q) { span = Math.max(span, Math.hypot(q[0] - spec.p[0], q[2] - spec.p[2])); });
    return {
      radius: span + 60,
      draw: function (pen, t) {
        var step = Math.floor(t * (spec.speed || 8));
        bulbs.forEach(function (q, i) {
          var lit = (i + step) % 3 === 0;
          pen.part(frame(q, 0, 1), 'sph', [0, 0, 0], [size, size, size], lit ? cols[Math.floor(i / 3) % cols.length] : '#5a4a3a',
                   { m: lit ? 'neon' : 'plastic' });
        });
      }
    };
  });

  /* A great gear turning in a wall (``yaw`` faces it; ``r`` its radius,
     ``w`` how fast): the rim with its teeth, the spokes and the hub. */
  Rigs.register('ss_gear', function (spec) {
    var R = spec.r || 12, w = spec.w || 0.2, teeth = spec.teeth || Math.round(R * 2.2), col = spec.colour || '#c8a040';
    var dark = spec.dark || '#7a5a22', th = spec.t || 1.2;
    return {
      radius: R + 200,
      draw: function (pen, t) {
        var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, 0, t * w + (spec.ph || 0));
        pen.part(f, 'torus', [0, 0, 0], [R * 2, th * 1.6, R * 2], col, { rx: Math.PI / 2, m: 'metal' });
        for (var k = 0; k < teeth; k++) {
          var a = k * TAU / teeth;
          pen.part(f, 'box', [Math.cos(a) * (R + 0.5), Math.sin(a) * (R + 0.5), 0], [1.4, 1.2, th], col, { rz: a, m: 'metal' });
        }
        for (var s = 0; s < 6; s++) {
          var b = s * TAU / 6;
          pen.part(f, 'box', [Math.cos(b) * R * 0.5, Math.sin(b) * R * 0.5, 0], [R, th * 0.7, th * 0.7], dark, { rz: b, m: 'metal' });
        }
        pen.part(f, 'cyl', [0, 0, 0], [R * 0.4, th * 1.4, R * 0.4], dark, { rx: Math.PI / 2, m: 'metal' });
      }
    };
  });
  /* A torch's or a brazier's fire: tongues of flame licking up and leaning
     with the breeze, sparks spiralling off the top.  Clean oil -- no black
     plume, unlike a flare stack.  ``colour`` and ``core`` re-tint it (a
     dragon's blue fire, a witch's green). */
  Rigs.register('ss_torch', function (spec) {
    var s0 = spec.s || 1, wind = spec.wind || [0.3, 0.1];
    var hot = spec.colour || '#ff8a2a', core = spec.core || '#fff0a0', spark = spec.spark || '#ffd84a';
    return {
      radius: 90,
      draw: function (pen, t) {
        for (var i = 0; i < 6; i++) {
          var u = ((t * 1.9 + i / 6) % 1);
          var lean = u * u * 2.2 * s0;
          var f = frame([spec.p[0] + wind[0] * lean + Math.sin(t * 9 + i) * 0.25 * s0, spec.p[1] + u * 3.6 * s0,
                         spec.p[2] + wind[1] * lean + Math.cos(t * 7 + i) * 0.2 * s0], t * 3 + i, 1);
          var w = (1.5 - u * 1.1) * s0;
          pen.part(f, 'cone', [0, 0, 0], [w * 1.5, (2.2 - u) * s0, w * 1.5], u < 0.35 ? core : hot,
                   { m: 'neon', a: 0.92 - u * 0.55 });
        }
        for (var j = 0; j < 4; j++) {
          var v = ((t * 0.7 + j / 4) % 1), a = t * 2 + j * 1.7;
          pen.part(frame([spec.p[0] + Math.cos(a) * 0.6 * s0 + wind[0] * v * 4 * s0, spec.p[1] + (2 + v * 6) * s0,
                          spec.p[2] + Math.sin(a) * 0.6 * s0 + wind[1] * v * 4 * s0], 0),
                   'sph', [0, 0, 0], [0.22 * s0, 0.22 * s0, 0.22 * s0], spark, { m: 'neon', a: 1 - v });
        }
      }
    };
  });

  /* A sea of cloud drifting under the course: puffs of three spheres each
     sliding slowly downwind across a ``w`` by ``d`` box round ``p`` and
     wrapping round, thinning away at its edges, so the course floats over
     a moving white floor with the world below showing through the gaps. */
  Rigs.register('ss_cloudsea', function (spec) {
    var n = spec.n || 40, W = spec.w || 600, D = spec.d || 600, wind = spec.wind || [3, 1];
    var colour = spec.colour || '#ffffff', shade = spec.shade || '#e4ecf4', big = spec.size || 1;
    var puffs = [];
    for (var i = 0; i < n; i++) {
      puffs.push({ x: hash(i * 3.7 + 0.3) * W, z: hash(i * 5.3 + 1.1) * D, s: (14 + hash(i * 7.1) * 26) * big,
                   y: (hash(i * 2.3 + 4.0) - 0.5) * 10 });
    }
    return {
      radius: Math.max(W, D) + 600,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var q = puffs[i];
          var x = ((q.x + wind[0] * t) % W + W) % W - W / 2, z = ((q.z + wind[1] * t) % D + D) % D - D / 2;
          var edge = Math.min(W / 2 - Math.abs(x), D / 2 - Math.abs(z));
          var a = Math.max(0, Math.min(1, edge / 90));
          if (a <= 0.02) continue;
          var f = frame([spec.p[0] + x, spec.p[1] + q.y, spec.p[2] + z], hash(i * 1.3) * TAU);
          pen.part(f, 'sph', [0, 0, 0], [q.s * 1.6, q.s * 0.5, q.s], colour, { a: a });
          pen.part(f, 'sph', [q.s * 0.5, q.s * 0.12, q.s * 0.2], [q.s, q.s * 0.45, q.s * 0.8], colour, { a: a });
          pen.part(f, 'sph', [-q.s * 0.45, -q.s * 0.05, -q.s * 0.15], [q.s * 1.1, q.s * 0.38, q.s * 0.9], shade, { a: a });
        }
      }
    };
  });
  /* Snow falling: flakes drifting down through a ``w`` by ``h`` column
     round ``p``, swaying as they fall and blown along by ``wind``, each
     wrapping back to the top when it reaches the bottom. */
  Rigs.register('ss_snowfall', function (spec) {
    var n = spec.n || 60, W = spec.w || 60, H = spec.h || 40, wind = spec.wind || [1.5, 0.5];
    var flakes = [];
    for (var i = 0; i < n; i++) {
      flakes.push([hash(i * 1.7 + 0.2), hash(i * 2.9 + 1.3), hash(i * 4.1 + 2.7), 0.6 + hash(i * 5.3 + 0.9) * 0.8]);
    }
    return {
      radius: W + H + 60,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < n; i++) {
          var q = flakes[i];
          var v = ((q[1] - t * 2.4 * q[3] / H) % 1 + 1) % 1;
          var x = ((q[0] * W + wind[0] * t + Math.sin(t * 0.9 + i) * 1.2) % W + W) % W - W / 2;
          var z = ((q[2] * W + wind[1] * t + Math.cos(t * 0.7 + i) * 1.2) % W + W) % W - W / 2;
          var sz = 0.12 + 0.2 * q[3];
          pen.part(frame([spec.p[0] + x, spec.p[1] + v * H - H / 2, spec.p[2] + z], 0), 'sph', [0, 0, 0],
                   [sz, sz, sz], '#ffffff', { m: 'neon', a: 0.9 });
        }
      }
    };
  });
})(window);
