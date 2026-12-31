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
     pp_ripples   light drifting on water (or lava, or chocolate)
     pp_mover     anything at all that spins, swings, bobs or goes along a
                  path, its parts given by the map module
     pp_folk      somebody to stand, sit, talk or stroll in a scene
     pp_herd      animals about a field (static/js/game/fauna.js)
     pp_flock     birds, on their perches, on the water or on the wing

   PPRigs (window.PPRigs) holds the helpers: a person to stand in a scene
   (one of the map's mannequins, static/js/game/mannequin.js, with Prop
   Panic's own hats, props and kit), a bird, a flame, a puff of smoke, a
   twinkle, who is near (never a hider), a sound where it is heard.  HATS,
   PROPS, WEAR, WEATHER and FLOCKS are tables a place's own script may add
   to, under names of its own. */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, wander = Rigs.wander;
  var TAU = Math.PI * 2;

  // ============================================================ helpers
  /* The people in every place's scenes are the map's mannequins
     (static/js/game/mannequin.js): the avatar's own build, faceless, in the
     mannequin's own colours.  What each of them is doing is said with a
     hat, a little kit and a prop in the hand -- a toque and a frying pan,
     a fire helmet and an air tank, a crown -- and with how they stand and
     move, never with a skin, a face or an outfit.

       person(pen, f, o)   Mannequin.draw with Prop Panic's own wardrobe:
                           ``o.hat`` / ``o.hold`` / ``o.holdL`` may also name
                           one of HATS / PROPS below, and ``o.wear`` lists
                           the extra kit of WEAR ({k, c} or a name) put on
                           after the body is drawn.  Returns the figure's
                           frames (Mannequin.draw), or null without it.
       stride(d, amp)      the walk for ``d`` units covered: the legs step
                           exactly as far as the ground goes by
       seated(seat, o)     ``o`` sat on a seat ``seat`` high (thighs on it)
       tour(stops, t, v)   walking a round of stops, standing at each
       swayed(A, w, t)     the ground covered by x = A sin(w t)
       reach(f, o, p)      world point p in the trunk's coordinates (for
                           ``aimL`` / ``aimR``: a hand on a real handle)
       handAt(side, x, y)  the point (x, y, z) a straight arm reaches

     The trunk's coordinates for a hand (``aimL`` / ``aimR``): x to the
     figure's left, y up from the waist, z ahead; the shoulders are at
     (+-1.36, 1.98, 0) and a hand lands 1.9 from its shoulder. */
  function M() { return global.Mannequin; }
  var HATS = {}, PROPS = {}, WEAR = {};
  function person(pen, f, o) {
    var Mq = M();
    if (!Mq || !o) return null;
    var extra = null;
    if (typeof o.hat === 'string' && HATS[o.hat]) extra = { hat: HATS[o.hat] };
    if (typeof o.hold === 'string' && PROPS[o.hold]) (extra = extra || {}).hold = PROPS[o.hold];
    if (typeof o.holdL === 'string' && PROPS[o.holdL]) (extra = extra || {}).holdL = PROPS[o.holdL];
    if (extra) o = Mq.merge(o, extra);
    var fr = Mq.draw(pen, f, o);
    var wear = o.wear;
    if (fr && wear) {
      var B = Mq.body();
      for (var i = 0; i < wear.length; i++) {
        var w = typeof wear[i] === 'string' ? { k: wear[i] } : wear[i];
        if (WEAR[w.k] && (pen.near !== false || w.far)) WEAR[w.k](pen, B, fr, w.c, o);
      }
    }
    return fr;
  }
  /* The walk for ``d`` units of ground: a stride of swing ``amp`` covers
     8 sin(amp) a cycle (two steps of a 2.0 leg), so the feet never skate. */
  function stride(d, amp) {
    amp = amp || 0.5;
    var Mq = M();
    return Mq ? Mq.walk(d / (8 * Math.sin(amp)) * TAU, amp) : {};
  }
  function seated(seat, o) {
    var out = { sit: 'chair', seat: seat };
    if (o) for (var k in o) if (o.hasOwnProperty(k)) out[k] = o[k];
    return out;
  }
  /* Somebody going round ``stops`` at ``v`` units a second -- each stop
     {p, face, dwell}: they walk to it, turn to ``face`` (a yaw; null keeps
     the way they came) and stand ``dwell`` seconds, then turn and go on to
     the next (round again with ``loop``, else back the way they came).
     A pure function of the clock.  Returns {p, yaw, moving, s (the ground
     covered, for the stride), at (the stop they stand at), wait, left,
     turning (0..1, for a step or two while they turn)}. */
  function tour(stops, t, v, loop) {
    var seq = loop ? stops : stops.concat(stops.slice(1, -1).reverse());
    var n = seq.length, legs = [], total = 0, len = 0, i;
    for (i = 0; i < n; i++) {
      var a = seq[i], b = seq[(i + 1) % n];
      var L = Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]);
      legs.push({ a: a, b: b, L: L, walk: L / v, dwell: a.dwell || 0,
                  heading: L > 1e-6 ? Math.atan2(b.p[0] - a.p[0], b.p[2] - a.p[2]) : (a.face || 0) });
      total += (a.dwell || 0) + L / v;
      len += L;
    }
    var cyc = Math.floor(t / total), k = t - cyc * total, s = cyc * len;
    for (i = 0; i < n; i++) {
      var g = legs[i], came = legs[(i - 1 + n) % n].heading;
      var face = g.a.face === null || g.a.face === undefined ? came : g.a.face;
      if (k < g.dwell) {
        var tin = Math.min(0.7, g.dwell / 2), into = smoothK(k / tin), out = smoothK((k - g.dwell + tin) / tin);
        var yaw = out > 0 ? turnTo(face, g.heading, out) : turnTo(came, face, into);
        var turning = Math.max(into < 1 ? Math.abs(wrapA(face - came)) : 0, out > 0 ? Math.abs(wrapA(g.heading - face)) : 0);
        return { p: g.a.p.slice(), yaw: yaw, moving: false, s: s, at: g.a, wait: k, left: g.dwell - k,
                 turning: (into < 1 || out > 0) ? Math.min(1, turning) : 0 };
      }
      k -= g.dwell;
      if (k < g.walk) {
        var u = k / g.walk;
        return { p: [g.a.p[0] + (g.b.p[0] - g.a.p[0]) * u, g.a.p[1] + (g.b.p[1] - g.a.p[1]) * u,
                     g.a.p[2] + (g.b.p[2] - g.a.p[2]) * u], yaw: g.heading, moving: true, s: s + k * v,
                 at: null, wait: 0, left: 0, turning: 0 };
      }
      k -= g.walk;
      s += g.L;
    }
    return { p: seq[0].p.slice(), yaw: seq[0].face || 0, moving: false, s: s, at: seq[0], wait: 0, left: 0, turning: 0 };
  }
  /* The figure's trunk frame for pose ``o`` drawn at ``f`` (as
     Mannequin.draw builds it), and a world point in that trunk's own
     coordinates -- the ones ``aimL`` / ``aimR`` take -- so a hand can be
     put on a handlebar, a key, a pole, a rung where it really is. */
  function trunkFrame(f, o) {
    var Mq = M(), B = Mq.body();
    var g = o.scale && o.scale !== 1 ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
    var waist = B.waist + (o.bob || 0);
    if (o.sit === 'astride') waist = (o.seat || 0) + 0.32 + (o.bob || 0);
    else if (o.sit) {
      var e = smoothK(o.sitK === undefined ? 1 : o.sitK), deep = B.leg.size[2] / 2;
      var sw = o.sit === 'chair' ? (o.seat === undefined ? 1.2 : o.seat) + deep : deep + (o.seat || 0);
      waist += (sw - waist) * e;
    }
    var P = child(g, [0, waist, 0], 0, o.hipTurn || 0, 0);
    return child(P, [0, 0, 0], o.lean || 0, o.twist || 0, o.sway || 0);
  }
  function reach(f, o, p) {
    var T = trunkFrame(f, o);
    var l = Rigs.local(T, [p[0] - T.p[0], p[1] - T.p[1], p[2] - T.p[2]]);
    return [l[0] / T.s, l[1] / T.s, l[2] / T.s];
  }
  /* A hand at (x, y) in front of the trunk, exactly at the end of the
     straight arm (the arms have no elbows): the z that puts it there. */
  function handAt(side, x, y, back) {
    var dx = x - side * 1.36, dy = y - 1.98, r = 1.9 * 1.9 - dx * dx - dy * dy;
    var z = r > 0 ? Math.sqrt(r) : 0;
    return [x, y, back ? -z : z];
  }
  function smoothK(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
  function wrapA(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
  function turnTo(a, b, k) { return a + wrapA(b - a) * k; }
  /* The ground covered by x = A sin(w t) (a back-and-forth), for a stride
     that keeps stepping forward whichever way they face. */
  function swayed(A, w, t) {
    var th = w * t, m = Math.floor((th + Math.PI / 2) / Math.PI);
    return Math.abs(A) * (2 * m + (m % 2 ? -1 : 1) * Math.sin(th));
  }
  function shade(c, k) { var Mq = M(); return Mq ? Mq.shade(c, k) : c; }
  function place(pen, f, t, at, k, c, anchor, o) { var Mq = M(); if (Mq) Mq.place(pen, f, t, at, k, c, anchor, o); }

  // ---------------------------------------------------------------- hats
  /* Drawn on ``top``, a frame on the crown of the head (y up, z the way the
     face looks).  The head is 1.46 across, 1.40 deep and 1.28 tall below
     it; anything that goes round it is at least 1.85 across. */
  // the wizard's and the witch's: a broad brim and a tall cone, its tip
  // flopping back
  function pointed(c, band, buckle) {
    return function (pen, f) {
      pen.part(f, 'cyl', [0, -0.3, 0], [2.8, 0.08, 2.8], shade(c, -0.1));
      pen.part(f, 'cone', [0, 0.85, -0.05], [1.92, 2.3, 1.92], c);
      pen.part(child(f, [0, 1.85, -0.12], -0.55, 0, 0), 'cone', [0, 0.32, 0], [0.62, 0.8, 0.62], c);
      pen.part(f, 'cyl', [0, -0.16, 0], [1.96, 0.24, 1.96], band);
      if (buckle && pen.near !== false) pen.part(f, 'box', [0, -0.16, 0.98], [0.36, 0.3, 0.05], buckle, { m: 'metal' });
    };
  }
  HATS.wizard = function (pen, f, o) { pointed(o.hatColour || '#3a2a6a', o.band || '#d8b84a')(pen, f); };
  HATS.witch = function (pen, f, o) { pointed(o.hatColour || '#1a1a20', o.band || '#5a2a6a', '#d8c870')(pen, f); };
  // a king's: a gold band of points round a velvet cap, a jewel at the front
  HATS.crown = function (pen, f, o) {
    var g = o.hatColour || '#e0b040';
    pen.part(f, 'sph', [0, 0.06, 0], [1.8, 0.62, 1.74], o.band || '#8a1a2a');
    pen.part(f, 'cyl', [0, -0.16, 0], [1.94, 0.5, 1.88], g, { m: 'metal' });
    for (var k = 0; k < 8; k++) {
      var a = k / 8 * TAU;
      pen.part(f, 'cone', [Math.sin(a) * 0.9, 0.24, Math.cos(a) * 0.87], [0.3, 0.38, 0.3], g, { m: 'metal' });
    }
    if (pen.near !== false) pen.part(f, 'sph', [0, -0.16, 0.95], [0.24, 0.24, 0.1], '#c8202a', { m: 'glass' });
  };
  // a queen's (or a lady's): a gold band with its point at the front
  HATS.tiara = function (pen, f, o) {
    var g = o.hatColour || '#e0b040';
    pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.12, 1.5], g, { m: 'metal' });
    pen.part(f, 'cone', [0, -0.02, 0.72], [0.36, 0.5, 0.08], g, { m: 'metal' });
    pen.part(f, 'cone', [0.3, -0.12, 0.7], [0.22, 0.3, 0.06], g, { m: 'metal', ry: -0.4 });
    pen.part(f, 'cone', [-0.3, -0.12, 0.7], [0.22, 0.3, 0.06], g, { m: 'metal', ry: 0.4 });
    if (pen.near !== false) pen.part(f, 'sph', [0, -0.12, 0.76], [0.16, 0.16, 0.08], o.band || '#4ab0e8', { m: 'glass' });
  };
  // a bonnet: the crown over the back of the head, its brim round the face,
  // the ribbons
  HATS.bonnet = function (pen, f, o) {
    var c = o.hatColour || '#f0e4d0';
    pen.part(f, 'sph', [0, -0.2, -0.4], [1.98, 1.34, 1.62], c);
    pen.part(f, 'torus', [0, -0.56, 0.42], [2.02, 0.3, 2.02], shade(c, -0.06), { rx: Math.PI / 2 - 0.35 });
    if (pen.near !== false) {
      pen.part(f, 'box', [0.62, -1.28, 0.32], [0.08, 0.7, 0.14], o.band || '#c84a6a', { rz: 0.2 });
      pen.part(f, 'box', [-0.62, -1.28, 0.32], [0.08, 0.7, 0.14], o.band || '#c84a6a', { rz: -0.2 });
    }
  };
  // a firefighter's: the dome and its comb, the long brim behind, the
  // leather shield at the front with its number
  HATS.fire = function (pen, f, o) {
    var c = o.hatColour || '#1c1c20';
    place(pen, f, 'hemi', [0, -0.24, 0], [1.72, 1.9, 1.8], c, [0, 0, 0]);
    pen.part(f, 'cyl', [0, -0.3, -0.32], [2.3, 0.1, 2.9], shade(c, -0.1));
    pen.part(f, 'rbox', [0, 0.62, -0.05], [0.18, 0.2, 1.5], shade(c, 0.1));
    pen.part(f, 'rbox', [0, 0.1, 0.92], [0.78, 0.86, 0.08], o.band || '#d0a048', { rx: -0.3, m: 'metal' });
    if (pen.near !== false) pen.part(f, 'box', [0, 0.1, 0.97], [0.3, 0.4, 0.04], '#c8241e', { rx: -0.3 });
  };
  // a space helmet: the glass bubble and its collar
  HATS.bubble = function (pen, f, o) {
    pen.part(f, 'sph', [0, -0.6, 0], [2.5, 2.42, 2.5], '#cfe8ff', { m: 'glass', a: 0.28 });
    pen.part(f, 'cyl', [0, -1.46, 0], [2.24, 0.26, 1.7], o.band || '#d8dce2', { m: 'metal' });
    if (pen.near !== false) pen.part(f, 'box', [0.85, -0.2, 0.62], [0.1, 0.5, 0.1], '#d8dce2', { m: 'metal' });
  };
  // a spacesuit's: a white bubble with its gold visor down
  HATS.eva = function (pen, f, o) {
    pen.part(f, 'sph', [0, -0.6, 0], [2.5, 2.42, 2.5], o.hatColour || '#f2f2f0');
    pen.part(f, 'sph', [0, -0.62, 0.36], [2.0, 1.66, 1.96], '#e0a020', { m: 'metal' });
    pen.part(f, 'cyl', [0, -1.46, 0], [2.3, 0.3, 1.76], '#c8ccd2', { m: 'metal' });
  };
  // the head chef's toque, taller than the brigade's
  HATS.toque = function (pen, f, o) {
    var c = o.hatColour || '#fbfbf8';
    pen.part(f, 'cyl', [0, 0.36, 0], [1.88, 1.36, 1.82], c);
    pen.part(f, 'sph', [0, 1.2, 0], [2.24, 1.1, 2.16], c);
    pen.part(f, 'cyl', [0, -0.22, 0], [1.9, 0.18, 1.84], shade(c, -0.06));
  };
  // a soft cloth cap with a short peak: a newsboy, a cabbie, a farmhand
  HATS.flatcap = function (pen, f, o) {
    var c = o.hatColour || '#6a6050';
    pen.part(f, 'sph', [0, -0.1, 0.06], [1.98, 0.66, 1.96], c);
    pen.part(f, 'rbox', [0, -0.34, 0], [1.58, 0.2, 1.52], shade(c, -0.1));
    pen.part(f, 'rbox', [0, -0.3, 0.96], [1.3, 0.08, 0.56], shade(c, -0.15), { rx: 0.12 });
    if (pen.near !== false) pen.part(f, 'sph', [0, 0.22, 0.06], [0.2, 0.1, 0.2], shade(c, -0.2));
  };
  // the constable's tall helmet, its rim and its star
  HATS.bobby = function (pen, f, o) {
    var c = o.hatColour || '#1a2440';
    pen.part(f, 'cyl', [0, -0.28, 0], [1.94, 0.44, 1.88], c);
    pen.part(f, 'sph', [0, 0.32, -0.04], [1.9, 1.9, 1.86], c);
    pen.part(f, 'cyl', [0, -0.48, 0], [2.14, 0.08, 2.08], shade(c, -0.15));
    pen.part(f, 'sph', [0, 1.28, -0.04], [0.3, 0.2, 0.3], o.band || '#d0a048', { m: 'metal' });
    if (pen.near !== false) pen.part(f, 'rbox', [0, 0.05, 0.94], [0.4, 0.46, 0.06], o.band || '#d0a048', { rx: -0.2, m: 'metal' });
  };
  // a devil's horns, for the actor coming up through the star trap
  HATS.horns = function (pen, f, o) {
    var c = o.hatColour || '#7a1012';
    pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.16, 1.5], c);
    pen.part(f, 'cone', [0.46, 0.22, 0.12], [0.34, 0.8, 0.34], c, { rz: -0.4, rx: 0.15 });
    pen.part(f, 'cone', [-0.46, 0.22, 0.12], [0.34, 0.8, 0.34], c, { rz: 0.4, rx: 0.15 });
  };
  HATS.swimcap = function (pen, f, o) {
    place(pen, f, 'hemi', [0, -0.48, 0], [1.88, 1.6, 1.84], o.hatColour || '#f4d040', [0, 0, 0]);
  };
  // a headset: the band over the crown, the cups, the boom at the mouth
  HATS.headset = function (pen, f, o) {
    var c = o.hatColour || '#2a2a30';
    pen.part(f, 'rbox', [0, 0.03, 0], [1.62, 0.1, 0.2], c);
    pen.part(f, 'rbox', [0.79, -0.3, 0], [0.1, 0.66, 0.2], c);
    pen.part(f, 'rbox', [-0.79, -0.3, 0], [0.1, 0.66, 0.2], c);
    pen.part(f, 'cyl', [0.8, -0.66, 0], [0.5, 0.18, 0.5], c, { rz: Math.PI / 2 });
    pen.part(f, 'cyl', [-0.8, -0.66, 0], [0.5, 0.18, 0.5], c, { rz: Math.PI / 2 });
    if (pen.near !== false) {
      pen.part(f, 'box', [-0.62, -0.86, 0.42], [0.06, 0.06, 0.9], c, { ry: 0.42, rx: 0.2 });
      pen.part(f, 'sph', [-0.42, -0.98, 0.84], [0.16, 0.14, 0.16], '#3a3a40');
    }
  };
  // the soda fountain's paper hat, fore and aft
  HATS.paper = function (pen, f, o) {
    var c = o.hatColour || '#f6f6f2';
    pen.part(f, 'rbox', [0, -0.32, 0], [1.56, 0.2, 1.5], c);
    pen.part(f, 'wedge', [0, 0.02, 0], [0.92, 0.5, 1.56], c, { rz: 0 });
    pen.part(f, 'wedge', [0, 0.02, 0], [0.92, 0.5, 1.56], shade(c, -0.05), { ry: Math.PI });
    if (pen.near !== false) pen.part(f, 'box', [0, -0.32, 0.76], [0.5, 0.14, 0.04], o.band || '#d8302a');
  };
  // a waitress's little starched cap
  HATS.waitress = function (pen, f, o) {
    var c = o.hatColour || '#fbfbf8';
    pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.14, 1.5], o.band || '#f07aa8');
    pen.part(f, 'rbox', [0, -0.08, 0.42], [1.2, 0.4, 0.12], c, { rx: -0.35 });
  };
  // a straw boater with a flower in its band (the flower seller)
  HATS.flowers = function (pen, f, o) {
    var Mq = M();
    if (Mq) Mq.HATS.boater(pen, f, { hatColour: o.hatColour || '#e8d49a', band: o.band || '#2a6a3a' });
    if (pen.near !== false) {
      pen.part(f, 'sph', [0.66, 0.18, 0.62], [0.34, 0.3, 0.34], '#d8243a');
      pen.part(f, 'sph', [0.86, 0.14, 0.4], [0.28, 0.26, 0.28], '#f4f0f0');
    }
  };
  // a station cap: a ball cap in the station's navy with its red badge
  HATS.station = function (pen, f, o) {
    var Mq = M();
    if (Mq) Mq.HATS.cap(pen, f, { hatColour: o.hatColour || '#24304a', band: o.band || '#1a2238', backwards: o.backwards });
    if (pen.near !== false && !o.backwards) pen.part(f, 'box', [0, -0.08, 0.9], [0.4, 0.34, 0.06], '#c8241e', { rx: -0.35 });
  };

  // --------------------------------------------------------------- props
  /* Things held, each on a level frame at the hand: y up, z the way the
     trunk faces, the origin where the fingers close; ``side`` is -1 for the
     right hand, 1 for the left. */
  function glassware(pen, h, colour, flute) {
    pen.part(h, 'cyl', [0, 0.1, 0.24], [0.08, 0.5, 0.08], '#e8f4ff', { m: 'glass', a: 0.6 });
    pen.part(h, 'cone', [0, 0.62, 0.24], flute ? [0.3, 0.6, 0.3] : [0.46, 0.5, 0.46], '#e8f4ff', { m: 'glass', a: 0.45, rx: Math.PI });
    pen.part(h, 'cone', [0, 0.56, 0.24], flute ? [0.22, 0.42, 0.22] : [0.34, 0.3, 0.34], colour, { m: 'glass', a: 0.85, rx: Math.PI });
  }
  PROPS.wine = function (pen, h, o) { glassware(pen, h, o.propColour || '#8a1a2a'); };
  PROPS.flute = function (pen, h, o) { glassware(pen, h, o.propColour || '#f0d070', true); };
  PROPS.tankard = function (pen, h, o, side) {
    var c = o.propColour || '#a8a8b0';
    pen.part(h, 'cyl', [0, 0.2, 0.32], [0.56, 0.8, 0.56], c, { m: 'metal' });
    pen.part(h, 'cyl', [0, 0.6, 0.32], [0.5, 0.1, 0.5], '#f8f0d8');
    pen.part(h, 'torus', [-side * 0.3, 0.2, 0.32], [0.36, 0.08, 0.36], c, { m: 'metal', rz: Math.PI / 2 });
  };
  PROPS.fork = function (pen, h) {
    pen.part(h, 'box', [0, 0.3, 0.14], [0.06, 0.72, 0.06], '#c8ccd2', { m: 'metal' });
    pen.part(h, 'box', [0, 0.7, 0.14], [0.2, 0.18, 0.04], '#c8ccd2', { m: 'metal' });
  };
  // a tray high on the fingertips, a silver cloche on it
  PROPS.cloche = function (pen, h) {
    pen.part(h, 'cyl', [0, 0.12, 0.2], [2.4, 0.08, 2.4], '#d8dce2', { m: 'metal' });
    pen.part(h, 'hemi', [0, 0.16, 0.2], [1.6, 0.9, 1.6], '#e8ecf0', { m: 'metal' });
    pen.part(h, 'sph', [0, 1.06, 0.2], [0.24, 0.24, 0.24], '#e8ecf0', { m: 'metal' });
  };
  PROPS.glasses = function (pen, h) {
    pen.part(h, 'cyl', [0, 0.12, 0.2], [2.4, 0.08, 2.4], '#d8dce2', { m: 'metal' });
    for (var g = 0; g < 3; g++) {
      var sub = child(h, [Math.cos(g * 2.1) * 0.6, 0.12, 0.2 + Math.sin(g * 2.1) * 0.6], 0, 0, 0);
      glassware(pen, child(sub, [0, 0.05, -0.24], 0, 0, 0), '#f0d070', true);
    }
  };
  // a frying pan held out level
  PROPS.pan = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.36], [0.2, 0.14, 0.9], '#2a2a2e');
    pen.part(h, 'cyl', [0, 0.02, 1.4], [1.4, 0.26, 1.4], '#2a2a2e', { m: 'metal' });
  };
  // a crepe pan: flat, wide
  PROPS.crepe = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.36], [0.2, 0.14, 0.9], '#2a2a2e');
    pen.part(h, 'cyl', [0, 0.02, 1.5], [1.6, 0.14, 1.6], '#2a2a2e', { m: 'metal' });
  };
  // a wooden spoon, its bowl down in the pot
  PROPS.spoon = function (pen, h) {
    pen.part(h, 'box', [0, -0.6, 0.3], [0.14, 2.0, 0.14], '#8a6a44', { rx: 0.25 });
    pen.part(h, 'sph', [0, -1.55, 0.55], [0.36, 0.2, 0.46], '#8a6a44');
  };
  // a tasting spoon, its bowl up
  PROPS.taster = function (pen, h) {
    pen.part(h, 'box', [0, 0.36, 0.2], [0.1, 0.9, 0.1], '#c8ccd2', { m: 'metal' });
    pen.part(h, 'sph', [0, 0.86, 0.24], [0.36, 0.16, 0.36], '#c8ccd2', { m: 'metal' });
  };
  PROPS.knife = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.3], [0.14, 0.2, 0.6], '#2a2a2a');
    pen.part(h, 'box', [0, -0.06, 1.05], [0.04, 0.36, 1.0], '#d8dce2', { m: 'metal' });
  };
  PROPS.baguette = function (pen, h) {
    pen.part(h, 'capsule', [0, 0.1, 0.5], [0.46, 2.4, 0.46], '#c8862a', { rx: Math.PI / 2, rz: 0.5 });
  };
  // a wicker basket on the arm, bread and greens in it
  PROPS.basket = function (pen, h) {
    pen.part(h, 'box', [0, -0.6, 0.2], [1.1, 0.7, 0.8], '#a07a52');
    pen.part(h, 'torus', [0, -0.25, 0.2], [0.9, 0.06, 0.9], '#8a6440', { rx: Math.PI / 2 });
    pen.part(h, 'capsule', [0.2, -0.05, 0.2], [0.3, 1.6, 0.3], '#c8862a', { rx: 0.3 });
    pen.part(h, 'sph', [-0.25, -0.2, 0.25], [0.4, 0.36, 0.4], '#6aa03a');
  };
  PROPS.shaker = function (pen, h) {
    pen.part(h, 'cyl', [0, 0.3, 0.2], [0.6, 1.2, 0.6], '#d8dce2', { m: 'metal' });
    pen.part(h, 'cone', [0, 1.1, 0.2], [0.5, 0.45, 0.5], '#d8dce2', { m: 'metal' });
  };
  PROPS.rag = function (pen, h, o) {
    pen.part(h, 'rbox', [0, 0, 0.26], [0.7, 0.24, 0.62], o.propColour || '#f4f4f4');
  };
  PROPS.sponge = function (pen, h) {
    pen.part(h, 'rbox', [0, 0, 0.3], [0.8, 0.5, 0.6], '#f2d23a');
  };
  PROPS.newspaper = function (pen, h, o, side) {
    pen.part(h, 'box', [-side * 0.1, 0.4, 0.22], [1.0, 1.4, 0.06], '#ece8dc', { ry: side * 0.15 });
    if (pen.near !== false) pen.part(h, 'box', [-side * 0.1, 0.86, 0.26], [0.84, 0.24, 0.02], '#2a2a2a', { ry: side * 0.15 });
  };
  // a newsboy's bundle of papers under the arm
  PROPS.papers = function (pen, h) {
    pen.part(h, 'box', [0, 0.2, 0.1], [0.5, 1.2, 1.0], '#e8e0c8');
    pen.part(h, 'box', [0, 0.2, 0.1], [0.54, 0.12, 1.04], '#8a6a44');
  };
  PROPS.bowl = function (pen, h) {
    pen.part(h, 'cyl', [0, 0.12, 0.3], [1.1, 0.5, 1.1], '#f4f0e8');
    pen.part(h, 'cyl', [0, 0.38, 0.3], [0.9, 0.06, 0.9], '#8a2a14');
  };
  PROPS.palette = function (pen, h) {
    pen.part(h, 'cyl', [0, 0.05, 0.4], [1.3, 0.06, 1.0], '#c8a070');
    var cs = ['#c8342a', '#2a6ab8', '#f2c230', '#ffffff'];
    for (var i = 0; i < cs.length; i++) pen.part(h, 'cyl', [-0.36 + i * 0.24, 0.1, 0.4 + (i % 2) * 0.22], [0.16, 0.04, 0.16], cs[i]);
  };
  PROPS.brush = function (pen, h, o) {
    pen.part(h, 'box', [0, 0.1, 0.5], [0.06, 0.06, 1.0], '#8a6a44', { rx: 0.3 });
    pen.part(h, 'box', [0, 0.25, 1.0], [0.1, 0.1, 0.2], o.propColour || '#c8342a', { rx: 0.3 });
  };
  PROPS.rose = function (pen, h) {
    pen.part(h, 'box', [0, 0.4, 0.2], [0.06, 1.0, 0.06], '#3a7a3a');
    pen.part(h, 'sph', [0, 0.95, 0.2], [0.4, 0.4, 0.4], '#d8202a');
  };
  PROPS.bouquet = function (pen, h) {
    pen.part(h, 'cone', [0, 0.3, 0.2], [0.6, 1.0, 0.6], '#e8e0d0', { rx: Math.PI });
    var cs = ['#d8243a', '#f4f0f0', '#f2c230', '#d8243a', '#e870a0'];
    for (var i = 0; i < cs.length; i++) pen.part(h, 'sph', [Math.cos(i * 1.3) * 0.25, 0.95 + (i % 2) * 0.1, 0.2 + Math.sin(i * 1.3) * 0.25], [0.32, 0.3, 0.32], cs[i]);
  };
  // a foil, along the hand's z
  PROPS.sword = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.3], [0.7, 0.16, 0.16], '#e0b040', { m: 'metal' });
    pen.part(h, 'cyl', [0, 0, 0.4], [0.6, 0.06, 0.6], '#e0b040', { m: 'metal', rx: Math.PI / 2 });
    pen.part(h, 'box', [0, 0, 2.2], [0.08, 0.08, 3.4], '#d8d8e0', { m: 'metal' });
  };
  PROPS.skull = function (pen, h) {
    pen.part(h, 'sph', [0, 0.5, 0.36], [0.86, 0.96, 0.9], '#f0ead8');
    pen.part(h, 'box', [-0.17, 0.56, 0.8], [0.2, 0.2, 0.06], '#1a1a1a');
    pen.part(h, 'box', [0.17, 0.56, 0.8], [0.2, 0.2, 0.06], '#1a1a1a');
  };
  PROPS.baton = function (pen, h) {
    pen.part(h, 'box', [0, 0.1, 0.8], [0.05, 0.05, 1.5], '#f4f0e8', { rx: -0.3 });
  };
  PROPS.controller = function (pen, h, o, side) {
    pen.part(h, 'rbox', [side * 0.42, 0.1, 0.22], [1.1, 0.24, 0.5], '#2a2a2e');
  };
  PROPS.pail = function (pen, h, o) {
    pen.part(h, 'cyl', [0, -0.7, 0.12], [0.9, 0.9, 0.9], o.propColour || '#a8acb2', { m: 'metal' });
    pen.part(h, 'torus', [0, -0.25, 0.12], [0.86, 0.04, 0.86], '#8a8a8a', { m: 'metal', rx: Math.PI / 2 });
    pen.part(h, 'cyl', [0, -0.28, 0.12], [0.8, 0.06, 0.8], '#d8b860');
  };
  PROPS.apple = function (pen, h) {
    pen.part(h, 'sph', [0, 0.3, 0.22], [0.5, 0.5, 0.5], '#c8342a');
  };
  PROPS.needles = function (pen, h, o, side) {
    pen.part(h, 'box', [side * 0.3, 0.2, 0.3], [0.04, 0.04, 1.0], '#c8ccd2', { m: 'metal', ry: side * 0.6, rx: -0.4 });
  };
  PROPS.bowlingball = function (pen, h, o) {
    pen.part(h, 'sph', [0, -0.2, 0.3], [1.3, 1.3, 1.3], o.propColour || '#2a4ab8', o.glow ? { m: 'neon' } : { m: 'metal' });
  };
  PROPS.spatula = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.6], [0.08, 0.08, 1.1], '#2a2a2a');
    pen.part(h, 'box', [0, 0, 1.3], [0.5, 0.04, 0.5], '#c8ccd2', { m: 'metal' });
  };
  PROPS.clipboard = function (pen, h) {
    pen.part(h, 'box', [0, 0.3, 0.3], [1.1, 1.4, 0.08], '#8a6a3a', { rx: -0.4 });
    pen.part(h, 'box', [0, 0.32, 0.34], [0.96, 1.16, 0.02], '#f4f0e8', { rx: -0.4 });
    if (pen.near !== false) pen.part(h, 'box', [0, 0.36, 0.36], [0.6, 0.5, 0.02], '#c83a2a', { rx: -0.4 });
  };
  PROPS.loupe = function (pen, h) {
    pen.part(h, 'box', [0, 0.3, 0.2], [0.14, 0.7, 0.14], '#5a3a24');
    pen.part(h, 'cyl', [0, 0.9, 0.2], [0.8, 0.1, 0.8], '#cfe8ff', { rx: Math.PI / 2, m: 'glass', a: 0.6 });
    pen.part(h, 'torus', [0, 0.9, 0.2], [0.86, 0.08, 0.86], '#d0a048', { rx: Math.PI / 2, m: 'metal' });
  };
  PROPS.screwdriver = function (pen, h) {
    pen.part(h, 'box', [0, 0, 0.3], [0.14, 0.14, 0.5], '#c8342a');
    pen.part(h, 'box', [0, 0, 0.75], [0.04, 0.04, 0.5], '#c8ccd2', { m: 'metal' });
  };
  PROPS.lantern = function (pen, h) {
    pen.part(h, 'box', [0, -0.1, 0.2], [0.06, 0.4, 0.06], '#2a2a2a');
    pen.part(h, 'box', [0, -0.65, 0.2], [0.56, 0.7, 0.56], '#ffd890', { m: 'neon' });
    pen.part(h, 'box', [0, -0.25, 0.2], [0.64, 0.1, 0.64], '#2a2a2a');
  };
  PROPS.cocktail = function (pen, h, o) {
    pen.part(h, 'sph', [0, 0.3, 0.26], [0.6, 0.6, 0.6], o.propColour || '#ff5aa8', { m: 'neon', a: 0.8 });
  };

  // ---------------------------------------------------------------- wear
  /* Extra kit, put on the drawn figure's frames (``fr.trunk``, ``fr.pelvis``,
     ``fr.head``, ``fr.top``): each just proud of what it lies on. */
  WEAR.bowtie = function (pen, B, fr, c) {
    var T = fr.trunk, y = B.neck.y - 0.24, z = B.torso[0].size[2] / 2 + 0.04;
    pen.part(T, 'wedge', [0.17, y, z], [0.3, 0.24, 0.06], c || '#16161a', { rz: Math.PI / 2 });
    pen.part(T, 'wedge', [-0.17, y, z], [0.3, 0.24, 0.06], c || '#16161a', { rz: -Math.PI / 2 });
    pen.part(T, 'box', [0, y, z + 0.01], [0.1, 0.12, 0.06], c || '#16161a');
  };
  WEAR.pearls = function (pen, B, fr, c) {
    var T = fr.trunk, y = B.neck.y - 0.16;
    for (var k = 0; k < 9; k++) {
      var a = (k / 8 - 0.5) * 2.4;
      pen.part(T, 'sph', [Math.sin(a) * 0.5, y - Math.cos(a) * 0.18 + 0.1, 0.34 + Math.cos(a) * 0.22], [0.16, 0.16, 0.16], c || '#f4f0e8');
    }
  };
  // a cape from the shoulders, swinging a little
  WEAR.cape = function (pen, B, fr, c, o) {
    var T = fr.trunk, back = -B.torso[0].size[2] / 2;
    var sw = 0.12 + Math.sin((o.t || 0) * 1.7 + (o.seed || 0)) * 0.04;
    pen.part(child(T, [0, 1.98, back - 0.06], sw, 0, 0), 'box', [0, -1.7, -0.06], [2.3, 3.5, 0.1], c || '#16161a');
    pen.part(T, 'cyl', [0, 1.96, 0], [2.14, 0.16, 1.2], c || '#16161a');
  };
  // braces over the shoulders (a firefighter's, holding up the turnouts)
  WEAR.braces = function (pen, B, fr, c) {
    var T = fr.trunk, z = B.torso[0].size[2] / 2 + 0.03;
    for (var s = -1; s <= 1; s += 2) {
      pen.part(T, 'box', [s * 0.55, 1.0, z], [0.18, 2.0, 0.04], c || '#c8241e');
      pen.part(T, 'box', [s * 0.55, 1.0, -z], [0.18, 2.0, 0.04], c || '#c8241e');
      pen.part(T, 'box', [s * 0.55, 2.0, 0], [0.18, 0.04, B.torso[0].size[2] + 0.06], c || '#c8241e');
    }
  };
  // an air tank on its harness (a firefighter in full gear)
  WEAR.airtank = function (pen, B, fr, c) {
    var T = fr.trunk, back = -B.torso[0].size[2] / 2;
    pen.part(T, 'capsule', [0, 1.05, back - 0.36], [0.64, 1.7, 0.64], c || '#e8e8e0', { m: 'metal' });
    pen.part(T, 'rbox', [0, 1.05, back - 0.06], [1.1, 1.6, 0.12], '#2a2a2a');
    for (var s = -1; s <= 1; s += 2) pen.part(T, 'box', [s * 0.5, 1.4, B.torso[0].size[2] / 2 + 0.03], [0.2, 1.2, 0.05], '#2a2a2a');
  };
  // a cummerbund-and-sash: the ribbon of an order across the chest
  WEAR.sash = function (pen, B, fr, c) {
    var T = fr.trunk, w = B.torso[0].size;
    pen.part(T, 'box', [0, 1.0, w[2] / 2 + 0.04], [0.3, 2.4, 0.05], c || '#2a4ab8', { rz: 0.62 });
    pen.part(T, 'box', [0, 1.0, -w[2] / 2 - 0.04], [0.3, 2.4, 0.05], c || '#2a4ab8', { rz: -0.62 });
  };
  // a badge on the chest
  WEAR.badge = function (pen, B, fr, c) {
    pen.part(fr.trunk, 'rbox', [0.5, 1.45, B.torso[0].size[2] / 2 + 0.04], [0.34, 0.4, 0.05], c || '#d0a048', { m: 'metal' });
  };
  // a waist apron (a waiter's long one, a market trader's)
  WEAR.waistapron = function (pen, B, fr, c) {
    var P = fr.pelvis;
    pen.part(P, 'box', [0, -0.75, B.hips.size[2] / 2 + 0.06], [1.8, 1.9, 0.06], c || '#f2f0ea');
    pen.part(fr.trunk, 'box', [0, 0.12, 0], [B.torso[1].size[0] + 0.08, 0.14, B.torso[1].size[2] + 0.08], c || '#f2f0ea');
  };
  // reading glasses: clear lenses in a thin frame
  WEAR.specs = function (pen, B, fr, c) {
    var h = fr.head, y = B.head.y + 0.1, z = B.head.size[2] / 2 + 0.03;
    pen.part(h, 'torus', [-0.3, y, z], [0.42, 0.06, 0.42], c || '#8a6a3a', { rx: Math.PI / 2 });
    pen.part(h, 'torus', [0.3, y, z], [0.42, 0.06, 0.42], c || '#8a6a3a', { rx: Math.PI / 2 });
    pen.part(h, 'box', [0.74, y + 0.04, 0.1], [0.04, 0.05, 1.2], c || '#8a6a3a');
    pen.part(h, 'box', [-0.74, y + 0.04, 0.1], [0.04, 0.05, 1.2], c || '#8a6a3a');
  };
  // a clockmaker's loupe screwed in at one eye
  WEAR.eyeglass = function (pen, B, fr, c) {
    var h = fr.head, y = B.head.y + 0.1, z = B.head.size[2] / 2;
    pen.part(h, 'cyl', [0.3, y, z + 0.14], [0.4, 0.3, 0.4], c || '#d0a048', { rx: Math.PI / 2, m: 'metal' });
  };
  // goggles up on the brow (a pool, a garage)
  WEAR.goggles = function (pen, B, fr, c) {
    var h = fr.head, y = B.head.y + 0.1, z = B.head.size[2] / 2 + 0.04;
    pen.part(h, 'rbox', [0.3, y, z], [0.46, 0.3, 0.12], c || '#2ab0a8', { m: 'glass' });
    pen.part(h, 'rbox', [-0.3, y, z], [0.46, 0.3, 0.12], c || '#2ab0a8', { m: 'glass' });
    pen.part(h, 'rbox', [0, y, 0], [1.54, 0.12, 1.48], '#2a2a2e');
  };
  // a sweatband round the wrists and the brow (the gym)
  WEAR.wristbands = function (pen, B, fr, c) {
    for (var s in fr.arm) pen.part(fr.arm[s], 'rlimb', [0, -1.72, 0], [B.arm.size[0] + 0.08, 0.3, B.arm.size[2] + 0.08], c || '#f4f4f4');
  };
  // white gloves (a mime's, a doorman's): a cuff at the end of each arm
  WEAR.mitts = function (pen, B, fr, c) {
    for (var s in fr.arm) pen.part(fr.arm[s], 'rlimb', [0, -1.82, 0], [B.arm.size[0] + 0.06, 0.42, B.arm.size[2] + 0.06], c || '#fbfbf8');
  };
  // boxing gloves on both hands
  WEAR.gloves = function (pen, B, fr, c) {
    for (var s in fr.hand) pen.part(fr.hand[s], 'sph', [0, -0.05, 0.12], [1.0, 0.9, 1.1], c || '#c8241e');
  };
  /* A blocky body for the things here that are shaped like people but are
     not people: the chess automaton in Tock's attic (wooden), old Lucky's
     ghost on lane 10.  (Every person is a mannequin, above.) */
  function blocky(pen, f, o) {
    o = o || {};
    var skin = o.skin, shirt = o.shirt, legs = o.legs;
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
    var arms = o.arms || [-sw, sw];
    pen.part(child(g, [-1.5, by + 1.9, 0], arms[0], 0, 0), 'box', [0, -0.9, 0], [0.95, 2.0, 0.95], skin);
    pen.part(child(g, [1.5, by + 1.9, 0], arms[1], 0, 0), 'box', [0, -0.9, 0], [0.95, 2.0, 0.95], skin);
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

  /* Who is by ``p``, within ``far`` and on its level: {p, d, who} or null --
     for a rig that looks at whoever comes, purrs for them, opens for them.
     Another player's hider is never among them: a portrait whose eyes follow
     a teapot has told everybody about the teapot (``all`` asks for them
     too). */
  function nearest(ctx, p, far, dy, all) {
    var list = ctx && ctx.players ? ctx.players() || [] : [], best = null, bd = far || 1e9;
    for (var i = 0; i < list.length; i++) {
      var q = list[i];
      if (!q || !q.pos || (q.hider && !q.me && !all)) continue;
      var d = Math.hypot(q.pos[0] - p[0], q.pos[2] - p[2]);
      if (d < bd && Math.abs(q.pos[1] - p[1]) < (dy || 8)) { bd = d; best = q; }
    }
    return best ? { p: best.pos, d: bd, who: best } : null;
  }
  /* A sound at ``p``, if the viewer is within ``far`` of it to hear it. */
  function sound(ctx, name, p, volume, far) {
    var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
    if (!e || !ctx.sound || Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) > (far || 80)) return false;
    ctx.sound(name, p, volume || 1);
    return true;
  }

  global.PPRigs = { person: person, stride: stride, seated: seated, tour: tour, swayed: swayed, turnTo: turnTo,
                    wrap: wrapA, smooth: smoothK, reach: reach, trunkFrame: trunkFrame, handAt: handAt,
                    HATS: HATS, PROPS: PROPS, WEAR: WEAR, nearest: nearest, sound: sound,
                    blocky: blocky, bird: bird, flame: flame, puff: puff, twinkle: twinkle, TAU: TAU };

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

  global.PPRigs.WEATHER = WEATHER;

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
  global.PPRigs.FLOCKS = FLOCKS;

  Rigs.register('pp_birds', function (spec, ctx) {
    var look = FLOCKS[spec.bird || 'crow'] || FLOCKS.crow;
    var n = spec.n || 6, r = spec.r || 30, scare = 0;
    return {
      radius: r + 40,
      blocks: !!spec.blocks,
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

  // ================================================== water, and its like
  /* Light on a flat surface: glints that drift with the ``flow`` and fade.
     area_rect; n; size; colour or colours; a; glow (it lights itself: lava,
     neon, molten sugar); flow [vx, vz]. */
  Rigs.register('pp_ripples', function (spec) {
    var A = spec.area_rect || [spec.p[0] - 10, spec.p[0] + 10, spec.p[2] - 10, spec.p[2] + 10];
    var n = spec.n || 24, size = spec.size || 2.6, flow = spec.flow || [0.8, 0.3];
    var colours = spec.colours || [spec.colour || '#eaf6ff'], a = spec.a === undefined ? 0.45 : spec.a;
    var yaw = Math.atan2(flow[0], flow[1]) + Math.PI / 2;
    return {
      at: [(A[0] + A[1]) / 2, spec.p[1], (A[2] + A[3]) / 2],
      radius: Math.max(A[1] - A[0], A[3] - A[2]) / 2 + 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < n; i++) {
          var life = 2.4 + hash(i * 3.7) * 2.6, tt = t / life + hash(i * 1.3), k = tt - Math.floor(tt), born = Math.floor(tt);
          var x = A[0] + (A[1] - A[0]) * hash(i * 7.1 + born * 0.37) + flow[0] * k * life;
          var z = A[2] + (A[3] - A[2]) * hash(i * 5.9 + born * 0.61) + flow[1] * k * life;
          if (x < A[0] || x > A[1] || z < A[2] || z > A[3]) continue;
          var up = Math.sin(k * Math.PI), w = size * (0.5 + hash(i * 2.3)) * (0.4 + 0.6 * up);
          pen.r.pushRaw('box', x, spec.p[1] + 0.03, z, 0, yaw, 0, w, 0.03, 0.14 + w * 0.05,
                        Rigs.rgb(colours[i % colours.length]), a * up, 0, spec.glow ? 2 : 0, 0, null);
        }
      }
    };
  });

  // ================================================= anything that moves
  /* Something the map module drew (``parts``: the catalogue's B, C, S, K...,
     in a frame of their own, standing on y 0) and says how it moves:

       spin     [rx, ry, rz], turns a second
       swing    [angle, seconds, axis]: to and fro, 'z' unless it says
       bob      [height, seconds]
       path_path, speed   along these points, facing the way it goes (unless
                ``face`` is false), stopping ``wait`` seconds at the end;
                ``loop`` goes round, otherwise it comes back
       phase    seconds out of step with the next one like it
       size     scale; far: how far off it is still drawn (240) */
  function along(pts, t, v, loop, wait) {
    var legs = [], len = 0, n = pts.length;
    for (var i = 0; i + 1 < n + (loop ? 1 : 0); i++) {
      var a = pts[i], b = pts[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      if (L > 1e-6) { legs.push([a, b, L]); len += L; }
    }
    if (!legs.length) return { p: pts[0], yaw: 0, moving: false };
    var one = len / v + (wait || 0), cyc = loop ? one : one * 2, k = ((t % cyc) + cyc) % cyc;
    var back = !loop && k >= one, s = Math.min(len, (back ? k - one : k) * v), moving = s < len;
    if (back) s = len - s;
    for (i = 0; i < legs.length; i++) {
      if (s <= legs[i][2] || i === legs.length - 1) {
        var g = legs[i], u = Math.min(1, s / g[2]), sg = back ? -1 : 1;
        return { p: [g[0][0] + (g[1][0] - g[0][0]) * u, g[0][1] + (g[1][1] - g[0][1]) * u, g[0][2] + (g[1][2] - g[0][2]) * u],
                 yaw: Math.atan2((g[1][0] - g[0][0]) * sg, (g[1][2] - g[0][2]) * sg), moving: moving };
      }
      s -= legs[i][2];
    }
    return { p: pts[0], yaw: 0, moving: false };
  }
  global.PPRigs.along = along;
  /* The catalogue's parts (a thing drawn in its own frame) drawn at ``f``. */
  function things(pen, f, parts) {
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      pen.part(f, p.t, p.p, p.s, p.c, { ry: (p.turn || 0) * Math.PI / 2, m: p.m, dec: p.dec, dw: p.dw, a: p.a });
    }
  }
  global.PPRigs.things = things;

  Rigs.register('pp_mover', function (spec) {
    var parts = spec.parts || [], spin = spec.spin, swing = spec.swing, bob = spec.bob, pts = spec.path_path;
    var far = spec.far || 240, here = spec.p.slice();
    return {
      at: here,
      radius: spec.radius || 30,
      draw: function (pen, t) {
        t += spec.phase || 0;
        var p = spec.p, yaw = spec.yaw || 0;
        if (pts && pts.length > 1) {
          var on = along(pts, t, spec.speed || 6, spec.loop, spec.wait);
          p = on.p;
          if (spec.face !== false) yaw = on.yaw;
        }
        here[0] = p[0]; here[1] = p[1]; here[2] = p[2];
        if (pen.away && pen.away(p) > far) return;
        var f = frame([p[0], p[1] + (bob ? Math.sin(t / bob[1] * TAU) * bob[0] : 0), p[2]], yaw, spec.size || 1);
        if (swing) {
          var a = Math.sin(t / swing[1] * TAU) * swing[0], ax = swing[2] || 'z';
          f = child(f, [0, 0, 0], ax === 'x' ? a : 0, ax === 'y' ? a : 0, ax === 'z' ? a : 0);
        }
        if (spin) f = child(f, [0, 0, 0], spin[0] * t * TAU, spin[1] * t * TAU, spin[2] * t * TAU);
        things(pen, f, parts);
      }
    };
  });

  // ================================================== somebody in a scene
  /* One of the map's mannequins, said in the map module alone:

       does     'idle', 'talk', 'sip', 'cheer', 'clap', 'wave', 'look'
       seat     sat on something this high (else on their feet)
       hat hatColour band kit wear hold holdL holdColour scale   what they
                are, as Mannequin.draw and the tables above name things
       path_path, speed, dwell, loop   strolling a round of points, standing
                ``dwell`` seconds at each
       seed     so that no two of them move as one

     (Somebody at work with their hands -- a cook, a pianist -- is a rig of
     the place's own: PPRigs.person, with ``aimL`` and ``aimR``.) */
  Rigs.register('pp_folk', function (spec) {
    var seed = spec.seed || Math.round(hash(spec.p[0] * 0.7 + spec.p[2] * 1.3) * 97), pts = spec.path_path;
    var stops = pts && pts.length > 1 ? pts.map(function (p) { return { p: p, face: null, dwell: spec.dwell === undefined ? 3 : spec.dwell }; }) : null;
    var here = spec.p.slice();
    var looks = { hat: spec.hat, hatColour: spec.hatColour, band: spec.band, kit: spec.kit, wear: spec.wear, hold: spec.hold,
                  holdL: spec.holdL, holdColour: spec.holdColour, holdColourL: spec.holdColourL, scale: spec.scale, seed: seed };
    Object.keys(looks).forEach(function (k) { if (looks[k] === undefined) delete looks[k]; });
    return {
      at: here,
      radius: 20,
      draw: function (pen, t) {
        var Mq = M();
        if (!Mq || !pen.near || (pen.away && pen.away(here) > 190)) return;
        var o = Mq.idle(t, seed), at = null, does = spec.does || 'idle';
        if (stops) {
          at = tour(stops, t + seed * 7.3, spec.speed || 3, spec.loop);
          here[0] = at.p[0]; here[1] = at.p[1]; here[2] = at.p[2];
          if (at.moving) o = stride(at.s, 0.42);
          else if (at.turning) o = Mq.merge(o, Mq.walk(at.wait * 8, 0.14));
        } else if (spec.seat !== undefined) {
          o = Mq.merge(o, seated(spec.seat, { ll: 0, rl: 0 }));
        }
        if (!at || !at.moving) {
          if (does === 'talk') o = Mq.merge(o, Mq.talk(t, seed));
          else if (does === 'sip') o = Mq.merge(o, Mq.sip(t, seed));
          else if (does === 'cheer') o = Mq.merge(o, spec.seat !== undefined ? { la: -2.7 + Math.sin(t * 6 + seed) * 0.3, ra: -2.7 - Math.sin(t * 6 + seed) * 0.3 } : Mq.cheer(t, seed));
          else if (does === 'clap') o = Mq.merge(o, Mq.clap(t, seed));
          else if (does === 'wave') o = Mq.merge(o, Mq.wave(t + seed, -1));
          else if (does === 'look') o = Mq.merge(o, { turn: Math.sin(t * 0.45 + seed) * 0.8, nod: 0.12 + Math.sin(t * 0.31 + seed) * 0.12 });
        }
        person(pen, frame(here, at ? at.yaw : (spec.yaw || 0), 1), Mq.merge(o, looks, { t: t }));
      }
    };
  });

  // ============================================================= animals
  /* The herds and the flocks of static/js/game/fauna.js, told what things
     are called here -- and told of nobody but the seekers: sheep that look
     round at a hay bale have found the hider in it, on every screen.
     (``knows`` lets them see everybody, for a place whose twist that is.) */
  function creatures(rig, spec) {
    var update = rig.update, event = rig.event;
    rig.blocks = true;
    rig.update = function (dt, t, ctx) {
      update.call(rig, dt, t, {
        players: function () {
          return (ctx.players ? ctx.players() : []).filter(function (q) { return spec.knows || !q.hider; });
        },
        viewer: function () { return ctx.viewer ? ctx.viewer() : null; },
        sound: function (name, at, volume) { if (ctx.sound) ctx.sound(name, at, volume); }
      });
    };
    rig.event = function (kind, msg, ctx) {
      if (kind === 'pp_shot') event.call(rig, 'shot', { from: msg.b || msg.a }, ctx);
      else if (kind === 'pp_glitter') event.call(rig, 'blast', { from: msg.p }, ctx);
      else event.call(rig, kind, msg, ctx);
    };
    return rig;
  }
  /* animal (or animals, a list): Fauna.QUAD -- sheep goat cow longhorn bull
     horse deer giraffe elephant lion panda pig; n; area_rect, where they
     roam; avoid_rects; pace; seed. */
  Rigs.register('pp_herd', function (spec, ctx) {
    var F = global.Fauna;
    if (!F || !F.Herd) return null;
    return creatures(F.Herd(spec, ctx, { kinds: spec.animals || [spec.animal || 'sheep'], n: spec.n, area: spec.area_rect,
                                         avoid: spec.avoid_rects, pace: spec.pace, margin: spec.margin }), spec);
  });
  /* bird: Fauna.BIRD -- crow gull pigeon budgie parrot chicken duck stork
     heron flamingo swan pelican penguin vulture; mode: 'perch' (on
     perches_path, or about the ground of area_rect), 'soar' (circling, r
     round p) or 'swim' (on the water of area_rect); n; alt, how high they go
     up when they are startled; shy, how near they let somebody come. */
  Rigs.register('pp_flock', function (spec, ctx) {
    var F = global.Fauna;
    if (!F || !F.Flock) return null;
    return creatures(F.Flock(spec, ctx, { kind: spec.bird || 'pigeon', n: spec.n, mode: spec.mode || 'perch', perches: spec.perches_path,
                                          area: spec.area_rect, r: spec.r, alt: spec.alt, shy: spec.shy }), spec);
  });
})(window);
