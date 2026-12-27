/* PAGE TURNER -- everything you see of the book itself: the boards that roll
   over, the things that stand on them and the ink of the things that could,
   the scenery, the page that swings over your head, and THE END. */
(function () {
  'use strict';
  var PK = window.PK, PT = PK.PT = PK.PT || {};
  var X = PK.xf, E = PK.ease, clamp = PK.clamp, clamp01 = PK.clamp01, lerp = PK.lerp, rgb = PK.color.rgb, shade = PK.color.shade, mix = PK.color.mix;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, PI = Math.PI, TAU = PI * 2, HALF = PI / 2;

  var BOARD = 5, THICK = 0.5, AHEAD = 150, WAVE = 240, ROLL = 0.20, NEAR = 30, RISE = 0.22, FALL = 0.12;
  var INK_NEAR = 0.92, INK_FAR = 0.55;

  // ================================================================ small tools
  /* a turn about x (over, along the road) with a squash, as a transform */
  function hinge(t, sx, sy, sz, y, z, out) {
    var c = cos(t), s = sin(t);
    out[0] = sx; out[1] = 0; out[2] = 0; out[3] = 0;
    out[4] = 0; out[5] = c * sy; out[6] = -s * sz; out[7] = y;
    out[8] = 0; out[9] = s * sy; out[10] = c * sz; out[11] = z;
    return out;
  }
  var T1 = new Array(12), T2 = new Array(12), T3 = new Array(12), T4 = new Array(12), AT = new Array(12);
  function slab(m, x, y, z, w, h, d, out) {
    // a box w by h by d at x, y, z of a frame
    out[0] = m[0] * w; out[1] = m[1] * h; out[2] = m[2] * d; out[3] = m[0] * x + m[1] * y + m[2] * z + m[3];
    out[4] = m[4] * w; out[5] = m[5] * h; out[6] = m[6] * d; out[7] = m[4] * x + m[5] * y + m[6] * z + m[7];
    out[8] = m[8] * w; out[9] = m[9] * h; out[10] = m[10] * d; out[11] = m[8] * x + m[9] * y + m[10] * z + m[11];
    return out;
  }
  /* A builder for something that stands on the road: x is to the right as you
     look at it, y up, z towards you.  Fronts face you, as the kit's do. */
  PT.kit = function (seed) { var b = PK.kit(seed); b.push(0, 0, 0, 0, PI, 0); return b; };

  /* The white paper edge that says pop-up, with a line of ink inside it: flat
     copies of every part, a little bigger, at the back of the thing. */
  PT.rim = function (pf, o) {
    o = o || {};
    var back = -1e9, list = pf.list, out = [], i, k, white = rgb(o.white || '#ffffff'), ink = o.ink ? rgb(o.ink) : null, w = o.w === undefined ? 0.17 : o.w;
    list.forEach(function (p) { var m = p.m; back = Math.max(back, m[11] + (abs(m[8]) + abs(m[9]) + abs(m[10])) * 0.5); });
    back = o.back === undefined ? Math.min(back + 0.04, o.most === undefined ? 1.2 : o.most) : o.back;
    function flat(p, grow, z, c) {
      var m = p.m.slice(), len, j;
      for (j = 0; j < 3; j++) {
        len = Math.sqrt(m[j] * m[j] + m[j + 4] * m[j + 4] + m[j + 8] * m[j + 8]) || 1;
        k = (len + grow * 2) / len;
        m[j] *= k; m[j + 4] *= k; m[j + 8] *= k;
      }
      m[8] *= 0.02; m[9] *= 0.02; m[10] *= 0.02; m[11] = z;
      if (m[7] < 0) m[7] = 0;
      out.push({ kind: p.kind, m: m, c: c, a: 1, st: 0, mat: 0, glow: 0.55, dec: null, dw: 0, tint: 0 });
    }
    for (i = 0; i < list.length; i++) {
      var p = list[i], q = p.m, big = Math.max(abs(q[0]) + abs(q[1]) + abs(q[2]), abs(q[4]) + abs(q[5]) + abs(q[6]));
      if (p.a < 0.6 || big < (o.least || 0.3)) continue;
      flat(p, w, back + 0.05, white);
      if (ink) flat(p, w * 0.42, back + 0.02, ink);
    }
    return { list: list.concat(out), r: pf.r + w, solid: list.length };
  };

  // =============================================================== the stage
  PT.stage = function (R) {
    var g = R.g, fx = R.fx, book = R.book, calm = R.calm, n = book.lanes, tube = !!R.twist.place;
    var S = { shake: 0, press_: 0 }, pf = {}, near = [], T = book.tellings, night = [];
    var road = [rgb(T[0].road), rgb(T[1].road)], ink = [rgb(T[0].ink), rgb(T[1].ink)];
    var alt = [rgb(shade(T[0].road, -0.045)), rgb(shade(T[1].road, 0.05))];
    var line = [rgb(shade(T[0].road, -0.13)), rgb(shade(T[1].road, -0.2))];
    var page = [rgb(T[0].page || shade(mix(T[0].road, '#ffffff', 0.25), -0.04)), rgb(T[1].page || shade(T[1].road, -0.12))];
    var page2 = [rgb(shade(T[0].page || shade(mix(T[0].road, '#ffffff', 0.25), -0.04), -0.04)), rgb(shade(T[1].page || shade(T[1].road, -0.12), 0.06))];
    var WHITE = rgb('#ffffff'), DARK = rgb('#1c1a2c');

    // ----------------------------------------------------------- the light
    function sunOf(s) {
      var a = (s[0] || 0) * PI / 180, h = (s[1] === undefined ? 45 : s[1]) * PI / 180;
      return [-sin(a) * cos(h), sin(h), cos(a) * cos(h)];
    }
    /* the light left over for the sky to fill in, so that a road is the colour
       it was given: the sun's share on the flat is taken off white */
    function fillOf(t, sun) {
      var s = rgb(t.sun[2] || '#fff6e0'), k = 0.6 * (0.62 * Math.max(0, sun[1]) + 0.38), h = rgb(mix('#ffffff', t.horizon, 0.16)), out = [], i;
      for (i = 0; i < 3; i++) out.push(clamp(h[i] * 1.04 - s[i] * k, 0.14, 1));
      return PK.color.hex(out);
    }
    /* a telling's light in a place: the book's own, with what the place says over it */
    S.lookOf = function (side, place) {
      var t = {}, k, own = place && place.light && place.light[side];
      for (k in T[side]) t[k] = T[side][k];
      for (k in own) t[k] = own[k];
      return { sky: { top: t.top, horizon: t.horizon, bottom: t.bottom || t.horizon, sun: sunOf(t.sun), clouds: t.clouds === undefined ? 0.35 : t.clouds, cloudTint: t.cloudTint || mix(t.horizon, '#ffffff', 0.6),
                      tint: t.sun[2], stars: t.stars || 0, disc: t.disc || null },
               sun: t.sun[2], ambient: t.ambient || mix(t.horizon, '#ffffff', 0.5), fill: t.fill || fillOf(t, sunOf(t.sun)), fog: { c: t.fog || t.horizon, near: 95, far: 152, max: 1 }, exposure: t.exposure || 1, saturation: t.saturation === undefined ? 1 : t.saturation, shadow: t.shadow === undefined ? 0.9 : t.shadow };
    };
    var place = book.places[0], looks = [S.lookOf(0, place), S.lookOf(1, place)], blend = { a: looks[0], b: looks[0], k: 1, d: 0.25 };
    S.setLight = function (to, sec) { blend.a = blend.k >= 1 ? blend.b : (blend.k > 0.5 ? blend.b : blend.a); blend.b = to; blend.k = 0; blend.d = sec || 0.25; };
    g.look(looks[0]);
    g.shadow.size = 44;

    // ---------------------------------------------- which telling, how far away
    /* how many times the page at z has been turned, in quarters of a second
       since: a wave of it runs from your feet to the horizon */
    function turned(z) {
      var W = R.waves, f = R.flips, i, w, p, d;
      for (i = W.length - 1; i >= 0; i--) {
        w = W[i]; d = z - w.z;
        p = (R.t - w.t - Math.max(0, abs(d) - 4) / WAVE) / ROLL;
        if (p >= 1) break;
        f -= 1 - (p <= 0 ? 0 : p);
      }
      return f;
    }
    S.turned = turned;

    // ------------------------------------------------------------ the boards
    /* one side of a page: margins, the road, and the lines between lanes */
    function face(m, side, odd, y, sign, L) {
      var c = odd ? road[side] : alt[side], q = odd ? page[side] : page2[side];
      g.pushXf('box', slab(m, 10.35, y, 0, 9.3, 0.25, L, T2), q, 1, 1, 0, 0);
      g.pushXf('box', slab(m, -10.35, y, 0, 9.3, 0.25, L, T2), q, 1, 1, 0, 0);
      g.pushXf('box', slab(m, 0, y, 0, 11.4, 0.25, L, T2), c, 1, 1, 0, 0);
      if (n === 3 && L > 3) {
        g.pushXf('box', slab(m, 1.8, y + 0.012 * sign, 0, 0.10, 0.25, L * 0.5, T2), line[side], 1, 0, 0, 0);
        g.pushXf('box', slab(m, -1.8, y + 0.012 * sign, 0, 0.10, 0.25, L * 0.5, T2), line[side], 1, 0, 0, 0);
      }
    }
    function boards() {
      var j0 = Math.floor((R.z - 22) / BOARD), j1 = Math.floor((R.z + AHEAD) / BOARD), j, h, zc, f, f0, f1, part, a, side, last = R.waves[R.waves.length - 1], d, low;
      for (j = j0; j <= j1; j++) {
        zc = j * BOARD + BOARD / 2;
        f0 = turned(zc - 1.25); f1 = turned(zc + 1.25);
        if (f0 === f1 && f0 === Math.floor(f0)) { face(hinge(0, 1, 1, 1, 0, zc, T1), f0 & 1, j & 1, -0.125, 1, BOARD - 0.07); continue; }
        // on the turn: two flaps to a board, like the letters on a departure board
        for (h = -1; h < 2; h += 2) {
          f = h < 0 ? f0 : f1; part = f - Math.floor(f + 1e-6); side = Math.floor(f + 1e-6) & 1; d = zc + h * 1.25 - last.z;
          if (part <= 0.001) { face(hinge(0, 1, 1, 1, 0, zc + h * 1.25, T1), side, j & 1, -0.125, 1, 2.46); continue; }
          if (calm || (d < 8.5 && d > -30)) {
            // near your feet nothing moves: it changes colour, from your shoes outwards
            face(hinge(0, 1, 1, 1, 0, zc + h * 1.25, T1), side, j & 1, -0.125, 1, 2.46);
            face(hinge(0, E.outCubic(clamp01(part * 1.6)), 1, 1, 0.02, zc + h * 1.25, T1), 1 - side, j & 1, -0.125, 1, 2.46);
            continue;
          }
          a = PI * E.inOutQuad(part); low = lerp(0.6, 1, clamp01((d - 8) / 20));
          hinge(a, 1, 1, lerp(1, low, sin(a)), sin(a) * 0.55 * low - 0.125 * (1 - cos(a)), zc + h * 1.25, T1);
          face(T1, side, j & 1, -0.125, 1, 2.46);
          face(T1, 1 - side, j & 1, 0.125 - 0.25, -1, 2.46);
        }
      }
      // the rest of the book, underneath: it slides along with you
      for (j = 0; j < 5; j++) {
        a = 30.4 + j * 0.9; f = -0.62 - j * 0.3;
        side = turned(R.z + 40) & 1;
        g.box(0, f, R.z + 62, a, 0.28, 175, j & 1 ? '#fbf6ea' : '#d9cfba');
      }
    }

    // ------------------------------------------------------------- the bodies
    var HIGH = { L: 1.5, B: 5.2, W: 5.2, T: 3.6, R: 3.6, G: 0.1 };
    /* a costume: made once, stamped as often as it is wanted */
    S.costume = function (name, code, side, len) {
      var key = name + '/' + side + '/' + (len || 0), hit = pf[key], fn, b, made;
      if (hit) return hit;
      fn = book.props[name] || PT.PLAIN[code] || PT.PLAIN.W;
      b = PT.kit(PK.hash(name));
      made = fn(b, { side: side, len: len || 0, book: book, wall: T[side].wall, other: T[1 - side].road, accents: book.accents, high: HIGH[code] }) || {};
      hit = g.prefab(b.parts);
      if (made.rim !== 0) hit = PT.rim(hit, { ink: made.ink === undefined ? '#241f33' : made.ink, w: made.rim });
      hit.made = made;
      return (pf[key] = hit);
    };
    /* anything else made once and stamped */
    S.prefab = function (key, fn, o) {
      var hit = pf['+' + key], b;
      if (hit) return hit;
      b = PT.kit(PK.hash(key)); fn(b);
      hit = g.prefab(b.parts);
      if (o && o.rim) hit = PT.rim(hit, o);
      return (pf['+' + key] = hit);
    };
    function pickName(code, side, row, lane) {
      var own = row.wear && row.wear[side + ':' + lane], c = book.cells[code], l;
      if (own) return own;
      l = c ? c[side] : null;
      if (Array.isArray(l)) return l[(row.seed + lane) % l.length];
      return l || 'plain' + code;
    }
    S.dress = function (row) {
      row.body = [[], []];
      for (var side = 0; side < 2; side++) for (var l = 0; l < n; l++) fit(row, l, side);
    };
    function fit(row, l, side) {
      var c = row.cells[side].charAt(l), B = null;
      if (c !== '.' && c !== 'G' && c !== 'T' && c !== 'R' && !(book.codes[c] && book.codes[c].draw === false)) {
        var name = pickName(c, side, row, l);
        B = { code: c, name: name, pf: S.costume(name, c, side), up: false, t: -9, lane: l, side: side };
      }
      row.body[side][l] = B;
    }
    S.redress = function (row, l, side) { fit(row, l, side); if (row.body[side][l]) { row.body[side][l].t = R.t; } };
    S.undress = function (row) { row.body = null; };
    S.nameOf = function (row, lane, side) { var B = row && row.body && row.body[side][lane]; return B ? B.name : row ? pickName(row.cell(lane, side), side, row, lane) : ''; };
    S.deck = function (d) { d.t = -9; d.upNow = false; };
    S.hole = function () {};

    /* how far over a body leans, t seconds after it was told to stand or lie */
    function angle(up, t, way) {
      var p;
      if (up) {
        p = clamp01(t / RISE);
        return -HALF * (2.9 * Math.pow(p - 1, 3) + 1.9 * Math.pow(p - 1, 2));
      }
      p = t / FALL;
      if (p < 1) return way * HALF * p * p;
      return way * (HALF - 0.14 * Math.max(0, sin((p - 1) * 1.6 * PI)) * Math.exp(-(p - 1) * 1.6));
    }
    /* who is standing and who is lying down, and since when */
    function settle(row) {
      var d = row.z - R.z, side, l, B, up;
      if (!row.body || d > 130) return;
      for (side = 0; side < 2; side++) for (l = 0; l < n; l++) {
        B = row.body[side][l];
        if (row.cells[side].charAt(l) === 'G') { up = row.pit || (row.pit = {}); up[side * 8 + l] = PK.toward(up[side * 8 + l] || 0, stands(row, side, l) ? 1 : 0, g.dt_ * 7); }
        if (!B || (up = stands(row, side, l)) === B.up) continue;
        B.up = up; B.t = R.t; B.way = row.gone ? -1 : 1;           // over, away from you; or back, once you are by
      }
    }
    function stands(row, side, l) {
      if (!row.pop || row.gone) return false;
      if (row.laid && row.laid[side + ':' + l]) return false;
      return row.vis === side;
    }
    function draw(row) {
      var d = row.z - R.z, side, l, B, up, a, sz, t, m, o;
      for (side = 0; side < 2; side++) {
        for (l = 0; l < n; l++) {
          B = row.body[side][l];
          if (!B) continue;
          up = B.up; t = R.t - B.t;
          if (!up && t > 0.34) { if (d < 26 && d > -8 && row.pop && !row.gone) flatPrint(row, l, side, B); continue; }
          a = angle(up, t, B.way || -1);
          if (row.nose && row.nose.lane === l && up) a += 0.13 * row.nose.k;
          sz = abs(a) > 1.2 ? 0.16 : lerp(1, 0.16, clamp01(abs(a) / 1.2 - 0.25));
          m = R.at(l, row.z, 0, AT);
          X.mul(m, hinge(a, 1, 1, sz, 0, 0, T1), T3);
          o = null;
          if (row.hot && row.hot > 0) o = { flash: row.hot };
          if (B.pf.made.move) B.pf.made.move(T3, R.t, B, row);
          g.stampXf(B.pf, T3, o);
          if (B.pf.made.draw) B.pf.made.draw(g, T3, B, row, R.t);
          if (up && t > RISE * 0.5) door(row, l, side, B, T3, d);
        }
      }
      if (row.hole_) shaped(row);
    }
    /* in the telling it does not belong to, a body is only a mark on the paper */
    function flatPrint(row, l, side, B) {
      var h = HIGH[B.code] || 3, m = R.at(l, row.z, 0, AT);
      g.pushXf('box', slab(m, 0, 0.03, h / 2, 3.1, 0.06, h, T2), line[1 - side], 1, 0, 0, 0);
      g.pushXf('box', slab(m, 0, 0.05, h / 2, 2.8, 0.06, h - 0.3, T2), alt[1 - side], 1, 0, 0, 0);
    }

    // ------------------------------------------------------------- the ink
    /* a line in a lane's own upright plane */
    function stroke(m, x0, y0, x1, y1, z, w, c, a) {
      var dx = x1 - x0, dy = y1 - y0, len = Math.sqrt(dx * dx + dy * dy) || 0.01, ux = dx / len, uy = dy / len, L = len + w * 0.9, q = T4, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      // across the stroke: (uy, -ux); along it: (ux, uy)
      q[0] = (m[0] * uy - m[1] * ux) * w; q[1] = (m[0] * ux + m[1] * uy) * L; q[2] = m[2] * w; q[3] = m[0] * cx + m[1] * cy + m[2] * z + m[3];
      q[4] = (m[4] * uy - m[5] * ux) * w; q[5] = (m[4] * ux + m[5] * uy) * L; q[6] = m[6] * w; q[7] = m[4] * cx + m[5] * cy + m[6] * z + m[7];
      q[8] = (m[8] * uy - m[9] * ux) * w; q[9] = (m[8] * ux + m[9] * uy) * L; q[10] = m[10] * w; q[11] = m[8] * cx + m[9] * cy + m[10] * z + m[11];
      g.pushXf('box', q, c, a, 0, 2, 1);
    }
    function dashes(m, x0, y0, x1, y1, z, w, c, a, k) {
      for (var i = 0; i < k; i++) {
        var s = (i + 0.22) / k, e = (i + 0.78) / k;
        stroke(m, lerp(x0, x1, s), lerp(y0, y1, s), lerp(x0, x1, e), lerp(y0, y1, e), z, w, c, a);
      }
    }
    var boil = 0;
    function jit(i) { return calm ? 0 : (PK.hash1(i + boil * 7.13) - 0.5) * 0.14; }
    function width(d) { return clamp(0.0042 * Math.sqrt((d + 15) * (d + 15) + 110), 0.18, 0.5); }

    /* a way through, seen from this side: the colour of the other telling's
       road, edged with a dashed line.  Tap, and it is open. */
    function door(row, l, side, B, M, d) {
      var after = row.cells[1 - side].charAt(l), c = B.code, w, y0, y1, k, dark = ink[side], x = 1.3, z = -(B.pf.made.deep || 0.62), i, a = 1;
      if (after === c || (after !== '.' && c !== 'W') || (book.codes[c] && !book.codes[c].door)) return;
      if (R.twist.blind) return;
      y0 = c === 'B' ? 2.75 : 0.05; y1 = c === 'W' ? 4.5 : c === 'B' ? 5.0 : 1.35;
      w = width(d) * 0.8;
      if (after === 'T' || after === 'R') return;
      g.pushXf('box', slab(M, 0, (y0 + y1) / 2, z + 0.04, x * 2, y1 - y0, 0.08, T2), road[1 - side], 1, 0, 0, 0.75);
      k = c === 'W' ? 4 : 2;
      dashes(M, -x, y0, -x, y1, z, w, dark, a, k); dashes(M, x, y0, x, y1, z, w, dark, a, k); dashes(M, -x, y1, x, y1, z, w, dark, a, 3);
      if (c !== 'W') return;
      if (after === 'L' || after === 'G') { stroke(M, -0.75, 0.9, 0, 1.9, z, w * 1.5, dark, 1); stroke(M, 0.75, 0.9, 0, 1.9, z, w * 1.5, dark, 1); }
      if (after === 'B') { stroke(M, -0.75, 3.7, 0, 2.7, z, w * 1.5, dark, 1); stroke(M, 0.75, 3.7, 0, 2.7, z, w * 1.5, dark, 1); }
      if (R.ch < 2 && after === '.' && row.shut === undefined) row.shut = /^[WG]+$/.test(row.cells[0]) || /^[WG]+$/.test(row.cells[1]);
      if (R.ch < 2 && after === '.' && row.shut && /^[WG]+$/.test(row.cells[side])) {
        var p = PK.mod(R.beat, 1), r = 0.45 + p * 0.75, f = (1 - p) * 0.9;
        for (i = 0; i < 8; i++) {
          var u = i / 8 * TAU, v = (i + 1) / 8 * TAU;
          stroke(M, cos(u) * r, 2.3 + sin(u) * r, cos(v) * r, 2.3 + sin(v) * r, z, 0.16, dark, f);
        }
      }
    }
    /* what a tap would put here, drawn where it would stand */
    function sketch(row, l, d, first) {
      var side = row.vis, now = row.cells[side].charAt(l), c = row.cells[1 - side].charAt(l), m, w, a, k = ink[side], s, z = -0.3, i, x = 1.5;
      if (c === now || c === '.' || (now === 'W' && c !== 'T' && c !== 'R')) return;
      if (book.codes[c] || book.codes[now]) return;
      if (now === 'T' || now === 'R') { if (c !== 'W') return; }
      m = R.at(l, row.z, 0, AT); w = width(d); a = first ? INK_NEAR : INK_FAR; i = row.seed + l * 31;
      s = clamp01((R.t - row.visT) / 0.2) * clamp01((R.t - row.popT) / 0.25);
      a *= s * clamp01((d - 3.5) / 5);                     // too near to be of any use
      if (a < 0.02) return;
      function P(q, v) { return v + jit(i + q); }
      if (c === 'W') {
        var L0 = P(1, -x), L1 = P(2, -x), R0 = P(3, x), R1 = P(4, x), H0 = P(5, 5.1), H1 = P(6, 5.1);
        stroke(m, L0, 0.1, L1, H0, z, w, k, a); stroke(m, L1, H0, R1, H1, z, w, k, a); stroke(m, R1, H1, R0, 0.1, z, w, k, a); stroke(m, R0, 0.1, L0, 0.1, z, w, k, a);
        stroke(m, L0, 0.1, R1, H1, z, w * 0.8, k, a); stroke(m, R0, 0.1, L1, H0, z, w * 0.8, k, a);
      } else if (c === 'L') {
        stroke(m, P(1, -x), 0.1, P(2, -x), 1.5, z, w, k, a); stroke(m, P(2, -x), 1.5, P(3, x), 1.5, z, w, k, a); stroke(m, P(3, x), 1.5, P(4, x), 0.1, z, w, k, a);
        stroke(m, -0.8, 0.45, 0, 1.1, z, w, k, a); stroke(m, 0.8, 0.45, 0, 1.1, z, w, k, a);
      } else if (c === 'B') {
        stroke(m, P(1, -x), 2.8, P(2, -x), 5.1, z, w, k, a); stroke(m, P(2, -x), 5.1, P(3, x), 5.1, z, w, k, a); stroke(m, P(3, x), 5.1, P(4, x), 2.8, z, w, k, a); stroke(m, P(4, x), 2.8, P(1, -x), 2.8, z, w, k, a);
        stroke(m, -0.8, 4.4, 0, 3.6, z, w, k, a); stroke(m, 0.8, 4.4, 0, 3.6, z, w, k, a);
      } else if (c === 'G') ring(row, l, w, k, a);
      void s;
    }
    /* a hole that is not there yet: a dashed line on the paper */
    function ring(row, l, w, k, a) {
      var m = R.at(l, row.z, 0.06, AT), i, x = 1.55, z = 2.6;
      for (i = 0; i < 3; i++) {
        var s = (i + 0.2) / 3 * 2 - 1, e = (i + 0.8) / 3 * 2 - 1;
        g.pushXf('box', slab(m, s * x + (e - s) * x / 2, 0, -z, (e - s) * x, 0.06, w, T2), k, a, 0, 2, 1); g.pushXf('box', slab(m, s * x + (e - s) * x / 2, 0, z, (e - s) * x, 0.06, w, T2), k, a, 0, 2, 1);
        g.pushXf('box', slab(m, -x, 0, s * z + (e - s) * z / 2, w, 0.06, (e - s) * z, T2), k, a, 0, 2, 1); g.pushXf('box', slab(m, x, 0, s * z + (e - s) * z / 2, w, 0.06, (e - s) * z, T2), k, a, 0, 2, 1);
      }
    }
    /* a hole in the page: dark, with the edges of the other pages showing, or
       the other telling's paper when there is some to land on */
    function pit(row, l, side, d) {
      var m = R.at(l, row.z, 0, AT), other = row.cells[1 - side].charAt(l), v = row.pit && row.pit[side * 8 + l] || 0, i;
      if (v <= 0.01) return;
      var w = 3.3 * v, z = 5.2 * E.outBack(v);
      g.pushXf('box', slab(m, 0, 0.02, 0, w + 0.3, 0.04, z + 0.3, T2), WHITE, 1, 0, 0, 0.3);
      g.pushXf('box', slab(m, 0, 0.035, 0, w, 0.04, z, T2), other === '.' ? road[1 - side] : DARK, 1, 0, 0, other === '.' ? 0.7 : 0);
      for (i = 0; i < 3; i++) g.pushXf('box', slab(m, 0, 0.05 + i * 0.006, z / 2 - 0.2 - i * 0.34, w, 0.03, 0.3, T2), i & 1 ? alt[side] : page[side], 1, 0, 0, 0);
      if (other === '.') { var wd = width(d) * 0.8, dark = ink[side]; for (i = 0; i < 3; i++) { var s = (i - 1) * w * 0.32; g.pushXf('box', slab(m, s, 0.07, -z / 2 + 0.2, w * 0.2, 0.05, wd, T2), dark, 1, 0, 2, 1); } }
    }

    // ---------------------------------------------------- the table tops
    function decks() {
      for (var i = 0; i < R.decks.length; i++) {
        var d = R.decks[i], len = Math.round(d.z1 - d.z0), up, t, k, m, code = d.ramp ? 'R' : 'T';
        if (d.draw === false || !d.row) { if (d.draw) d.draw(g, d); continue; }
        if (d.z0 > R.z + 118) continue;
        up = d.upNow; t = R.t - d.t;
        k = up ? 1 + 2.9 * Math.pow(clamp01(t / RISE) - 1, 3) + 1.9 * Math.pow(clamp01(t / RISE) - 1, 2) : 1 - E.inQuad(clamp01(t / FALL));
        if (k > 0.02) {
          m = R.at(d.lane, (d.z0 + d.z1) / 2, 0, AT);
          X.mul(m, hinge(0, 1, k, 1, 0, 0, T1), T3);
          g.stampXf(S.costume(pickName(code, d.side || 0, d.row, d.lane), code, d.side || 0, len), T3, null);
        }
        if (!up && d.row.pop && d.z1 > R.z) {
          // a long rail of ink where it would be
          var a = d.z0 - R.z < 60 ? INK_NEAR : INK_FAR, w = width(Math.max(0, d.z0 - R.z)) * 0.8, c = ink[1 - d.side], x, s;
          m = R.at(d.lane, d.z0, 0, AT);
          for (s = -1; s < 2; s += 2) {
            x = s * 1.5;
            g.pushXf('box', slab(m, x, d.ramp ? 1.9 : 3.5, len / 2, w, w, len, T2), c, a, 0, 2, 1);
            g.pushXf('box', slab(m, x, 1.75, 0, w, 3.5, w, T2), c, a * (d.ramp ? 0 : 1) + 0.01, 0, 2, 1);
          }
          g.pushXf('box', slab(m, 0, d.ramp ? 0.2 : 3.5, 0, 3, w, w, T2), c, a, 0, 2, 1);
        }
      }
    }
    function visOf(z) { return Math.floor(turned(z) + 0.5) & 1; }
    S.sideAt = visOf;

    // ------------------------------------------------------------ the runner
    var hero = null;
    function pose(dt) {
      var me = R.me, h = R.hero, m, form = R.words.form;
      hero = h;
      h.speed = R.over ? 0 : Math.min(30, R.v);
      if (R.words.pose && R.words.pose(h, dt)) return;
      if (!R.over) {
        if (me.launch) h.to(me.vy > 0 ? 'jump' : 'fall', 0.08);
        else if (me.air) h.to(me.dive ? 'plunge' : me.vy > 2 ? 'jump' : me.fall ? 'fall' : 'leap', 0.07);
        else if (me.slide > 0) h.to('slide', 0.05);
        else h.to(R.v > 40 ? 'sprint' : 'run', 0.09);
      }
      var s = clamp01(me.spinT / FLIPT);
      if (me.spinT < FLIPT) {
        if (me.spinAir) { h.pitch = E.inOutSine(s) * TAU; h.spin_ = 0; } else { h.spin_ = E.outCubic(s) * TAU; h.pitch = 0; }
      } else { h.pitch = 0; h.spin_ = 0; }
      m = R.at(me.u, R.z, me.y, AT);
      h.pos[0] = m[3]; h.pos[1] = m[7]; h.pos[2] = m[11];
      me.lean = PK.approach(me.lean, clamp((me.drift || 0) * 0.012, -0.34, 0.34), 18, dt);
      h.roll = me.lean; h.yaw = (h.spin_ || 0) - clamp((me.drift || 0) * 0.012, -0.4, 0.4);
      void form;
    }
    var FLIPT = 0.25;

    // ----------------------------------------------- what is done, is answered
    S.press = function () { S.press_ = 1; };
    S.shifted = function (d) { R.hero.squash(-0.07); fx.dust([R.hero.pos[0] - d * -0.6, 0.2, R.z], T[R.side].road); };
    S.nudge = function (d) { R.hero.squash(-0.1); R.cam.punch(-d * 1.2, 0, 0); };
    S.jumped = function () { R.hero.squash(0.24); fx.dust([R.hero.pos[0], 0.2, R.z], '#ffffff'); };
    S.dived = function () { R.hero.squash(0.2); };
    S.slid = function () { R.hero.squash(-0.12); };
    S.launched = function () { R.hero.squash(0.4); R.cam.zoomKick(0.6); };
    S.sprung = function () { R.hero.squash(0.35); };
    S.landed = function (v) {
      R.hero.squash(-clamp(v / 90, 0.08, 0.34));
      if (v > 14) { fx.puff([R.hero.pos[0], R.me.y + 0.2, R.z], '#fff6e0', 4, 0.7); R.snd.play(v > 34 ? 'land' : 'land_soft', { vol: 0.5 }); }
    };
    S.passed = function (row) { row.past = R.t; };
    S.soften = function (row, lane) { row.laid = row.laid || {}; row.laid['0:' + lane] = row.laid['1:' + lane] = true; };
    S.nose = function (row, lane) { if (row) row.nose = { lane: lane, k: 0 }; };
    S.freed = function (p) { if (p.row) p.row.nose = null; };
    S.close = function () {};
    S.gotDot = function (d) { if (!R.demo) R.snd.play('coin', { step: R.count.dots % 8, vol: 0.35 }); void d; };

    S.flipped = function () {
      var i, r, d, slapped = 0;
      S.setLight(looks[R.side], 0.22);
      for (i = 0; i < R.rows.length; i++) {
        r = R.rows[i]; d = r.z - R.z;
        r.switchAt = R.t + (d < NEAR ? 0 : (d - NEAR) / WAVE); r.next = R.side;
        if (d > -1 && d < NEAR && r.pop && !r.done && slapped < 3) {
          for (var l = 0; l < n; l++) if (r.body[1 - R.side][l] && r.cells[R.side].charAt(l) === '.') { slapped++; slaps.push({ t: R.t + FALL, row: r, lane: l }); }
        }
      }
      R.snd.play('pt_flip', { step: R.side });
      R.cam.punch(0, 0, 0);
    };
    var slaps = [];
    function slap(s) {
      var p = R.point(s.lane, s.row.z + 3.4, 0.3), d = s.row.z - R.z;
      if (d < -3) return;
      fx.puff([p[0] - 1.9, 0.3, p[2]], '#fff8e8', 3, 0.8); fx.puff([p[0] + 1.9, 0.3, p[2]], '#fff8e8', 3, 0.8);
      R.snd.play('pt_slap', { vol: clamp(1 - d / 40, 0.15, 1), pan: (s.lane - (n - 1) / 2) * 0.3 });
    }
    S.cliffhanger = function (row, left) {
      R.slowT = 0.10; R.slowK = 0.35;
      R.cam.punch(0, -2.2, 1.2);
      R.cam.shake(0.22);
      PK.device.buzz([14, 30, 10]);
      R.snd.play('pt_cliff', { step: Math.min(4, R.tale.streak || 0) });
      fx.ring([R.hero.pos[0], 0.3, R.z], '#ffffff', 0.6, 6, 0.35);
      row.hot = 1;
      void left;
    };
    S.hurt = function (kind, row, lane) {
      R.hero.play('hit', 0.35); R.hero.face('dizzy', 0.7); R.hero.flash = 0.8;
      R.cam.shake(kind === 'smash' ? 0.5 : 0.3);
      PK.device.buzz(60);
      R.snd.play('pt_rip', { step: kind === 'smash' ? 1 : 0 });
      if (row && lane !== undefined && row.body && row.body[R.side][lane]) row.hole_ = { lane: lane, side: R.side };
      for (var i = 0; i < 8; i++) scrap([R.hero.pos[0], R.hero.pos[1] + 2.5, R.z + 1]);
      if (row) row.nose = null;
    };
    function scrap(p) {
      fx.bits.push({ p: [p[0] + (Math.random() - 0.5) * 2, p[1] + (Math.random() - 0.5) * 2.5, p[2]], v: [(Math.random() - 0.5) * 14, 6 + Math.random() * 8, -4 - Math.random() * 14], r: [Math.random() * 6, 0, Math.random() * 6], w: [9, 7, 8],
                     s: [0.7, 0.05, 0.5], c: Math.random() < 0.5 ? WHITE : rgb(T[R.side].wall), t: 1, life: 0, floor: 0.1, kind: 'box', g: -26, glow: 0.2 });
    }
    function shaped() {}
    S.turnPage = function () {};
    S.onBeat = function () {};
    S.begin = function () { for (var i = 0; i < R.rows.length; i++) arrive(R.rows[i], true); };

    // ------------------------------------------------------------ every step
    /* a row springs up on the beat nearest 2.4 s before you get to it */
    function arrive(row, quiet) {
      if (row.pop || (row.z - R.z) / Math.max(12, R.cruise || R.v) > 2.4) return;
      row.pop = true; row.popT = R.t; row.vis = R.side; row.visT = R.t;
      if (!quiet) R.snd.play('pt_pop', { vol: 0.25, pan: 0 });
    }
    S.update = function (dt) {
      var i, r;
      g.dt_ = dt;
      if (blend.k < 1) { blend.k = Math.min(1, blend.k + dt / blend.d); if (blend.k >= 1) g.look(blend.b); else g.blendLook(blend.a, blend.b, PK.smooth(blend.k)); }
      for (i = 0; i < R.rows.length; i++) {
        r = R.rows[i];
        arrive(r);
        if (r.next >= 0 && R.t >= r.switchAt) { if (r.vis !== r.next) { r.vis = r.next; r.visT = R.t; } r.next = -1; }
        if (r.nose) r.nose.k = Math.min(1, r.nose.k + 0.25);
        if (r.hot > 0) r.hot = Math.max(0, r.hot - dt * 6);
        if (!r.gone && r.z < R.z - 1.2) r.gone = true;
        settle(r);
      }
      for (i = 0; i < R.decks.length; i++) {
        var q = R.decks[i], on = q.row ? !!q.row.pop && (q.side === null || visOf(q.z0) === q.side) && q.z1 > R.z - 3 : true;
        if (on !== q.upNow) { q.upNow = on; q.t = R.t; }
      }
      for (i = slaps.length - 1; i >= 0; i--) if (R.t >= slaps[i].t) { slap(slaps[i]); slaps.splice(i, 1); }
      S.press_ = Math.max(0, S.press_ - dt * 5);
      boil = Math.floor(g.time * 8);
      pose(dt);
      R.hero.update(dt);
      g.shadow.center = [0, 0, R.z + 22];
    };

    // ------------------------------------------------------------- the frame
    S.draw = function (g) {
      var i, r, d, seen = 0, l;
      boards();
      for (i = 0; i < R.rows.length; i++) {
        r = R.rows[i]; d = r.z - R.z;
        if (d > 130 || !r.body) continue;
        for (l = 0; l < n; l++) { if (r.cells[0].charAt(l) === 'G') pit(r, l, 0, d); if (r.cells[1].charAt(l) === 'G') pit(r, l, 1, d); }
        draw(r);
        if (r.pop && !r.gone && d > -1) { for (l = 0; l < n; l++) sketch(r, l, d, seen < 2); seen++; }
      }
      decks();
      dots();
      R.hero.draw(g);
      wave();
    };
    var dotPf = g.prefab([{ t: 'cyl', p: [0, 0, 0], s: [0.85, 0.22, 0.85], c: '#ffcf3a', r: [HALF, 0, 0], m: 'metal', glow: 0.35 }]);
    function dots() {
      var L = R.dots, i, d, a, s;
      for (i = 0; i < L.length; i++) {
        d = L[i]; a = d.z - R.z;
        if (a > 95) break;
        if (a < -3) continue;
        var here = d.side === null || d.side === visOf(d.z), m = R.at(d.u, d.z, d.y, AT);
        s = clamp01((95 - a) / 12) * (d.big ? 2.4 : 1);
        if (d.go) { var q = R.hero.pos; m[3] = lerp(m[3], q[0], d.go); m[7] = lerp(m[7], q[1] + 2.6, d.go); m[11] = lerp(m[11], q[2], d.go); s *= 1 - d.go * 0.5; }
        if (here) { X.mul(m, X.make(0, 0, 0, 0, g.time * 2.6 + d.z * 0.2, 0, s), T3); g.stampXf(dotPf, T3, null); }
        else if (a < 60) { X.mul(m, X.make(0, 0, 0, HALF, 0, 0, s * 0.8, s * 0.8, s * 0.8), T3); g.pushXf('torus', T3, rgb('#ffcf3a'), 0.55, 0, 2, 1); }
      }
    }
    function wave() {
      var z = R.z - (2.2 + 0.45 * R.leadShown), i, c = rgb(book.end.colour);
      for (i = 0; i < 12; i++) {
        var x = (i - 5.5) * 2.7, h = 4 + sin(g.time * 3 + i * 1.9) * 1.1;
        g.pushXf('box', X.make(x, h / 2 - 0.3, z - 3 + sin(g.time * 2 + i) * 0.6, 0, 0, 0, 2.75, h, 6), c, 1, 0, 0, 0.1);
        g.pushXf('pk_ball', X.make(x, h - 0.3, z - 0.6 + sin(g.time * 2 + i) * 0.6, 0, 0, 0, 3.2, 3, 3.2), c, 1, 0, 0, 0.1);
      }
    }
    S.free = function () {};
    void near; void night; void tube; void S.shake; void THICK;
    return S;
  };

  /* what stands on the road when nobody has said: plain blocks */
  PT.PLAIN = {
    W: function (b, o) {
      b.box(0, 0, 0, 3.2, 5.2, 0.9, o.wall, { st: 1 });
      return { deep: 0.5 };
    },
    L: function (b, o) { b.box(0, 0, 0, 3.2, 1.5, 1.2, o.accents[2], { st: 1 }); return { deep: 0.65 }; },
    B: function (b, o) { b.box(0, 2.7, 0, 3.2, 2.5, 0.8, o.accents[1], { st: 1 }); b.box(-1.5, 0, 0, 0.2, 2.8, 0.2, '#ffffff'); b.box(1.5, 0, 0, 0.2, 2.8, 0.2, '#ffffff'); return { deep: 0.45 }; },
    T: function (b, o) { b.box(0, 0, 0, 3.3, 3.6, o.len, o.wall, { st: 1 }); return { rim: 0 }; },
    R: function (b, o) {
      // the ramp comes first (nearest the reader), then the top
      b.add('wedge', 0, 1.8, (o.len - 7) / 2, 3.3, 3.6, 7, o.accents[2], { r: [0, 0, 0] });
      if (o.len > 7) b.box(0, 0, -3.5, 3.3, 3.6, o.len - 7, o.wall, { st: 1 });
      return { rim: 0 };
    }
  };
})();
