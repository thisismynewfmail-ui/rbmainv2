/* POCKET WORLDS -- the renderer.

   The same look as the platform's own renderer (static/js/engine/
   renderer.js): the same primitives and sculpted shapes, studs, materials,
   decal atlas and wrapped plastic light -- and the same calls (push,
   pushRaw, setSky, queueTag...), so the animals, mannequins, pets, particles
   and prop kits written for it draw here unchanged.  What it adds is what a
   phone game needs:

     groups      a list of parts baked into buffers of its own that moves,
                 turns, scales, fades, greys, glows or flashes as one thing
                 for the price of a few numbers (a pop-up house, a chunk of
                 track, a ball with three hundred things stuck to it)
     prefabs     a list of parts stamped many times a frame (coins, birds)
     shadows     the sun's, soft, round wherever the play is
     the bend    distant ground curving away under the horizon
     paint       colour spreading through a grey world from a point
     a camera    that knows a phone's shape: it holds a width in portrait and
                 a height in landscape, shakes, punches and shifts its lens
                 clear of the thumbs
     quality     a frame that takes too long costs resolution, never play

   Parts are the platform's own: {t: 'box', p: [x, y, z], s: [w, h, d],
   r: [rx, ry, rz], c: '#rrggbb', m: 'metal' | 'neon' | 'glass' | 'grass',
   a: alpha, st: 1 for studs, dec: decal name (or a sign, 't~TEXT~bg~fg~
   aspect'), dw: 1 to print the decal all the way round}.

   One frame:  g.beginFrame(dt); ...push / stamp / draw things...; g.render();
*/
(function (global) {
  'use strict';

  var PK = global.PK;
  var M = GLX.mat;
  var X = PK.xf;
  var STRIDE = 28;
  var rgb = PK.color.rgb;
  var MATERIAL = { plastic: 0, metal: 1, neon: 2, glass: 3, grass: 4, wood: 0 };

  // ================================================================ shaders
  var ATTRS = ['aPosition', 'aNormal', 'aUV', 'aModel0', 'aModel1', 'aModel2', 'aModel3',
               'aColor', 'aParams', 'aDecal'];

  var BEND = [
    'uniform vec4 uBendO;',      // the point the world bends away from; w: how far before it starts
    'uniform vec4 uBendK;',      // x, y, z bend per unit squared
    'uniform vec3 uBendDir;',    // which way is "away"
    'vec3 bent(vec3 p) {',
    '  float d = max(0.0, dot(p - uBendO.xyz, uBendDir) - uBendO.w);',
    '  return p + uBendK.xyz * d * d;',
    '}'
  ].join('\n');

  var VERT = [
    'precision highp float;',
    'attribute vec3 aPosition; attribute vec3 aNormal; attribute vec2 aUV;',
    'attribute vec4 aModel0; attribute vec4 aModel1; attribute vec4 aModel2; attribute vec4 aModel3;',
    'attribute vec4 aColor; attribute vec4 aParams; attribute vec4 aDecal;',
    'uniform mat4 uViewProj; uniform mat4 uGroup; uniform mat4 uShadowMat; uniform float uOutline;',
    BEND,
    'varying vec3 vColor; varying float vAlpha; varying vec3 vNormal; varying vec3 vWorld;',
    'varying vec3 vLocal; varying vec3 vFaceNormal; varying vec2 vUV; varying vec4 vParams;',
    'varying vec4 vDecal; varying vec3 vShadow;',
    'void main() {',
    '  mat4 model = mat4(aModel0, aModel1, aModel2, aModel3);',
    '  vec3 scale = vec3(length(aModel0.xyz), length(aModel1.xyz), length(aModel2.xyz));',
    '  vec4 world = uGroup * (model * vec4(aPosition, 1.0));',
    '  vLocal = aPosition * scale;',
    // the platform's own way: a part's normals are turned, never re-measured,
    // which is what the sculpted shapes were shaded for
    '  mat3 nm = mat3(aModel0.xyz / max(scale.x, 1e-4), aModel1.xyz / max(scale.y, 1e-4),',
    '                 aModel2.xyz / max(scale.z, 1e-4));',
    '  mat3 gm = mat3(uGroup[0].xyz / max(length(uGroup[0].xyz), 1e-4),',
    '                 uGroup[1].xyz / max(length(uGroup[1].xyz), 1e-4),',
    '                 uGroup[2].xyz / max(length(uGroup[2].xyz), 1e-4));',
    '  vNormal = normalize(gm * (nm * aNormal));',
    '  world.xyz += vNormal * uOutline;',
    '  vWorld = world.xyz;',
    '  vFaceNormal = aNormal;',
    '  vColor = aColor.rgb; vAlpha = aColor.a; vUV = aUV; vParams = aParams; vDecal = aDecal;',
    '  vec4 sp = uShadowMat * vec4(world.xyz + vNormal * 0.09, 1.0);',
    '  vShadow = sp.xyz * 0.5 + 0.5;',
    '  gl_Position = uViewProj * vec4(bent(world.xyz), 1.0);',
    '}'
  ].join('\n');

  var FRAG = [
    'precision highp float;',
    'varying vec3 vColor; varying float vAlpha; varying vec3 vNormal; varying vec3 vWorld;',
    'varying vec3 vLocal; varying vec3 vFaceNormal; varying vec2 vUV; varying vec4 vParams;',
    'varying vec4 vDecal; varying vec3 vShadow;',
    'uniform vec3 uSunDir; uniform vec3 uSunColor; uniform vec3 uSkyColor; uniform vec3 uGroundColor;',
    'uniform vec3 uFogColor; uniform vec3 uEye; uniform vec4 uFog; uniform vec4 uFogLow;',
    'uniform sampler2D uAtlas; uniform float uTime;',
    'uniform vec4 uGroupFx;',     // alpha, grey, glow, hologram
    'uniform vec4 uFlash;',       // a colour, and how much of it
    'uniform vec4 uPaint; uniform vec4 uPaintK;',   // centre + radius; on, softness, ink r, unused
    'uniform vec3 uGrade;',       // exposure, saturation, shadow strength
    '#ifdef SHADOWS',
    'uniform highp sampler2DShadow uShadowMap; uniform float uShadowTexel;',
    '#endif',
    '',
    'float studPattern(vec2 p) {',
    '  vec2 cell = fract(p) - 0.5;',
    '  float d = length(cell);',
    '  float w = max(fwidth(p.x) + fwidth(p.y), 0.0001);',
    '  float seen = clamp(1.4 - w * 2.2, 0.0, 1.0);',       // studs melt into the distance rather than shimmer
    '  float ring = smoothstep(0.30, 0.26, d);',
    '  float lip = smoothstep(0.34, 0.30, d) - ring;',
    '  return (ring * 0.10 + lip * -0.16) * seen;',
    '}',
    'float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    '',
    'float sunlight(vec3 n) {',
    '#ifdef SHADOWS',
    '  if (uGrade.z <= 0.0) return 1.0;',
    '  vec3 s = vShadow;',
    '  vec2 e = abs(s.xy - 0.5);',
    '  float edge = smoothstep(0.5, 0.42, max(e.x, e.y));',
    '  if (edge <= 0.0 || s.z >= 1.0) return 1.0;',
    '  float b = 0.0011, t = uShadowTexel, sum = 0.0;',
    '  sum += texture(uShadowMap, vec3(s.xy + vec2(-0.6, -1.3) * t, s.z - b));',
    '  sum += texture(uShadowMap, vec3(s.xy + vec2(1.3, -0.6) * t, s.z - b));',
    '  sum += texture(uShadowMap, vec3(s.xy + vec2(0.6, 1.3) * t, s.z - b));',
    '  sum += texture(uShadowMap, vec3(s.xy + vec2(-1.3, 0.6) * t, s.z - b));',
    '  return mix(1.0, sum * 0.25, edge * uGrade.z);',
    '#else',
    '  return 1.0;',
    '#endif',
    '}',
    '',
    'void main() {',
    '  vec3 normal = normalize(vNormal);',
    '  vec3 base = vColor;',
    '  float material = vParams.y;',
    '  float alpha = vAlpha;',
    '  if (vParams.x > 0.5 && normal.y > 0.75) base += studPattern(vLocal.xz + vec2(0.5));',
    '  if (material > 3.5 && material < 4.5) base *= 0.93 + hash(floor(vWorld.xz * 0.7)) * 0.14;',
    '  bool sticker = vAlpha < 0.0;',
    '  if (sticker) alpha = 0.0;',
    '  if (vDecal.z > 0.0 && (vDecal.w > 1.5 || vFaceNormal.z > 0.6)) {',
    '    vec2 duv = vec2(vUV.x, 1.0 - vUV.y) * vDecal.z + vDecal.xy;',
    '    vec4 tex = texture2D(uAtlas, duv);',
    '    base = mix(base, tex.rgb, tex.a);',
    '    if (sticker) { base = tex.rgb; alpha = tex.a * -vAlpha; }',
    '  }',
    '  if (sticker && alpha < 0.01) discard;',
    '',
    '  vec3 lightDir = normalize(uSunDir);',
    '  float ndl = max(dot(normal, lightDir), 0.0);',
    '  float sun = (ndl > 0.0) ? sunlight(normal) : 1.0;',
    '  float wrapped = mix(0.24, ndl * 0.62 + 0.38, sun);',
    '  float hemi = normal.y * 0.5 + 0.5;',
    '  vec3 ambient = mix(uGroundColor, uSkyColor, hemi);',
    '  vec3 lit = base * (ambient + uSunColor * wrapped * 0.60);',
    '',
    '  if (material > 0.5 && material < 1.5) {',
    '    vec3 viewDir = normalize(uEye - vWorld);',
    '    vec3 h = normalize(viewDir + lightDir);',
    '    lit += uSunColor * pow(max(dot(normal, h), 0.0), 42.0) * 0.85 * sun;',
    '    lit *= 1.04;',
    '  } else if (material > 1.5 && material < 2.5) {',
    '    lit = base * (1.25 + 0.12 * sin(uTime * 3.0));',
    '  } else if (material > 2.5 && material < 3.5) {',
    '    vec3 viewDir = normalize(uEye - vWorld);',
    '    float fres = pow(1.0 - max(dot(normal, viewDir), 0.0), 3.0);',
    '    lit += vec3(0.35) * fres;',
    '    alpha = min(1.0, alpha + fres * 0.35);',
    '  }',
    '  float glow = clamp(vParams.z + uGroupFx.z, 0.0, 1.0);',
    '  if (glow > 0.0) lit = mix(lit, base * 1.18, glow);',
    '',
    '  float grey = uGroupFx.y;',
    '  if (uPaintK.x > 0.0) {',
    '    float out_ = smoothstep(uPaint.w - uPaintK.y, uPaint.w, distance(vWorld, uPaint.xyz));',
    '    grey = max(grey, out_ * uPaintK.x);',
    '  }',
    '  if (grey > 0.0) {',
    '    float g = 0.16 + 0.80 * dot(lit, vec3(0.299, 0.587, 0.114));',   // asleep, not in mourning
    '    lit = mix(lit, vec3(g) * vec3(0.95, 0.97, 1.02), grey);',
    '  }',
    '  lit = mix(lit, uFlash.rgb, max(uFlash.a * step(uGroupFx.w, 0.0), vParams.w));',
    '',
    '  float dist = length(uEye - vWorld);',
    '  float fog = clamp((dist - uFog.x) / max(uFog.y - uFog.x, 0.001), 0.0, 1.0);',
    '  fog = fog * fog * uFog.z;',
    '  fog = max(fog, clamp((uFogLow.x - vWorld.y) * uFogLow.y, 0.0, 1.0) * uFogLow.z);',
    '  vec3 color = mix(lit, uFogColor, fog);',
    '  if (uGroupFx.w > 0.0) {',      // a hologram: the shape of a thing that is not there yet
    '    vec3 viewDir = normalize(uEye - vWorld);',
    '    float fres = pow(1.0 - abs(dot(normal, viewDir)), 1.6);',
    '    float scan = 0.82 + 0.18 * sin(vWorld.y * 9.0 - uTime * 5.0);',
    '    color = mix(color, uFlash.rgb * (0.7 + fres * 0.8) * scan, uGroupFx.w);',
    '    alpha *= mix(1.0, 0.20 + fres * 0.62, uGroupFx.w);',
    '  }',
    '  float l = dot(color, vec3(0.299, 0.587, 0.114));',
    '  color = mix(vec3(l), color, uGrade.y) * uGrade.x;',
    '  gl_FragColor = vec4(color, alpha * uGroupFx.x);',
    '}'
  ].join('\n');

  var DEPTH_VERT = [
    'precision highp float;',
    'attribute vec3 aPosition; attribute vec4 aModel0; attribute vec4 aModel1;',
    'attribute vec4 aModel2; attribute vec4 aModel3;',
    'uniform mat4 uShadowMat; uniform mat4 uGroup;',
    'void main() {',
    '  mat4 model = mat4(aModel0, aModel1, aModel2, aModel3);',
    '  gl_Position = uShadowMat * (uGroup * (model * vec4(aPosition, 1.0)));',
    '}'
  ].join('\n');
  var DEPTH_FRAG = 'precision mediump float;\nvoid main() { gl_FragColor = vec4(1.0); }';

  var SKY_VERT = [
    'precision highp float;',
    'attribute vec2 aQuad; uniform mat4 uInvViewProj; varying vec3 vRay;',
    'void main() {',
    '  vec4 near = uInvViewProj * vec4(aQuad, -1.0, 1.0);',
    '  vec4 far = uInvViewProj * vec4(aQuad, 1.0, 1.0);',
    '  vRay = (far.xyz / far.w) - (near.xyz / near.w);',
    '  gl_Position = vec4(aQuad, 0.999999, 1.0);',
    '}'
  ].join('\n');

  /* The platform's sky -- a gradient, a sun and drifting clouds -- with
     stars, a disc for the sun or a moon, and a colour for looking down.  It
     is drawn after everything solid, so it only costs what shows. */
  var SKY_FRAG = [
    'precision highp float;',
    'varying vec3 vRay;',
    'uniform vec3 uTop; uniform vec3 uHorizon; uniform vec3 uBottom; uniform vec3 uSunDir;',
    'uniform vec3 uTint; uniform vec3 uCloudTint; uniform float uClouds; uniform float uStars;',
    'uniform vec4 uDisc; uniform float uTime; uniform vec3 uGrade;',
    'float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    'float noise(vec2 p) {',
    '  vec2 i = floor(p), f = fract(p);',
    '  f = f * f * (3.0 - 2.0 * f);',
    '  float a = hash(i), b = hash(i + vec2(1.0, 0.0));',
    '  float c = hash(i + vec2(0.0, 1.0)), d = hash(i + vec2(1.0, 1.0));',
    '  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);',
    '}',
    'float fbm(vec2 p) {',
    '  float v = 0.0, amp = 0.5;',
    '  for (int i = 0; i < 4; i++) { v += amp * noise(p); p *= 2.03; amp *= 0.5; }',
    '  return v;',
    '}',
    'void main() {',
    '  vec3 dir = normalize(vRay);',
    '  float h = clamp(dir.y * 1.4 + 0.12, 0.0, 1.0);',
    '  vec3 sky = mix(uHorizon, uTop, pow(h, 0.72));',
    '  sky = mix(sky, uBottom, smoothstep(-0.02, -0.38, dir.y));',
    '  float sun = max(dot(dir, normalize(uSunDir)), 0.0);',
    '  if (uStars > 0.0 && dir.y > 0.0) {',
    '    vec2 sp = dir.xz / (abs(dir.y) + 0.35) * 46.0;',
    '    vec2 cell = floor(sp);',
    '    float pick = hash(cell);',
    '    vec2 at = vec2(hash(cell + 7.1), hash(cell + 3.7)) * 0.7 + 0.15;',
    '    float d = length(fract(sp) - at);',
    '    float tw = 0.6 + 0.4 * sin(uTime * (1.0 + pick * 3.0) + pick * 40.0);',
    '    sky += vec3(1.0, 0.98, 0.92) * smoothstep(0.10, 0.02, d) * step(0.80, pick) * tw * uStars * smoothstep(0.0, 0.18, dir.y);',
    '  }',
    '  sky += uTint * pow(sun, 90.0) * 1.1 + uTint * pow(sun, 6.0) * 0.16;',
    '  if (uDisc.w > 0.0) {',
    '    float edge = cos(uDisc.w);',
    '    sky = mix(sky, uDisc.rgb, smoothstep(edge - 0.0009, edge + 0.0004, sun));',
    '  }',
    '  if (uClouds > 0.0 && dir.y > -0.02) {',
    '    vec2 uv = dir.xz / max(dir.y + 0.16, 0.05);',
    '    float t = uTime * 0.006;',
    '    float clouds = fbm(uv * 0.55 + vec2(t, t * 0.4));',
    '    clouds = smoothstep(0.38, 0.76, clouds) * uClouds;',
    '    float shade = 0.55 + 0.45 * smoothstep(0.35, 0.8, noise(uv * 1.7 - vec2(t)));',
    '    vec3 cloudColor = mix(uCloudTint * 0.74, uCloudTint, shade);',
    '    clouds *= smoothstep(0.0, 0.22, dir.y);',
    '    sky = mix(sky, cloudColor, clamp(clouds, 0.0, 1.0));',
    '  }',
    '  float l = dot(sky, vec3(0.299, 0.587, 0.114));',
    '  sky = mix(vec3(l), sky, uGrade.y) * uGrade.x;',
    '  gl_FragColor = vec4(sky, 1.0);',
    '}'
  ].join('\n');

  var RIB_VERT = [
    'precision highp float;',
    'attribute vec3 aPos; attribute vec4 aCol; attribute float aSide;',
    'uniform mat4 uViewProj;', BEND,
    'varying vec4 vCol; varying float vSide;',
    'void main() { vCol = aCol; vSide = aSide; gl_Position = uViewProj * vec4(bent(aPos), 1.0); }'
  ].join('\n');
  var RIB_FRAG = [
    'precision mediump float;',
    'varying vec4 vCol; varying float vSide;',
    'void main() { float e = 1.0 - vSide * vSide; gl_FragColor = vec4(vCol.rgb, vCol.a * smoothstep(0.0, 0.45, e)); }'
  ].join('\n');

  var TAG_VERT = [
    'precision highp float;',
    'attribute vec2 aQuad; uniform mat4 uViewProj; uniform vec3 uCenter; uniform vec3 uRight;',
    'uniform vec3 uUp; uniform vec2 uSize; varying vec2 vUV;',
    'void main() {',
    '  vUV = aQuad * 0.5 + 0.5;',
    '  gl_Position = uViewProj * vec4(uCenter + uRight * (aQuad.x * uSize.x) + uUp * (aQuad.y * uSize.y), 1.0);',
    '}'
  ].join('\n');
  var TAG_FRAG = [
    'precision mediump float;',
    'varying vec2 vUV; uniform sampler2D uTex; uniform float uOpacity;',
    'void main() { vec4 c = texture2D(uTex, vUV); gl_FragColor = vec4(c.rgb, c.a * uOpacity); }'
  ].join('\n');

  /* One source for both WebGLs: written in the old dialect, dressed for the
     new one where there is one (which is also where shadows live). */
  function build(gl, vs, fs, name, defines) {
    var v2 = gl.__version === 2;
    function dress(src, vertex) {
      if (!v2) return (vertex ? '' : '#extension GL_OES_standard_derivatives : enable\n') + src;
      var head = '#version 300 es\n' + (defines || '');
      if (vertex) head += '#define attribute in\n#define varying out\n';
      else head += '#define varying in\n#define texture2D texture\n#define gl_FragColor pk_out\n';
      src = src.replace('precision highp float;', 'precision highp float;' + (vertex ? '' : '\nout vec4 pk_out;'))
               .replace('precision mediump float;', 'precision mediump float;' + (vertex ? '' : '\nout vec4 pk_out;'));
      return head + src;
    }
    function shader(type, source) {
      var sh = gl.createShader(type);
      gl.shaderSource(sh, source);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
        console.error('[pocket ' + name + '] ' + gl.getShaderInfoLog(sh));
        return null;
      }
      return sh;
    }
    var a = shader(gl.VERTEX_SHADER, dress(vs, true)), b = shader(gl.FRAGMENT_SHADER, dress(fs, false));
    if (!a || !b) return null;
    var p = gl.createProgram();
    gl.attachShader(p, a);
    gl.attachShader(p, b);
    // the same slots in every program, so one vertex array serves them all
    ATTRS.forEach(function (n, i) { gl.bindAttribLocation(p, i, n); });
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      console.error('[pocket link ' + name + '] ' + gl.getProgramInfoLog(p));
      return null;
    }
    gl.deleteShader(a);
    gl.deleteShader(b);
    p.u = {};
    var n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (var i = 0; i < n; i++) {
      var info = gl.getActiveUniform(p, i), un = info.name.replace(/\[0\]$/, '');
      p.u[un] = gl.getUniformLocation(p, un);
    }
    p.attr = {};
    n = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES);
    for (i = 0; i < n; i++) {
      var ai = gl.getActiveAttrib(p, i);
      p.attr[ai.name] = gl.getAttribLocation(p, ai.name);
    }
    return p;
  }

  // ================================================================ batches
  /* One mesh, many instances.  A batch that is refilled every frame keeps
     its arrays; one that is baked once lets them go after the upload. */
  function Batch(g, kind, baked) {
    this.g = g;
    this.mesh = g.mesh(kind);
    this.data = new Float32Array(STRIDE * (baked ? 8 : 64));
    this.cap = baked ? 8 : 64;
    this.count = 0;
    this.buffer = null;
    this.vao = null;
    this.dirty = true;
    this.baked = baked;
    this.size = 0;
  }
  Batch.prototype.slot = function () {
    if (this.count >= this.cap) {
      var next = new Float32Array(this.data.length * 2);
      next.set(this.data);
      this.data = next;
      this.cap *= 2;
    }
    this.dirty = true;
    return (this.count++) * STRIDE;
  };
  Batch.prototype.pointers = function () {
    var gl = this.g.gl, i;
    gl.bindBuffer(gl.ARRAY_BUFFER, this.mesh.vbo);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 32, 0); gl.vertexAttribDivisor(0, 0);
    gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 32, 12); gl.vertexAttribDivisor(1, 0);
    gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 32, 24); gl.vertexAttribDivisor(2, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
    for (i = 0; i < 7; i++) {
      gl.enableVertexAttribArray(3 + i);
      gl.vertexAttribPointer(3 + i, 4, gl.FLOAT, false, STRIDE * 4, i * 16);
      gl.vertexAttribDivisor(3 + i, 1);
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.mesh.ibo);
  };
  Batch.prototype.ready = function () {
    var gl = this.g.gl;
    if (!this.buffer) this.buffer = gl.createBuffer();
    if (this.dirty) {
      gl.bindBuffer(gl.ARRAY_BUFFER, this.buffer);
      var view = this.data.subarray(0, this.count * STRIDE);
      if (this.baked) gl.bufferData(gl.ARRAY_BUFFER, view, gl.STATIC_DRAW);
      else {
        // a fresh store each frame (the driver need not wait for the last
        // one to be drawn), sized with room to grow
        this.size = Math.max(this.size, this.data.byteLength);
        gl.bufferData(gl.ARRAY_BUFFER, this.size, gl.DYNAMIC_DRAW);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, view);
      }
      this.dirty = false;
      if (this.baked) this.data = null;
    }
    if (!this.g.novao) {
      if (!this.vao) {
        this.vao = gl.createVertexArray();
        gl.bindVertexArray(this.vao);
        this.pointers();
      } else gl.bindVertexArray(this.vao);
    } else this.pointers();
  };
  Batch.prototype.draw = function () {
    if (!this.count) return;
    this.ready();
    var gl = this.g.gl;
    gl.drawElementsInstanced(gl.TRIANGLES, this.mesh.count, this.mesh.type, 0, this.count);
    this.g.stats.draws++;
    this.g.stats.instances += this.count;
  };
  Batch.prototype.free = function () {
    var gl = this.g.gl;
    if (this.buffer) gl.deleteBuffer(this.buffer);
    if (this.vao) gl.deleteVertexArray(this.vao);
    this.buffer = this.vao = null;
    this.data = null;
    this.count = 0;
  };

  function look(d, o, c, alpha, st, material, glow, flash, decal, wrap) {
    d[o + 16] = c[0]; d[o + 17] = c[1]; d[o + 18] = c[2]; d[o + 19] = alpha;
    d[o + 20] = st ? 1 : 0; d[o + 21] = material; d[o + 22] = glow; d[o + 23] = flash;
    if (decal) { d[o + 24] = decal.u; d[o + 25] = decal.v; d[o + 26] = decal.s; d[o + 27] = wrap ? 2 : 1; }
    else { d[o + 24] = 0; d[o + 25] = 0; d[o + 26] = 0; d[o + 27] = 0; }
  }
  /* a 3x4 turn-and-move into the column-major slots of an instance */
  function putXf(d, o, m) {
    d[o] = m[0]; d[o + 1] = m[4]; d[o + 2] = m[8]; d[o + 3] = 0;
    d[o + 4] = m[1]; d[o + 5] = m[5]; d[o + 6] = m[9]; d[o + 7] = 0;
    d[o + 8] = m[2]; d[o + 9] = m[6]; d[o + 10] = m[10]; d[o + 11] = 0;
    d[o + 12] = m[3]; d[o + 13] = m[7]; d[o + 14] = m[11]; d[o + 15] = 1;
  }
  function mat4of(m, out) { putXf(out, 0, m); return out; }
  function clear(part) { return part.a !== undefined && part.a < 0.999; }

  /* The bend moves corners, so one great box of ground stays flat under it.
     'slab' is a box cut 12 by 12 (a floor), 'strip' one cut 24 along z (a
     road): use them for ground wherever the world curves. */
  function slab(nx, nz) {
    var P = [], N = [], U = [], I = [], i, j, b;
    function v(x, y, z, a, c, d, u, w) { P.push(x, y, z); N.push(a, c, d); U.push(u, w); return P.length / 3 - 1; }
    function face(nu, nv, fn) {
      b = P.length / 3;
      for (j = 0; j <= nv; j++) for (i = 0; i <= nu; i++) fn(i / nu, j / nv);
      for (j = 0; j < nv; j++) for (i = 0; i < nu; i++) { var a = b + j * (nu + 1) + i, c = a + nu + 1; I.push(a, a + 1, c + 1, a, c + 1, c); }
    }
    face(nx, nz, function (a, c) { v(a - 0.5, 0.5, 0.5 - c, 0, 1, 0, a, c); });
    face(nx, nz, function (a, c) { v(a - 0.5, -0.5, c - 0.5, 0, -1, 0, a, c); });
    face(nx, 1, function (a, c) { v(a - 0.5, c - 0.5, 0.5, 0, 0, 1, a, c); });
    face(nx, 1, function (a, c) { v(0.5 - a, c - 0.5, -0.5, 0, 0, -1, a, c); });
    face(nz, 1, function (a, c) { v(0.5, c - 0.5, 0.5 - a, 1, 0, 0, a, c); });
    face(nz, 1, function (a, c) { v(-0.5, c - 0.5, a - 0.5, -1, 0, 0, a, c); });
    return { positions: new Float32Array(P), normals: new Float32Array(N), uvs: new Float32Array(U), indices: new Uint16Array(I) };
  }

  // ================================================================= groups
  /* Parts baked together.  Move it by pos / rot / scl (or hand it a whole
     transform in .m, or hang it off another group with .parent):

       var house = g.group(parts);
       house.pos = [10, 0, 40]; house.rot[1] = 0.3; house.scl = [1, k, 1];
       house.alpha = 0.5; house.grey = 1; house.glow = 0.4;
       house.flash = [1, 1, 1, 0.6];          // towards a colour, by this much
       house.holo = 1; house.holoColor = '#7ad8ff';
       house.outline = 0.1; house.outlineColor = '#ffd95e';
       house.free();                          // when it is gone for good
  */
  function Group(g, parts, opts) {
    this.g = g;
    this.pos = [0, 0, 0]; this.rot = [0, 0, 0]; this.scl = [1, 1, 1];
    this.m = null; this.parent = null;
    this.visible = true; this.alpha = 1; this.grey = 0; this.glow = 0; this.flash = null;
    this.holo = 0; this.holoColor = '#7ad8ff'; this.outline = 0; this.outlineColor = '#ffffff';
    this.cast = true; this.cull = true; this.world = X.identity();
    this.solid = {}; this.see = {}; this.bounds = [0, 0, 0, 0]; this.count = 0;
    this.listed = !(opts && opts.loose);
    if (opts) for (var k in opts) if (k !== 'loose') this[k] = opts[k];
    this.set(parts || []);
  }
  Group.prototype.set = function (parts) {
    var k, self = this, g = this.g;
    for (k in this.solid) this.solid[k].free();
    for (k in this.see) this.see[k].free();
    this.solid = {}; this.see = {};
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    parts.forEach(function (p) {
      var kind = g.known(p.t);
      var set = clear(p) ? self.see : self.solid;
      var b = set[kind] || (set[kind] = new Batch(g, kind, true));
      g.write(b, p, 0, 0, 0);
      var r = Math.sqrt(p.s[0] * p.s[0] + p.s[1] * p.s[1] + p.s[2] * p.s[2]) / 2;
      for (var i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], p.p[i] - r); hi[i] = Math.max(hi[i], p.p[i] + r); }
    });
    this.count = parts.length;
    if (parts.length) {
      this.bounds = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2,
                     Math.sqrt((hi[0] - lo[0]) * (hi[0] - lo[0]) + (hi[1] - lo[1]) * (hi[1] - lo[1]) + (hi[2] - lo[2]) * (hi[2] - lo[2])) / 2];
    }
    this.box = { lo: lo, hi: hi };
    return this;
  };
  Group.prototype.at = function (x, y, z) { this.pos[0] = x; this.pos[1] = y; this.pos[2] = z; return this; };
  Group.prototype.turn = function (rx, ry, rz) { this.rot[0] = rx; this.rot[1] = ry; this.rot[2] = rz; return this; };
  Group.prototype.size = function (x, y, z) {
    this.scl[0] = x; this.scl[1] = y === undefined ? x : y; this.scl[2] = z === undefined ? x : z;
    return this;
  };
  Group.prototype.xform = function () {
    var m = this.m || X.make(this.pos[0], this.pos[1], this.pos[2], this.rot[0], this.rot[1], this.rot[2],
                             this.scl[0], this.scl[1], this.scl[2]);
    return this.parent ? X.mul(this.parent.xform(), m) : m;
  };
  /* where a point of the group's own is in the world */
  Group.prototype.point = function (x, y, z) { return X.point(this.xform(), x, y, z); };
  Group.prototype.free = function () {
    for (var k in this.solid) this.solid[k].free();
    for (k in this.see) this.see[k].free();
    this.solid = {}; this.see = {};
    this.dead = true;
    var i = this.g.groups.indexOf(this);
    if (i >= 0) this.g.groups.splice(i, 1);
  };

  // ============================================================== the camera
  /* eye, target, fov (degrees, top to bottom).  ``hfov`` holds at least that
     much side to side whatever the phone's shape.  ``shift`` slides the
     picture up (positive) out from under the thumbs, in halves of the
     screen: 0.2 puts what you look at a tenth of the screen higher. */
  function Camera() {
    this.eye = [0, 10, -18]; this.target = [0, 3, 0]; this.fov = 55; this.hfov = 0; this.roll = 0;
    this.near = 0.4; this.far = 420; this.shift = [0, 0]; this.up = [0, 1, 0];
    this.lift = [0, 0];                         // the shell's own shift, under the results
    this.trauma = 0; this.shakeMax = 1; this.t = 0;
    this.kickFov = new PK.Spring(0, 2.4, 0.7);
    this.punchX = new PK.Spring(0, 4, 0.45); this.punchY = new PK.Spring(0, 4, 0.45); this.punchZ = new PK.Spring(0, 4, 0.5);
    this.calm = PK.device.calm();
  }
  /* a jolt: 0.2 a bump, 0.5 a crash, 1 the end of the world */
  Camera.prototype.shake = function (amount) {
    if (this.calm) return;
    this.trauma = Math.min(1, this.trauma + amount);
  };
  Camera.prototype.punch = function (x, y, z) {
    if (this.calm) return;
    this.punchX.kick(x || 0); this.punchY.kick(y || 0); this.punchZ.kick(z || 0);
  };
  Camera.prototype.zoomKick = function (deg) { if (!this.calm) this.kickFov.kick(deg * 10); };
  Camera.prototype.follow = function (eye, target, rate, dt) {
    var k = 1 - Math.exp(-rate * dt);
    for (var i = 0; i < 3; i++) {
      this.eye[i] += (eye[i] - this.eye[i]) * k;
      this.target[i] += (target[i] - this.target[i]) * k;
    }
  };
  Camera.prototype.set = function (eye, target, fov) {
    this.eye = eye.slice(); this.target = target.slice();
    if (fov) this.fov = fov;
  };
  Camera.prototype.step = function (dt) {
    this.t += dt;
    this.trauma = Math.max(0, this.trauma - dt * 1.5);
    this.kickFov.update(dt); this.punchX.update(dt); this.punchY.update(dt); this.punchZ.update(dt);
  };

  // ============================================================ the renderer
  function Gfx(canvas, opts) {
    opts = opts || {};
    this.canvas = canvas;
    var gl = GLX.createContext(canvas, { antialias: opts.antialias !== false, alpha: false,
                                         preserveDrawingBuffer: !!opts.keep });
    if (!gl) { this.failed = true; return; }
    this.gl = gl;
    this.novao = !!gl.__noVAO;
    if (gl.__version === 1) gl.getExtension('OES_standard_derivatives');
    this.cam = new Camera();
    this.groups = [];
    this.meshes_ = Geometry.build();
    this.meshes_.slab = slab(12, 12);
    this.meshes_.strip = slab(2, 24);
    this.meshCache = {};
    this.dyn = {}; this.dynSee = {};
    this.stats = { draws: 0, instances: 0 };
    this.time = 0;
    this.view = M.identity(); this.proj = M.identity(); this.viewProj = M.identity(); this.invViewProj = M.identity();
    this.eye = [0, 10, 0]; this.forward = [0, 0, 1]; this.right = [-1, 0, 0]; this.up = [0, 1, 0];
    this.planes = [];
    this.pixelRatio = 1; this.renderScale = 1; this.width = 1; this.height = 1; this.aspect = 1;
    this.ribbons = [];
    this.tagCache = {}; this.tagQueue = [];
    this.bend = { origin: [0, 0, 0], start: 30, k: [0, 0, 0], dir: [0, 0, 1] };
    this.paint = { on: 0, p: [0, 0, 0], r: 1e6, soft: 6 };
    this.exposure = 1; this.saturation = 1;
    this.shadow = { on: gl.__version === 2, size: 46, center: null, strength: 1, res: 0, map: 0 };
    this.fogLow = [-1e6, 0, 0];
    this.quality = opts.quality || 'high';

    var want = gl.__version === 2;
    this.progShade = build(gl, VERT, FRAG, 'scene', want ? '#define SHADOWS 1\n' : '');
    if (!this.progShade && want) { this.shadow.on = false; this.progShade = build(gl, VERT, FRAG, 'scene', ''); }
    this.progDepth = this.shadow.on ? build(gl, DEPTH_VERT, DEPTH_FRAG, 'depth') : null;
    this.progSky = build(gl, SKY_VERT, SKY_FRAG, 'sky');
    this.progRib = build(gl, RIB_VERT, RIB_FRAG, 'ribbon');
    this.progTag = build(gl, TAG_VERT, TAG_FRAG, 'tag');
    if (!this.progShade) { this.failed = true; return; }

    Textures.prewarm();
    this.atlas = Textures.uploadAtlas(gl);
    this.atlasVersion = Textures.version;
    // signs and faces seen at a slant stay sharp
    var sharp = gl.getExtension('EXT_texture_filter_anisotropic');
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT) || 1));
    this.quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    this.tagQuad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.tagQuad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1]), gl.STATIC_DRAW);
    this.ribBuffer = gl.createBuffer();
    this.ribData = new Float32Array(8 * 4096);
    this.shadowMat = M.identity();
    this.mat = new Float32Array(16);
    this.look({});
    this.setQuality(this.quality);
    this.resize();
  }

  // ------------------------------------------------------------- meshes
  Gfx.prototype.known = function (kind) {
    kind = kind || 'box';
    if (this.meshes_[kind]) return kind;
    if (kind !== 'box' && !this['?' + kind]) { this['?' + kind] = 1; console.warn('no mesh called ' + kind); }
    return 'box';
  };
  Gfx.prototype.mesh = function (kind) {
    var hit = this.meshCache[kind];
    if (hit) return hit;
    var gl = this.gl, m = this.meshes_[kind], n = m.positions.length / 3;
    var data = new Float32Array(n * 8);
    for (var i = 0; i < n; i++) {
      data[i * 8] = m.positions[i * 3]; data[i * 8 + 1] = m.positions[i * 3 + 1]; data[i * 8 + 2] = m.positions[i * 3 + 2];
      data[i * 8 + 3] = m.normals[i * 3]; data[i * 8 + 4] = m.normals[i * 3 + 1]; data[i * 8 + 5] = m.normals[i * 3 + 2];
      data[i * 8 + 6] = m.uvs[i * 2]; data[i * 8 + 7] = m.uvs[i * 2 + 1];
    }
    if (!this.novao) gl.bindVertexArray(null);
    hit = { vbo: gl.createBuffer(), ibo: gl.createBuffer(), count: m.indices.length,
            type: m.indices instanceof Uint32Array ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT };
    gl.bindBuffer(gl.ARRAY_BUFFER, hit.vbo);
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, hit.ibo);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.indices, gl.STATIC_DRAW);
    return (this.meshCache[kind] = hit);
  };
  /* register a mesh of your own: {positions, normals, uvs, indices} in the unit cube */
  Gfx.prototype.addMesh = function (kind, mesh) { this.meshes_[kind] = mesh; delete this.meshCache[kind]; };

  Gfx.prototype.write = function (batch, p, ox, oy, oz) {
    var o = batch.slot(), d = batch.data, r = p.r, s = p.s;
    M.compose(d, o, p.p[0] + ox, p.p[1] + oy, p.p[2] + oz, r ? r[0] : 0, r ? r[1] : 0, r ? r[2] : 0, s[0], s[1], s[2]);
    var dec = p.decSlot || (p.dec ? Textures.decal(p.dec) : null);
    look(d, o, rgb(p.c), p.a === undefined ? 1 : p.a, p.st, MATERIAL[p.m] || 0, p.glow || 0, 0, dec, p.dw);
  };

  // ------------------------------------------------------- things to draw
  Gfx.prototype.group = function (parts, opts) {
    var gr = new Group(this, parts, opts);
    if (gr.listed) this.groups.push(gr);
    return gr;
  };

  Gfx.prototype.batchFor = function (kind, alpha) {
    kind = this.known(kind);
    var set = (alpha !== undefined && alpha < 0.999) ? this.dynSee : this.dyn;
    return set[kind] || (set[kind] = new Batch(this, kind, false));
  };
  /* one part, this frame only */
  Gfx.prototype.push = function (part, offset) {
    this.write(this.batchFor(part.t, part.a), part, offset ? offset[0] : 0, offset ? offset[1] : 0, offset ? offset[2] : 0);
  };
  Gfx.prototype.parts = function (list, offset) { for (var i = 0; i < list.length; i++) this.push(list[i], offset); };
  /* the platform renderer's own call (colour as [r, g, b]) */
  Gfx.prototype.pushRaw = function (kind, px, py, pz, rx, ry, rz, sx, sy, sz, color, alpha, studs, material, emissive, decal, wrapped) {
    var b = this.batchFor(kind, alpha), o = b.slot();
    M.compose(b.data, o, px, py, pz, rx, ry, rz, sx, sy, sz);
    look(b.data, o, color, alpha === undefined ? 1 : alpha, studs, material || 0, emissive || 0, 0, decal, wrapped);
  };
  /* one part, placed by a whole transform (PK.xf) */
  Gfx.prototype.pushXf = function (kind, m, color, alpha, st, material, glow, decal, wrap, flash) {
    var b = this.batchFor(kind, alpha), o = b.slot();
    putXf(b.data, o, m);
    look(b.data, o, typeof color === 'string' ? rgb(color) : color, alpha === undefined ? 1 : alpha, st, material || 0, glow || 0,
         flash || 0, decal, wrap);
  };
  /* quick shapes, this frame only: g.shape('sph', x, y, z, w, h, d, '#fff', {a, m, st, rx, ry, rz, glow, dec, dw}) */
  Gfx.prototype.shape = function (kind, x, y, z, sx, sy, sz, color, o) {
    var b = this.batchFor(kind, o ? o.a : 1), at = b.slot();
    M.compose(b.data, at, x, y, z, o ? o.rx || 0 : 0, o ? o.ry || 0 : 0, o ? o.rz || 0 : 0, sx, sy, sz);
    var dec = o && o.dec ? Textures.decal(o.dec) : null;
    look(b.data, at, typeof color === 'string' ? rgb(color) : color, o && o.a !== undefined ? o.a : 1, o && o.st,
         o ? MATERIAL[o.m] || 0 : 0, o ? o.glow || 0 : 0, o ? o.flash || 0 : 0, dec, o && o.dw);
  };
  Gfx.prototype.box = function (x, y, z, sx, sy, sz, color, o) { this.shape('box', x, y, z, sx, sy, sz, color, o); };
  /* a bar from a to b, ``w`` thick: ropes, beams, sticks */
  Gfx.prototype.rod = function (a, b, w, color, o, kind) {
    var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-4) return;
    this.shape(kind || 'cyl', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, w, len, w, color,
               { rx: Math.atan2(Math.sqrt(dx * dx + dz * dz), dy), ry: Math.atan2(dx, dz), rz: 0,
                 a: o && o.a, m: o && o.m, glow: o && o.glow, st: o && o.st, dec: o && o.dec, dw: o && o.dw });
  };
  /* a soft round shadow on a surface, for things in the air */
  Gfx.prototype.blob = function (x, y, z, r, k) {
    this.shape('box', x, y + 0.03, z, r * 2, r * 2, 0.02, '#000000', { rx: -Math.PI / 2, dec: 'pk_blob', a: -(k === undefined ? 0.4 : k) });
  };
  if (global.Textures && Textures.registerPainter) {
    Textures.registerPainter('pk_blob', function (c) {
      var S = Textures.CELL, gr = c.createRadialGradient(S / 2, S / 2, 2, S / 2, S / 2, S / 2 - 3);
      gr.addColorStop(0, 'rgba(8,10,20,1)'); gr.addColorStop(0.55, 'rgba(8,10,20,0.62)'); gr.addColorStop(1, 'rgba(8,10,20,0)');
      c.fillStyle = gr; c.fillRect(0, 0, S, S);
    });
  }

  /* Parts made ready to stamp:  var coin = g.prefab(parts);
       g.stamp(coin, x, y, z, {yaw, rx, rz, s, sx, sy, sz, a, glow, flash, grey, tint})
     ``tint`` recolours the parts marked ``tint: 1``; a transform (PK.xf) may
     be given in place of x, y, z as ``g.stampXf(coin, m, o)``. */
  Gfx.prototype.prefab = function (parts) {
    var self = this;
    var r = 0;
    var list = parts.map(function (p) {
      r = Math.max(r, Math.sqrt(p.p[0] * p.p[0] + p.p[1] * p.p[1] + p.p[2] * p.p[2]) + Math.max(p.s[0], p.s[1], p.s[2]) * 0.8);
      return { kind: self.known(p.t), m: X.make(p.p[0], p.p[1], p.p[2], p.r ? p.r[0] : 0, p.r ? p.r[1] : 0, p.r ? p.r[2] : 0, p.s[0], p.s[1], p.s[2]),
               c: rgb(p.c), a: p.a === undefined ? 1 : p.a, st: p.st ? 1 : 0, mat: MATERIAL[p.m] || 0, glow: p.glow || 0,
               dec: p.decSlot || (p.dec ? Textures.decal(p.dec) : null), dw: p.dw, tint: p.tint };
    });
    return { list: list, r: r };
  };
  var tmpXf = new Array(12);
  Gfx.prototype.stampXf = function (pf, m, o) {
    var list = pf.list, a = o && o.a !== undefined ? o.a : 1, glow = o && o.glow || 0, flash = o && o.flash || 0;
    var tint = o && o.tint ? (typeof o.tint === 'string' ? rgb(o.tint) : o.tint) : null;
    for (var i = 0; i < list.length; i++) {
      var p = list[i], alpha = p.a * a;
      var set = alpha < 0.999 ? this.dynSee : this.dyn;
      var b = set[p.kind] || (set[p.kind] = new Batch(this, p.kind, false));
      var at = b.slot();
      putXf(b.data, at, X.mul(m, p.m, tmpXf));
      look(b.data, at, tint && p.tint ? tint : p.c, alpha, p.st, p.mat, p.glow + glow, flash, p.dec, p.dw);
    }
  };
  Gfx.prototype.stamp = function (pf, x, y, z, o) {
    if (o && o.cull !== false && this.planes.length && !this.sees(x, y, z, pf.r * (o.s || 1) * 1.8)) return;
    if (!o) this.stampXf(pf, X.make(x, y, z, 0, 0, 0, 1), null);
    else {
      var s = o.s === undefined ? 1 : o.s;
      this.stampXf(pf, X.make(x, y, z, o.rx || 0, o.yaw || o.ry || 0, o.rz || 0, (o.sx || 1) * s, (o.sy || 1) * s, (o.sz || 1) * s), o);
    }
  };

  /* A glowing (or painted) line through points: trails, streaks, strings of
     light.  ``o``: a (opacity), add (light rather than paint), taper (thin
     and faint at the start), wide (a list of widths). */
  Gfx.prototype.ribbon = function (pts, width, color, o) {
    if (pts.length > 1) this.ribbons.push({ pts: pts, w: width, c: typeof color === 'string' ? rgb(color) : color, o: o || {} });
  };

  // -------------------------------------------------------------- the light
  /* Everything about how a place is lit, in one go:
       g.look({ sky: {top, horizon, bottom, sun: [x, y, z], clouds, cloudTint, tint, stars, disc: {c, size}},
                ambient: '#rrggbb', sun: '#rrggbb', fog: {c, near, far, max}, mist: {y, depth, max},
                exposure, saturation, shadow }) */
  Gfx.prototype.look = function (o) {
    var s = o.sky || {};
    this.sky = { top: s.top || '#4a9be8', horizon: s.horizon || '#cfe9fb', bottom: s.bottom || s.horizon || '#cfe9fb',
                 sun: s.sun || [0.45, 0.8, -0.38], clouds: s.clouds === undefined ? 0.55 : s.clouds,
                 cloudTint: s.cloudTint || '#ffffff', tint: s.tint || '#fff4d8', stars: s.stars || 0, disc: s.disc || null, flat: !!s.flat };
    var fog = o.fog || {};
    this.fogColor = rgb(fog.c || this.sky.horizon);
    this.fog = [fog.near === undefined ? 90 : fog.near, fog.far === undefined ? 330 : fog.far, fog.max === undefined ? 0.94 : fog.max, 0];
    this.fogLow = o.mist ? [o.mist.y, 1 / Math.max(0.1, o.mist.depth || 10), o.mist.max === undefined ? 1 : o.mist.max] : [-1e6, 0, 0];
    this.sunColor = o.sun ? rgb(o.sun) : [1.0, 0.97, 0.88];
    var top = rgb(this.sky.top);
    this.skyAmbient = o.fill ? rgb(o.fill) : [top[0] * 0.40 + 0.16, top[1] * 0.40 + 0.16, top[2] * 0.40 + 0.18];
    if (o.ambient) this.setAmbient(o.ambient); else this.groundAmbient = [0.17, 0.19, 0.17];
    this.exposure = o.exposure === undefined ? 1 : o.exposure;
    this.saturation = o.saturation === undefined ? 1 : o.saturation;
    this.shadow.strength = o.shadow === undefined ? 1 : o.shadow;
    return this;
  };
  /* Somewhere between two looks (t 0..1): dusk falling, a page turning, a
     storm coming in.  Every colour and number crosses over; call it each
     frame while it changes. */
  Gfx.prototype.blendLook = function (a, b, t) {
    t = PK.clamp01(t);
    var mix = PK.color.mix, D = '#cfe9fb';
    function c(x, y, d) { return x || y ? mix(x || y || d, y || x || d, t) : undefined; }
    function n(x, y, d) { x = x === undefined ? d : x; y = y === undefined ? d : y; return x + (y - x) * t; }
    var p = a.sky || {}, q = b.sky || {}, u = p.sun || [0.45, 0.8, -0.38], v = q.sun || [0.45, 0.8, -0.38], f = a.fog || {}, h = b.fog || {}, m = a.mist, k = b.mist;
    var disc = p.disc || q.disc ? { c: c(p.disc && p.disc.c, q.disc && q.disc.c, '#fff6dc'), size: n(p.disc ? p.disc.size || 0.05 : 0, q.disc ? q.disc.size || 0.05 : 0, 0) } : null;
    return this.look({
      sky: { top: mix(p.top || '#4a9be8', q.top || '#4a9be8', t), horizon: mix(p.horizon || D, q.horizon || D, t), bottom: mix(p.bottom || p.horizon || D, q.bottom || q.horizon || D, t),
             sun: [n(u[0], v[0]), n(u[1], v[1]), n(u[2], v[2])], clouds: n(p.clouds, q.clouds, 0.55), cloudTint: c(p.cloudTint, q.cloudTint, '#ffffff'),
             tint: c(p.tint, q.tint, '#fff4d8'), stars: n(p.stars, q.stars, 0), disc: disc },
      sun: a.sun || b.sun ? mix(a.sun || '#fff7e0', b.sun || '#fff7e0', t) : undefined, fill: a.fill && b.fill ? mix(a.fill, b.fill, t) : (t < 0.5 ? a.fill : b.fill),
      ambient: a.ambient || b.ambient ? mix(a.ambient || '#91a291', b.ambient || '#91a291', t) : undefined,
      fog: { c: mix(f.c || p.horizon || D, h.c || q.horizon || D, t), near: n(f.near, h.near, 90), far: n(f.far, h.far, 330), max: n(f.max, h.max, 0.94) },
      mist: m || k ? { y: n(m && m.y, k && k.y, (m || k).y), depth: n(m && m.depth, k && k.depth, 10), max: n(m ? (m.max === undefined ? 1 : m.max) : 0, k ? (k.max === undefined ? 1 : k.max) : 0, 0) } : undefined,
      exposure: n(a.exposure, b.exposure, 1), saturation: n(a.saturation, b.saturation, 1), shadow: n(a.shadow, b.shadow, 1)
    });
  };
  Gfx.prototype.setSky = function (sky) { if (sky) this.look({ sky: sky, ambient: null }); };
  Gfx.prototype.setAmbient = function (hex) {
    var c = rgb(hex);
    this.groundAmbient = [c[0] * 0.30, c[1] * 0.30, c[2] * 0.30];
  };

  // -------------------------------------------------------------- quality
  var QUALITY = {
    high: { dpr: 2, shadow: 1536 }, medium: { dpr: 1.6, shadow: 1024 }, low: { dpr: 1.25, shadow: 0 }, tiny: { dpr: 0.9, shadow: 0 }
  };
  Gfx.LEVELS = ['tiny', 'low', 'medium', 'high'];
  Gfx.prototype.setQuality = function (q) {
    q = QUALITY[q] ? q : 'high';
    this.quality = q;
    var set = QUALITY[q];
    this.pixelRatio = Math.min(global.devicePixelRatio || 1, set.dpr);
    this.shadow.res = this.shadow.on ? set.shadow : 0;
    if (this.shadow.res && this.shadow.map !== this.shadow.res) this.makeShadowMap(this.shadow.res);
  };
  Gfx.prototype.makeShadowMap = function (res) {
    var gl = this.gl, s = this.shadow;
    if (s.tex) { gl.deleteTexture(s.tex); gl.deleteFramebuffer(s.fbo); }
    s.tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, s.tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, res, res, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    s.fbo = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, s.fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, s.tex, 0);
    gl.drawBuffers([gl.NONE]);
    gl.readBuffer(gl.NONE);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { s.on = false; s.res = 0; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.bindTexture(gl.TEXTURE_2D, null);
    s.map = res;
  };

  Gfx.prototype.resize = function (w, h) {
    var c = this.canvas, k = this.pixelRatio * this.renderScale;
    this.cssW = w || c.clientWidth || c.width;
    this.cssH = h || c.clientHeight || c.height;
    var pw = Math.max(1, Math.round(this.cssW * k)), ph = Math.max(1, Math.round(this.cssH * k));
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    this.width = pw; this.height = ph; this.aspect = pw / Math.max(1, ph);
  };

  // --------------------------------------------------------- the camera's maths
  Gfx.prototype.vfov = function () {
    var cam = this.cam, v = cam.fov;
    if (cam.hfov) v = Math.max(v, 2 * Math.atan(Math.tan(cam.hfov * M.toRad / 2) / this.aspect) / M.toRad);
    return v;
  };
  /* how far back to stand to see w by h units, at the camera's fov */
  Gfx.prototype.fitDistance = function (w, h, fov) {
    var t = Math.tan((fov || this.cam.fov) * M.toRad / 2);
    return Math.max(h / 2 / t, w / 2 / (t * this.aspect));
  };
  Gfx.prototype.aim = function () {
    var c = this.cam, eye = c.eye.slice(), tgt = c.target.slice(), roll = c.roll;
    var v = Math.min(150, this.vfov() + c.kickFov.v);
    if (c.trauma > 0) {
      var a = c.trauma * c.trauma * c.shakeMax, t = c.t * 26;
      var d = PK.v3.dist(eye, tgt) * 0.045;
      eye[0] += PK.noise(t, 1) * a * d; eye[1] += PK.noise(t, 2) * a * d;
      tgt[0] += PK.noise(t, 3) * a * d; tgt[1] += PK.noise(t, 4) * a * d;
      roll += PK.noise(t, 5) * a * 0.05;
    }
    eye[0] += c.punchX.v; eye[1] += c.punchY.v; eye[2] += c.punchZ.v;
    tgt[0] += c.punchX.v; tgt[1] += c.punchY.v; tgt[2] += c.punchZ.v;
    var f = PK.v3.norm(PK.v3.sub(tgt, eye));
    var up = c.up;
    if (roll) {
      var side = PK.v3.norm(PK.v3.cross(f, up));
      var real = PK.v3.cross(side, f);
      up = PK.v3.add(PK.v3.scale(real, Math.cos(roll)), PK.v3.scale(side, Math.sin(roll)));
    }
    M.lookAt(this.view, eye, tgt, up);
    M.perspective(this.proj, v * M.toRad, this.aspect, c.near, c.far);
    this.proj[8] -= c.shift[0] + c.lift[0]; this.proj[9] -= c.shift[1] + c.lift[1];
    M.multiply(this.viewProj, this.proj, this.view);
    M.invert(this.invViewProj, this.viewProj);
    this.eye = eye; this.forward = f;
    this.right = [this.view[0], this.view[4], this.view[8]];
    this.up = [this.view[1], this.view[5], this.view[9]];
    var p = this.viewProj, pl = this.planes = [];
    for (var i = 0; i < 3; i++) {
      for (var s = -1; s <= 1; s += 2) {
        var q = [p[3] + s * p[i], p[7] + s * p[4 + i], p[11] + s * p[8 + i], p[15] + s * p[12 + i]];
        var l = Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]) || 1;
        pl.push([q[0] / l, q[1] / l, q[2] / l, q[3] / l]);
      }
    }
  };
  Gfx.prototype.sees = function (x, y, z, r) {
    var bent = this.bend.k[0] || this.bend.k[1] || this.bend.k[2];
    for (var i = 0; i < this.planes.length; i++) {
      // the bend drops far things out of the unbent view: judge those by depth alone
      if (bent && i < 4) continue;
      var q = this.planes[i];
      if (q[0] * x + q[1] * y + q[2] * z + q[3] < -r) return false;
    }
    return true;
  };
  Gfx.prototype.bentPoint = function (p) {
    var b = this.bend, d = Math.max(0, (p[0] - b.origin[0]) * b.dir[0] + (p[1] - b.origin[1]) * b.dir[1] +
                                       (p[2] - b.origin[2]) * b.dir[2] - b.start);
    d *= d;
    return [p[0] + b.k[0] * d, p[1] + b.k[1] * d, p[2] + b.k[2] * d];
  };
  /* a world point on the screen, in CSS pixels ({x, y, w, behind}) */
  Gfx.prototype.project = function (p) {
    var q = this.bentPoint(p), m = this.viewProj;
    var w = m[3] * q[0] + m[7] * q[1] + m[11] * q[2] + m[15];
    var x = m[0] * q[0] + m[4] * q[1] + m[8] * q[2] + m[12], y = m[1] * q[0] + m[5] * q[1] + m[9] * q[2] + m[13];
    var k = w || 1e-6;
    return { x: (x / k * 0.5 + 0.5) * this.cssW, y: (0.5 - y / k * 0.5) * this.cssH, w: w, behind: w <= 0 };
  };
  /* the ray through a point on the screen: {o, d} */
  Gfx.prototype.ray = function (px, py) {
    var nx = px / this.cssW * 2 - 1, ny = 1 - py / this.cssH * 2, m = this.invViewProj;
    function un(z) {
      var w = m[3] * nx + m[7] * ny + m[11] * z + m[15];
      return [(m[0] * nx + m[4] * ny + m[8] * z + m[12]) / w, (m[1] * nx + m[5] * ny + m[9] * z + m[13]) / w,
              (m[2] * nx + m[6] * ny + m[10] * z + m[14]) / w];
    }
    var a = un(-1), b = un(1);
    return { o: a, d: PK.v3.norm(PK.v3.sub(b, a)) };
  };
  /* where that ray meets the plane axis = value (axis 0 x, 1 y, 2 z); null if it never does */
  Gfx.prototype.onPlane = function (px, py, axis, value) {
    var r = this.ray(px, py);
    if (Math.abs(r.d[axis]) < 1e-6) return null;
    var t = (value - r.o[axis]) / r.d[axis];
    return t < 0 ? null : PK.v3.mad(r.o, r.d, t);
  };

  // ------------------------------------------------------------- the frame
  Gfx.prototype.beginFrame = function (dt) {
    this.time += dt || 0;
    this.cam.step(dt || 0);
    var k;
    for (k in this.dyn) this.dyn[k].count = 0;
    for (k in this.dynSee) this.dynSee[k].count = 0;
    this.ribbons.length = 0;
    this.tagQueue.length = 0;
    this.stats.draws = 0; this.stats.instances = 0;
    this.aim();
  };

  Gfx.prototype.refreshAtlas = function () {
    if (Textures.version !== this.atlasVersion) {
      Textures.uploadAtlas(this.gl, this.atlas, this.atlasVersion);
      this.atlasVersion = Textures.version;
    }
  };

  Gfx.prototype.lightMatrix = function () {
    var s = this.shadow, c = s.center;
    if (!c) {
      // round what the camera is looking at, on the way there
      var d = PK.v3.dist(this.cam.eye, this.cam.target);
      c = PK.v3.mad(this.cam.target, this.forward, Math.min(s.size * 0.35, d * 0.25));
    }
    var L = PK.v3.norm(this.sky.sun), size = s.size, reach = Math.max(120, size * 3);
    var eye = PK.v3.mad(c, L, reach / 2);
    var view = M.identity(), proj = M.identity();
    M.lookAt(view, eye, c, Math.abs(L[1]) > 0.98 ? [0, 0, 1] : [0, 1, 0]);
    // move in whole texels, so still edges stay still
    var texel = size * 2 / (s.map || 1024);
    view[12] = Math.round(view[12] / texel) * texel;
    view[13] = Math.round(view[13] / texel) * texel;
    M.ortho(proj, -size, size, -size, size, 0.1, reach);
    M.multiply(this.shadowMat, proj, view);
    s.at = c;
  };

  Gfx.prototype.shadowPass = function () {
    var s = this.shadow, gl = this.gl, p = this.progDepth, i, k;
    s.live = !!(s.on && s.res && s.map && p && s.strength > 0);
    if (!s.live) return;
    this.lightMatrix();
    gl.bindFramebuffer(gl.FRAMEBUFFER, s.fbo);
    gl.viewport(0, 0, s.map, s.map);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.useProgram(p);
    gl.enable(gl.CULL_FACE);
    gl.cullFace(gl.BACK);
    gl.disable(gl.BLEND);
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(1.6, 3);
    gl.uniformMatrix4fv(p.u.uShadowMat, false, this.shadowMat);
    for (i = 0; i < this.groups.length; i++) {
      var g = this.groups[i];
      if (!g.shown || !g.cast || g.alpha < 0.6 || g.holo) continue;
      var c = g.sphere, d = PK.v3.dist(c, s.at);
      if (d - c[3] > s.size * 1.7) continue;
      gl.uniformMatrix4fv(p.u.uGroup, false, mat4of(g.world, this.mat));
      for (k in g.solid) g.solid[k].draw();
    }
    gl.uniformMatrix4fv(p.u.uGroup, false, IDENT);
    for (k in this.dyn) this.dyn[k].draw();
    gl.disable(gl.POLYGON_OFFSET_FILL);
    if (!this.novao) gl.bindVertexArray(null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  };
  var IDENT = M.identity();
  var NOFLASH = new Float32Array([1, 1, 1, 0]);

  Gfx.prototype.bendUniforms = function (p) {
    var gl = this.gl, b = this.bend;
    gl.uniform4f(p.u.uBendO, b.origin[0], b.origin[1], b.origin[2], b.start);
    gl.uniform4f(p.u.uBendK, b.k[0], b.k[1], b.k[2], 0);
    gl.uniform3f(p.u.uBendDir, b.dir[0], b.dir[1], b.dir[2]);
  };

  Gfx.prototype.sceneUniforms = function () {
    var gl = this.gl, p = this.progShade, s = this.shadow;
    gl.useProgram(p);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.atlas);
    gl.uniform1i(p.u.uAtlas, 0);
    if (p.u.uShadowMap) {
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, s.tex || null);
      gl.uniform1i(p.u.uShadowMap, 1);
      gl.uniform1f(p.u.uShadowTexel, 1 / (s.map || 1));
      gl.activeTexture(gl.TEXTURE0);
    }
    gl.uniformMatrix4fv(p.u.uViewProj, false, this.viewProj);
    gl.uniformMatrix4fv(p.u.uShadowMat, false, this.shadowMat);
    gl.uniform3fv(p.u.uSunDir, this.sky.sun);
    gl.uniform3fv(p.u.uSunColor, this.sunColor);
    gl.uniform3fv(p.u.uSkyColor, this.skyAmbient);
    gl.uniform3fv(p.u.uGroundColor, this.groundAmbient);
    gl.uniform3fv(p.u.uFogColor, this.fogColor);
    gl.uniform3fv(p.u.uEye, this.eye);
    gl.uniform4f(p.u.uFog, this.fog[0], this.fog[1], this.fog[2], 0);
    gl.uniform4f(p.u.uFogLow, this.fogLow[0], this.fogLow[1], this.fogLow[2], 0);
    gl.uniform1f(p.u.uTime, this.time);
    gl.uniform3f(p.u.uGrade, this.exposure, this.saturation, s.live ? s.strength : 0);
    var pt = this.paint;
    gl.uniform4f(p.u.uPaint, pt.p[0], pt.p[1], pt.p[2], pt.r);
    gl.uniform4f(p.u.uPaintK, pt.on, pt.soft, 0, 0);
    gl.uniform1f(p.u.uOutline, 0);
    this.bendUniforms(p);
  };
  Gfx.prototype.groupUniforms = function (g, p) {
    var gl = this.gl;
    gl.uniformMatrix4fv(p.u.uGroup, false, mat4of(g.world, this.mat));
    gl.uniform4f(p.u.uGroupFx, g.alpha, g.grey, g.glow, g.holo);
    if (g.holo > 0) { var h = rgb(g.holoColor); gl.uniform4f(p.u.uFlash, h[0], h[1], h[2], 0); }
    else if (g.flash) gl.uniform4f(p.u.uFlash, g.flash[0], g.flash[1], g.flash[2], g.flash[3]);
    else gl.uniform4fv(p.u.uFlash, NOFLASH);
  };

  Gfx.prototype.render = function () {
    var gl = this.gl, i, k, g, self = this;
    this.refreshAtlas();
    // who is in the picture
    for (i = 0; i < this.groups.length; i++) {
      g = this.groups[i];
      g.shown = g.visible && g.alpha > 0.003 && g.count > 0;
      if (!g.shown) continue;
      g.world = g.xform();
      var b = g.bounds, w = g.world, c = X.point(w, b[0], b[1], b[2]);
      var sc = Math.sqrt(Math.max(w[0] * w[0] + w[4] * w[4] + w[8] * w[8], w[1] * w[1] + w[5] * w[5] + w[9] * w[9],
                                  w[2] * w[2] + w[6] * w[6] + w[10] * w[10]));
      g.sphere = [c[0], c[1], c[2], b[3] * sc];
      g.inView = !g.cull || this.sees(c[0], c[1], c[2], b[3] * sc);
    }
    this.shadowPass();

    gl.viewport(0, 0, this.width, this.height);
    gl.clearColor(this.fogColor[0] * this.exposure, this.fogColor[1] * this.exposure, this.fogColor[2] * this.exposure, 1);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.depthMask(true);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.CULL_FACE);
    gl.cullFace(gl.BACK);
    gl.disable(gl.BLEND);

    var p = this.progShade, late = [];
    this.sceneUniforms();
    for (i = 0; i < this.groups.length; i++) {
      g = this.groups[i];
      if (!g.shown || !g.inView) continue;
      var solid = g.alpha > 0.997 && !g.holo;
      if (!solid || Object.keys(g.see).length) late.push(g);
      if (!solid) continue;
      this.groupUniforms(g, p);
      for (k in g.solid) g.solid[k].draw();
      if (g.outline > 0) {
        gl.cullFace(gl.FRONT);
        gl.uniform1f(p.u.uOutline, g.outline);
        var oc = rgb(g.outlineColor);
        gl.uniform4f(p.u.uFlash, oc[0], oc[1], oc[2], 1);
        for (k in g.solid) g.solid[k].draw();
        gl.uniform1f(p.u.uOutline, 0);
        gl.cullFace(gl.BACK);
      }
    }
    gl.uniformMatrix4fv(p.u.uGroup, false, IDENT);
    gl.uniform4f(p.u.uGroupFx, 1, 0, 0, 0);
    gl.uniform4fv(p.u.uFlash, NOFLASH);
    for (k in this.dyn) this.dyn[k].draw();

    this.drawSky();

    // what can be seen through, far things first, writing no depth
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(p);
    late.sort(function (a, b) {
      return PK.v3.dist(b.sphere, self.eye) - PK.v3.dist(a.sphere, self.eye);
    });
    for (i = 0; i < late.length; i++) {
      g = late[i];
      this.groupUniforms(g, p);
      if (g.alpha <= 0.997 || g.holo) {
        // a fading thing still hides its own insides: lay its depth down first
        if (!g.holo) {
          gl.colorMask(false, false, false, false);
          gl.depthMask(true);
          for (k in g.solid) g.solid[k].draw();
          gl.colorMask(true, true, true, true);
        }
        gl.depthMask(false);
        for (k in g.solid) g.solid[k].draw();
      }
      gl.depthMask(false);
      for (k in g.see) g.see[k].draw();
    }
    gl.depthMask(false);
    gl.uniformMatrix4fv(p.u.uGroup, false, IDENT);
    gl.uniform4f(p.u.uGroupFx, 1, 0, 0, 0);
    gl.uniform4fv(p.u.uFlash, NOFLASH);
    for (k in this.dynSee) this.dynSee[k].draw();
    gl.depthMask(true);
    if (!this.novao) gl.bindVertexArray(null);

    this.drawRibbons();
    if (this.fx) this.fx.draw(this);
    this.drawTags();
    if (!this.novao) gl.bindVertexArray(null);
  };

  Gfx.prototype.drawSky = function () {
    var gl = this.gl, p = this.progSky, s = this.sky;
    if (!p || s.flat) return;
    if (!this.novao) gl.bindVertexArray(null);
    gl.useProgram(p);
    gl.depthMask(false);
    gl.disable(gl.CULL_FACE);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.quad);
    gl.enableVertexAttribArray(p.attr.aQuad);
    gl.vertexAttribDivisor(p.attr.aQuad, 0);
    gl.vertexAttribPointer(p.attr.aQuad, 2, gl.FLOAT, false, 0, 0);
    gl.uniformMatrix4fv(p.u.uInvViewProj, false, this.invViewProj);
    gl.uniform3fv(p.u.uTop, rgb(s.top));
    gl.uniform3fv(p.u.uHorizon, rgb(s.horizon));
    gl.uniform3fv(p.u.uBottom, rgb(s.bottom));
    gl.uniform3fv(p.u.uSunDir, s.sun);
    gl.uniform3fv(p.u.uTint, rgb(s.tint));
    gl.uniform3fv(p.u.uCloudTint, rgb(s.cloudTint));
    gl.uniform1f(p.u.uClouds, s.clouds);
    gl.uniform1f(p.u.uStars, s.stars || 0);
    var d = s.disc, dc = d ? rgb(d.c || '#fff6dc') : [0, 0, 0];
    gl.uniform4f(p.u.uDisc, dc[0], dc[1], dc[2], d ? (d.size || 0.05) : 0);
    gl.uniform1f(p.u.uTime, this.time);
    gl.uniform3f(p.u.uGrade, this.exposure, this.saturation, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.CULL_FACE);
    gl.depthMask(true);
  };

  Gfx.prototype.drawRibbons = function () {
    if (!this.ribbons.length || !this.progRib) return;
    var gl = this.gl, p = this.progRib, eye = this.eye, self = this;
    gl.useProgram(p);
    gl.uniformMatrix4fv(p.u.uViewProj, false, this.viewProj);
    this.bendUniforms(p);
    gl.enable(gl.BLEND);
    gl.depthMask(false);
    gl.disable(gl.CULL_FACE);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.ribBuffer);
    gl.enableVertexAttribArray(p.attr.aPos); gl.vertexAttribDivisor(p.attr.aPos, 0);
    gl.enableVertexAttribArray(p.attr.aCol); gl.vertexAttribDivisor(p.attr.aCol, 0);
    gl.enableVertexAttribArray(p.attr.aSide); gl.vertexAttribDivisor(p.attr.aSide, 0);
    gl.vertexAttribPointer(p.attr.aPos, 3, gl.FLOAT, false, 32, 0);
    gl.vertexAttribPointer(p.attr.aCol, 4, gl.FLOAT, false, 32, 12);
    gl.vertexAttribPointer(p.attr.aSide, 1, gl.FLOAT, false, 32, 28);
    this.ribbons.forEach(function (r) {
      var n = r.pts.length, need = n * 16, d = self.ribData;
      if (d.length < need) d = self.ribData = new Float32Array(need * 2);
      var o = 0, a = r.o.a === undefined ? 1 : r.o.a;
      for (var i = 0; i < n; i++) {
        var q = r.pts[i], u = r.pts[Math.max(0, i - 1)], v = r.pts[Math.min(n - 1, i + 1)];
        var t = [v[0] - u[0], v[1] - u[1], v[2] - u[2]], e = [q[0] - eye[0], q[1] - eye[1], q[2] - eye[2]];
        var s = r.o.up ? PK.v3.cross(t, r.o.up) : PK.v3.cross(t, e), l = PK.v3.len(s) || 1;
        var k = i / (n - 1), w = (r.o.wide ? r.o.wide[i] : r.w) * (r.o.taper ? k : 1) / 2 / l, al = a * (r.o.taper ? k : 1);
        for (var side = -1; side <= 1; side += 2) {
          d[o++] = q[0] + s[0] * w * side; d[o++] = q[1] + s[1] * w * side; d[o++] = q[2] + s[2] * w * side;
          d[o++] = r.c[0]; d[o++] = r.c[1]; d[o++] = r.c[2]; d[o++] = al; d[o++] = side;
        }
      }
      gl.blendFunc(gl.SRC_ALPHA, r.o.add ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA);
      gl.bufferData(gl.ARRAY_BUFFER, d.subarray(0, o), gl.DYNAMIC_DRAW);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, n * 2);
      self.stats.draws++;
    });
    gl.enable(gl.CULL_FACE);
    gl.depthMask(true);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  };

  // -------------------------------------------------------------- name tags
  Gfx.prototype.queueTag = function (key, text, colour, sub, position, scale, opacity) {
    var e = this.tagCache[key];
    if (!e || e.text !== text || e.sub !== sub || e.colour !== colour) {
      if (e) this.gl.deleteTexture(e.tex.texture);
      e = this.tagCache[key] = { text: text, sub: sub, colour: colour, tex: Textures.nameTag(this.gl, text, colour, sub) };
    }
    this.tagQueue.push({ tex: e.tex, p: position, scale: scale || 0.7, a: opacity === undefined ? 1 : opacity });
  };
  Gfx.prototype.dropTag = function (key) {
    var e = this.tagCache[key];
    if (e) { this.gl.deleteTexture(e.tex.texture); delete this.tagCache[key]; }
  };
  Gfx.prototype.drawTags = function () {
    if (!this.tagQueue.length || !this.progTag) return;
    var gl = this.gl, p = this.progTag;
    gl.useProgram(p);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    gl.disable(gl.CULL_FACE);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.tagQuad);
    gl.enableVertexAttribArray(p.attr.aQuad);
    gl.vertexAttribDivisor(p.attr.aQuad, 0);
    gl.vertexAttribPointer(p.attr.aQuad, 2, gl.FLOAT, false, 0, 0);
    gl.uniformMatrix4fv(p.u.uViewProj, false, this.viewProj);
    gl.uniform3fv(p.u.uRight, this.right);
    gl.uniform3fv(p.u.uUp, this.up);
    gl.activeTexture(gl.TEXTURE0);
    gl.uniform1i(p.u.uTex, 0);
    for (var i = 0; i < this.tagQueue.length; i++) {
      var t = this.tagQueue[i];
      gl.bindTexture(gl.TEXTURE_2D, t.tex.texture);
      gl.uniform3fv(p.u.uCenter, this.bentPoint(t.p));
      gl.uniform2f(p.u.uSize, t.scale * t.tex.aspect, t.scale);
      gl.uniform1f(p.u.uOpacity, t.a);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    }
    gl.enable(gl.CULL_FACE);
    gl.depthMask(true);
  };

  /* a clean slate between maps: every group gone, every sign's cell back */
  Gfx.prototype.reset = function () {
    this.groups.slice().forEach(function (g) { g.free(); });
    this.groups.length = 0;
    for (var k in this.tagCache) this.dropTag(k);
    if (Textures.dropSigns) Textures.dropSigns();
    this.bend.k = [0, 0, 0]; this.bend.origin = [0, 0, 0]; this.bend.dir = [0, 0, 1]; this.bend.start = 30;
    this.paint = { on: 0, p: [0, 0, 0], r: 1e6, soft: 6 };
    this.shadow.center = null; this.shadow.size = 46;
    var c = this.cam;
    c.trauma = 0; c.roll = 0; c.shift = [0, 0]; c.lift = [0, 0]; c.hfov = 0; c.fov = 55; c.near = 0.4; c.far = 420; c.up = [0, 1, 0];
    c.kickFov.set(0); c.punchX.set(0); c.punchY.set(0); c.punchZ.set(0);
    this.look({});
  };

  PK.Gfx = Gfx;
  PK.Gfx.Group = Group;
  PK.Gfx.MATERIAL = MATERIAL;
})(typeof window !== 'undefined' ? window : globalThis);
