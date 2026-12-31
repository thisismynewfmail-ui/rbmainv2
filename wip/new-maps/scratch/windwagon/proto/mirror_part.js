/* Rail Rivals -- Windwagon Flats (prototype of the mirror) */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ============================================================= meshes
  /* The crust's own shapes, beside the engine's box and cylinder: a
     six-sided plate and the raised rim of salt round it. */
  var Geo = global.Geometry;
  function meshOf(p, n, u, idx) {
    // wound counter-clockwise from outside, as the engine culls
    for (var t = 0; t < idx.length; t += 3) {
      var a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
      var e1 = [p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]];
      var e2 = [p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]];
      var f = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
      var d = f[0] * (n[a] + n[b] + n[c]) + f[1] * (n[a + 1] + n[b + 1] + n[c + 1]) + f[2] * (n[a + 2] + n[b + 2] + n[c + 2]);
      if (d < 0) { var s = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = s; }
    }
    return { positions: new Float32Array(p), normals: new Float32Array(n), uvs: new Float32Array(u), indices: new Uint16Array(idx) };
  }
  var HEX = [];
  for (var hk = 0; hk < 6; hk++) HEX.push([Math.cos(hk * Math.PI / 3) * 0.5, Math.sin(hk * Math.PI / 3) * 0.5 / (Math.sqrt(3) / 2)]);
  function hexMesh() {
    // a prism: x across the points, z across the flats, a unit each way
    var p = [], n = [], u = [], idx = [], k, a, b, base;
    for (k = 0; k < 6; k++) {
      a = HEX[k]; b = HEX[(k + 1) % 6];
      var ang = (k + 0.5) * Math.PI / 3, nx = Math.cos(ang), nz = Math.sin(ang);
      base = p.length / 3;
      p.push(a[0], -0.5, a[1], b[0], -0.5, b[1], b[0], 0.5, b[1], a[0], 0.5, a[1]);
      for (var q = 0; q < 4; q++) n.push(nx, 0, nz);
      u.push(0, 0, 1, 0, 1, 1, 0, 1);
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    [0.5, -0.5].forEach(function (y) {
      base = p.length / 3;
      p.push(0, y, 0); n.push(0, y > 0 ? 1 : -1, 0); u.push(0.5, 0.5);
      for (k = 0; k < 6; k++) { p.push(HEX[k][0], y, HEX[k][1]); n.push(0, y > 0 ? 1 : -1, 0); u.push(HEX[k][0] + 0.5, HEX[k][1] + 0.5); }
      for (k = 0; k < 6; k++) idx.push(base, base + 1 + k, base + 1 + (k + 1) % 6);
    });
    return meshOf(p, n, u, idx);
  }
  function rimMesh(inner) {
    // the ridge of salt round a plate: a flat-topped frame, its inside
    // edge sloping down to the plate
    var p = [], n = [], u = [], idx = [], k, a, b, base;
    var mid = 1 - (1 - inner) * 0.55;
    function quad(v, nrm) {
      base = p.length / 3;
      for (var q = 0; q < 4; q++) { p.push(v[q][0], v[q][1], v[q][2]); n.push(nrm[0], nrm[1], nrm[2]); u.push(q === 1 || q === 2 ? 1 : 0, q > 1 ? 1 : 0); }
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    for (k = 0; k < 6; k++) {
      a = HEX[k]; b = HEX[(k + 1) % 6];
      var ang = (k + 0.5) * Math.PI / 3, nx = Math.cos(ang), nz = Math.sin(ang);
      quad([[a[0], 0.5, a[1]], [b[0], 0.5, b[1]], [b[0] * mid, 0.5, b[1] * mid], [a[0] * mid, 0.5, a[1] * mid]], [0, 1, 0]);
      quad([[a[0] * mid, 0.5, a[1] * mid], [b[0] * mid, 0.5, b[1] * mid], [b[0] * inner, -0.5, b[1] * inner], [a[0] * inner, -0.5, a[1] * inner]],
           [-nx * 0.5, 0.86, -nz * 0.5]);
      quad([[a[0], -0.5, a[1]], [b[0], -0.5, b[1]], [b[0], 0.5, b[1]], [a[0], 0.5, a[1]]], [nx, 0, nz]);
    }
    return meshOf(p, n, u, idx);
  }
  if (Geo && Geo.register) {
    Geo.register('ww_hex', hexMesh());
    Geo.register('ww_rim', rimMesh(0.9));
  }

  // ========================================================== the mirror
  /* The flat is under a finger of water and the whole sky lies in it.  This
     is a true mirror, not a trick with copies: once a frame, before the
     world is drawn, the renderer draws it upside down -- the same batches
     through a camera reflected in the water, clipped at the waterline --
     then the water goes over the picture (its ripples, the crust's own
     honeycomb showing through where you look straight down, the sun's
     glitter, the rings round everybody's feet), and then the world itself
     on top.  It hangs on the renderer's sky pass for as long as the map's
     own rig keeps asking for it, and takes itself off again after. */
  var SEE = [
    'precision highp float;', 'attribute vec2 aQuad;', 'uniform mat4 uInvViewProj;', 'varying vec3 vRay;',
    'void main() {',
    '  vec4 near = uInvViewProj * vec4(aQuad, -1.0, 1.0);',
    '  vec4 far = uInvViewProj * vec4(aQuad, 1.0, 1.0);',
    '  vRay = (far.xyz / far.w) - (near.xyz / near.w);',
    '  gl_Position = vec4(aQuad, 0.999999, 1.0);',
    '}'].join('\n');
  var WATER = [
    'precision highp float;', 'varying vec3 vRay;',
    'uniform vec3 uEye;', 'uniform float uPlane;', 'uniform float uTime;', 'uniform sampler2D uRefl;',
    'uniform vec2 uSize;', 'uniform vec3 uSunDir;', 'uniform vec3 uTint;', 'uniform vec3 uHaze;',
    'uniform vec2 uWind;', 'uniform vec2 uOrigin;', 'uniform vec4 uStep[16];',
    'float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    'float noise(vec2 p) {',
    '  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);',
    '  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);',
    '}',
    // how far inside its own hexagon a point is (0 at the ridge), side 1
    'float ridge(vec2 p) {',
    '  vec2 r = vec2(3.0, 1.7320508), h = r * 0.5;',
    '  vec2 a = mod(p, r) - h, b = mod(p - h, r) - h;',
    '  vec2 g = abs(dot(a, a) < dot(b, b) ? a : b);',
    '  return 0.8660254 - max(g.y, g.y * 0.5 + g.x * 0.8660254);',
    '}',
    'void main() {',
    '  vec3 dir = normalize(vRay);',
    '  if (dir.y > -0.0004) discard;',
    '  float d = (uPlane - uEye.y) / dir.y;',
    '  vec2 P = uEye.xz + dir.xz * d;',
    '  vec2 L = P - uOrigin;',
    '  float down = -dir.y;',
    '  float near = 1.0 / (1.0 + d * 0.012);',
    // the breeze on the water: two sheets of ripples running down the wind
    '  vec2 w = uWind * uTime;',
    '  float n1 = noise(L * 0.42 - w * 0.9) - 0.5, n2 = noise(L * 1.15 + vec2(3.7, 1.9) - w * 1.7) - 0.5;',
    '  float swell = noise(L * 0.045 - w * 0.12) ;',
    '  vec2 slope = vec2(n1 + n2 * 0.6, n2 - n1 * 0.5) * (0.35 + swell);',
    '  float ring = 0.0;',
    '  for (int i = 0; i < 16; i++) {',
    '    vec4 s = uStep[i];',
    '    if (s.w <= 0.0) continue;',
    '    float q = distance(P, s.xy);',
    '    float k = s.w * exp(-q * 0.42) * step(0.6, q);',
    '    ring += sin(q * 3.1 - uTime * 9.0) * k;',
    '    slope += normalize(P - s.xy + 0.001) * cos(q * 3.1 - uTime * 9.0) * k * 1.6;',
    '  }',
    '  vec2 off = vec2(slope.x * 0.55, slope.y) * 0.011 * near;',
    '  vec2 uv = clamp(gl_FragCoord.xy / uSize + off, vec2(0.001), vec2(0.999));',
    '  vec3 refl = texture2D(uRefl, uv).rgb;',
    // the salt bed, seen straight down through the water
    '  float e = ridge(L / 12.0) * 12.0;',
    '  float px = d * 0.0016 / max(down, 0.04);',
    '  float line = 1.0 - smoothstep(0.30, 0.62 + px, e);',
    '  float shade = 1.0 - smoothstep(0.62, 1.7 + px, e);',
    '  float cells = hash(floor(vec2(L.x / 18.0 + 0.5, L.y / 20.7846 + 0.5)));',
    '  float mott = noise(L * 0.16) * 0.6 + noise(L * 0.7) * 0.4;',
    '  vec3 bed = mix(vec3(0.80, 0.89, 0.94), vec3(0.95, 0.96, 0.96), mott);',
    '  bed = mix(bed, vec3(0.98, 0.90, 0.88), 0.35 * noise(L * 0.02 + 7.0));',
    '  bed = mix(bed, bed * 0.88, shade * (1.0 - line) * 0.8);',
    '  bed = mix(bed, vec3(1.0, 0.995, 0.98), line * 0.9);',
    '  bed += ring * 0.05;',
    // the flatter you look, the better the mirror
    '  float R = mix(0.42, 0.985, pow(1.0 - clamp(down, 0.0, 1.0), 1.7));',
    '  R = mix(R, R * 0.72, line * near);',
    '  vec3 col = mix(bed, refl * vec3(0.965, 0.985, 1.0), clamp(R, 0.0, 1.0));',
    // the sun, broken up on the ripples
    '  vec3 up = normalize(vec3(dir.x + slope.x * 0.10, -dir.y, dir.z + slope.y * 0.10));',
    '  float sun = pow(max(dot(up, normalize(uSunDir)), 0.0), 140.0);',
    '  col += uTint * sun * 0.35;',
    '  vec2 gc = floor(L * 0.9);',
    '  float tw = hash(gc + floor(uTime * 2.0 + hash(gc) * 7.0));',
    '  float wide = pow(max(dot(vec3(dir.x, -dir.y, dir.z), normalize(uSunDir)), 0.0), 9.0);',
    '  vec2 gp = fract(L * 0.9) - 0.5;',
    '  float glint = step(0.93, tw) * (1.0 - smoothstep(0.02, 0.11 + px * 0.6, max(abs(gp.x), abs(gp.y)))) * wide;',
    '  col += uTint * glint * 0.8 * smoothstep(400.0, 60.0, d);',
    '  col = mix(col, uHaze, 0.22 * smoothstep(500.0, 4000.0, d));',
    '  gl_FragColor = vec4(col, 1.0);',
    '}'].join('\n');
  var SHEET_V = 'attribute vec3 aAt; uniform mat4 uViewProj; void main() { gl_Position = uViewProj * vec4(aAt, 1.0); }';
  var SHEET_F = 'precision mediump float; void main() { gl_FragColor = vec4(1.0); }';

  var Mirror = {
    steps: [],            // whose feet are making rings: [x, z, strength]
    wind: [1, 0],
    plane: 0, origin: [0, 0], sheets: null, armed: false
  };

  function multiply(a, b) { return global.GLX.mat.multiply(new Float32Array(16), a, b); }

  /* The camera reflected in the water, its near plane laid along the
     surface so that nothing below it (a tunnel) is ever drawn standing on
     its head above it. */
  function reflected(r, h) {
    var S = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * h, 0, 1]);
    var view = multiply(r.view, S);
    // the waterline as the reflected eye sees it
    var up = [view[4], view[5], view[6]];
    var at = [view[4] * h + view[12], view[5] * h + view[13], view[6] * h + view[14]];
    var c = [up[0], up[1], up[2], -(up[0] * at[0] + up[1] * at[1] + up[2] * at[2])];
    var P = new Float32Array(r.proj);
    var q = [((c[0] > 0 ? 1 : c[0] < 0 ? -1 : 0) + P[8]) / P[0], ((c[1] > 0 ? 1 : c[1] < 0 ? -1 : 0) + P[9]) / P[5], -1, (1 + P[10]) / P[14]];
    var dot = c[0] * q[0] + c[1] * q[1] + c[2] * q[2] + c[3] * q[3];
    if (Math.abs(dot) > 1e-6) {
      var s = 2 / dot;
      P[2] = c[0] * s; P[6] = c[1] * s; P[10] = c[2] * s + 1; P[14] = c[3] * s;
    }
    return { viewProj: multiply(P, view), sky: multiply(r.proj, view) };
  }

  function sheetMesh(gl, sheets, h) {
    var v = [];
    sheets.forEach(function (s) {
      v.push(s[0], h, s[2], s[1], h, s[3], s[1], h, s[2], s[0], h, s[2], s[0], h, s[3], s[1], h, s[3]);
    });
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    return { buf: buf, n: v.length / 3 };
  }

  function quad(r, p) {
    var gl = r.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, r.quadBuffer);
    gl.enableVertexAttribArray(p.attribs.aQuad);
    gl.vertexAttribDivisor(p.attribs.aQuad, 0);
    gl.vertexAttribPointer(p.attribs.aQuad, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  function pass(r, st, sky) {
    var gl = r.gl, h = Mirror.plane, G = global.GLX;
    if (!st.water) {
      st.water = G.compile(gl, SEE, WATER, 'windwagon water');
      st.sheet = G.compile(gl, SHEET_V, SHEET_F, 'windwagon sheet');
      if (!st.water || !st.sheet) { st.dead = true; sky.call(r); return; }
      st.steps = new Float32Array(64);
    }
    var eye = r.eye, viewProj = r.viewProj, inv = r.invViewProj;
    var m = reflected(r, h), W = r.width, H = r.height;
    // the sky, upside down (the sky's own shader through the reflected
    // camera; the water covers what it paints above the horizon -- which is
    // why the sky proper is painted again after it)
    r.invViewProj = G.mat.invert(new Float32Array(16), m.sky);
    sky.call(r);
    // the world, upside down
    r.viewProj = m.viewProj;
    r.eye = [eye[0], 2 * h - eye[1], eye[2]];
    gl.frontFace(gl.CW);
    r.drawScene();
    gl.frontFace(gl.CCW);
    r.viewProj = viewProj; r.eye = eye; r.invViewProj = inv;
    // take the picture
    gl.activeTexture(gl.TEXTURE1);
    if (!st.tex || st.w !== W || st.h !== H) {
      if (!st.tex) st.tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, st.tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.copyTexImage2D(gl.TEXTURE_2D, 0, gl.RGB, 0, 0, W, H, 0);
      st.w = W; st.h = H;
    } else {
      gl.bindTexture(gl.TEXTURE_2D, st.tex);
      gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, W, H);
    }
    // the sky again, right way up, and the water over everything below it
    sky.call(r);
    var p = st.water, u = p.uniforms, i, s;
    gl.useProgram(p);
    gl.disable(gl.DEPTH_TEST); gl.depthMask(false); gl.disable(gl.BLEND);
    gl.uniformMatrix4fv(u.uInvViewProj, false, inv);
    gl.uniform3fv(u.uEye, eye);
    gl.uniform1f(u.uPlane, h);
    gl.uniform1f(u.uTime, r.time % 1000);
    gl.uniform1i(u.uRefl, 1);
    gl.uniform2f(u.uSize, W, H);
    gl.uniform3fv(u.uSunDir, r.sky.sun);
    gl.uniform3fv(u.uTint, G.mat.hexToRgb(r.sky.tint));
    gl.uniform3fv(u.uHaze, r.fogColor);
    gl.uniform2f(u.uWind, Mirror.wind[0], Mirror.wind[1]);
    gl.uniform2f(u.uOrigin, Mirror.origin[0], Mirror.origin[1]);
    for (i = 0; i < 16; i++) {
      s = Mirror.steps[i];
      st.steps[i * 4] = s ? s[0] : 0; st.steps[i * 4 + 1] = s ? s[1] : 0;
      st.steps[i * 4 + 2] = 0; st.steps[i * 4 + 3] = s ? s[2] : 0;
    }
    gl.uniform4fv(u.uStep, st.steps);
    quad(r, p);
    gl.activeTexture(gl.TEXTURE0);
    // and the depth of the water alone, so whatever is sunk in it stays sunk
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    if (Mirror.sheets && Mirror.sheets.length) {
      if (!st.mesh || st.sheets !== Mirror.sheets) { st.mesh = sheetMesh(gl, Mirror.sheets, h - 0.02); st.sheets = Mirror.sheets; }
      gl.useProgram(st.sheet);
      gl.colorMask(false, false, false, false);
      gl.disable(gl.CULL_FACE);
      gl.bindBuffer(gl.ARRAY_BUFFER, st.mesh.buf);
      gl.enableVertexAttribArray(st.sheet.attribs.aAt);
      gl.vertexAttribDivisor(st.sheet.attribs.aAt, 0);
      gl.vertexAttribPointer(st.sheet.attribs.aAt, 3, gl.FLOAT, false, 0, 0);
      gl.uniformMatrix4fv(st.sheet.uniforms.uViewProj, false, viewProj);
      gl.drawArrays(gl.TRIANGLES, 0, st.mesh.n);
      gl.colorMask(true, true, true, true);
    }
  }

  function hang(r) {
    if (!r || !r.gl || !r.drawSky || !r.drawScene || !r.quadBuffer || r.transparentBackground) return;
    Mirror.armed = true;
    if (r.wwMirror) return;
    var st = r.wwMirror = {}, sky = r.drawSky;
    r.drawSky = function () {
      if (!Mirror.armed) {                       // the map has gone: so do we
        delete r.drawSky; delete r.wwMirror;
        return sky.call(this);
      }
      Mirror.armed = false;
      if (st.dead || !(this.eye[1] > Mirror.plane + 0.05)) { sky.call(this); return; }
      try { pass(this, st, sky); } catch (err) {
        st.dead = true;
        if (global.console) console.error('the mirror:', err);
        sky.call(this);
      }
    };
  }

  var Rigs = global.Rigs;
  if (Rigs) {
    Rigs.register('ww_mirror', function (spec, ctx) {
      Mirror.plane = spec.plane || 0;
      Mirror.origin = [spec.p[0], spec.p[2]];
      Mirror.sheets = spec.sheets || null;
      return {
        radius: 1e6,
        draw: function (pen, t) {
          var ps = ctx.players ? ctx.players() : [];
          Mirror.steps = [];
          for (var i = 0; i < ps.length && i < 16; i++) {
            var q = ps[i].pos;
            if (q && q[1] < Mirror.plane + 0.7) Mirror.steps.push([q[0], q[2], 1]);
          }
          hang(pen.r);
        }
      };
    });
  }
})(window);
