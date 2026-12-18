/* Blockhaven "photo studio" -- an offline renderer for key art.

   It draws exactly what the game draws -- the same part lists that
   Avatar.build() and Pet.build() return, the same meshes Geometry.build()
   bakes (every rounded box, hair shell, hat brim and pet skirt), the same
   texture atlas the engine paints its faces and weaves into, the same studs,
   the same metal/neon/glass/grass materials -- but lights them the way a
   still image deserves rather than the way a 60 fps game can afford:

     * a deferred G-buffer at a supersampled resolution
     * soft sun shadows: many shadow maps from jittered directions across
       the sun's disc, averaged
     * a soft key/fill light the same way, so faces read warmly
     * sky light with real occlusion: a dome of directions, each with its
       own shadow map, each weighted by the sky's colour in that direction
       (this is what gives the contact shadows under feet and between
       friends standing shoulder to shoulder)
     * a stylised rim light on the characters, the game's neon as real
       emissive light, a painted sky with clouds
     * the characters' see-through parts (fairy wings, neon fins) laid over
       the picture after the depth of field, as sharp as their wearers
     * depth of field, bloom, filmic tone mapping, vignette and grain,
       then a filtered downsample to the output size.

   Nothing here changes the engine; it only reads it. */
(function (global) {
  'use strict';

  var M = GLX.mat;
  var STRIDE = 32;            // floats per instance

  // ------------------------------------------------------------ helpers
  function srgbToLinear(c) {
    return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  }
  function hexLinear(hex) {
    var c = M.hexToRgb(hex);
    return [srgbToLinear(c[0]), srgbToLinear(c[1]), srgbToLinear(c[2])];
  }
  function norm3(v) {
    var l = Math.hypot(v[0], v[1], v[2]) || 1;
    return [v[0] / l, v[1] / l, v[2] / l];
  }
  function cross(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

  /* A small seeded random, so every render of the scene is the same render. */
  function rng(seed) {
    var s = seed >>> 0;
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ------------------------------------------------------------ shaders
  var HEAD = '#version 300 es\nprecision highp float;\nprecision highp int;\n';

  var INSTANCE_VS = HEAD + [
    'layout(location=0) in vec3 aPos;',
    'layout(location=1) in vec3 aNrm;',
    'layout(location=2) in vec2 aUV;',
    'layout(location=3) in vec4 aM0;',
    'layout(location=4) in vec4 aM1;',
    'layout(location=5) in vec4 aM2;',
    'layout(location=6) in vec4 aM3;',
    'layout(location=7) in vec4 aColor;',
    'layout(location=8) in vec4 aParams;',   // studs, material, emissive, layer
    'layout(location=9) in vec4 aDecal;',    // u, v, scale, mode (1 front, 2 wrap)
    'layout(location=10) in vec4 aExtra;',   // rim, unused...
    'uniform mat4 uViewProj;',
    'uniform vec3 uNative;',
    'out vec3 vWorld;',
    'out vec3 vNormal;',
    'out vec3 vObjN;',
    'out vec2 vUV;',
    'out vec3 vLocal;',
    'out vec4 vColor;',
    'flat out vec4 vParams;',
    'flat out vec4 vDecal;',
    'flat out vec4 vExtra;',
    'void main() {',
    '  mat4 model = mat4(aM0, aM1, aM2, aM3);',
    '  vec3 scale = vec3(length(aM0.xyz), length(aM1.xyz), length(aM2.xyz));',
    '  scale = max(scale, vec3(1e-5));',
    '  vec4 world = model * vec4(aPos, 1.0);',
    '  vWorld = world.xyz;',
    '  vLocal = aPos * scale;',
    '  mat3 rot = mat3(aM0.xyz / scale.x, aM1.xyz / scale.y, aM2.xyz / scale.z);',
    // normals are authored for the shape at its native proportions; carry
    // them through whatever stretch the instance applies on top of that
    '  vec3 n = aNrm * uNative / scale;',
    '  vNormal = normalize(rot * n);',
    '  vObjN = aNrm;',
    '  vUV = aUV;',
    '  vColor = aColor;',
    '  vParams = aParams;',
    '  vDecal = aDecal;',
    '  vExtra = aExtra;',
    '  gl_Position = uViewProj * world;',
    '}'
  ].join('\n');

  var SURFACE = [
    'uniform sampler2D uAtlas;',
    'float hash12(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    'vec3 toLinear(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }',
    /* the surface colour (sRGB), with the engine's decal rule: a decal
       prints on the part's own +Z face, or over all of it when wrapped */
    'vec4 surface(out bool cut) {',
    '  vec3 base = vColor.rgb;',
    '  float alpha = vColor.a;',
    '  cut = false;',
    '  bool sticker = alpha < 0.0;',
    '  if (sticker) alpha = 0.0;',
    '  float material = vParams.y;',
    '  if (material > 3.5 && material < 4.5) {',
    '    float g = hash12(floor(vWorld.xz * 0.7));',
    '    float g2 = hash12(floor(vWorld.xz * 2.3) + 7.0);',
    '    base *= 0.92 + g * 0.12 + g2 * 0.05;',
    '  }',
    '  if (vDecal.z > 0.0 && (vDecal.w > 1.5 || vObjN.z > 0.6)) {',
    '    vec2 duv = vec2(vUV.x, 1.0 - vUV.y) * vDecal.z + vDecal.xy;',
    '    vec4 tex = texture(uAtlas, duv);',
    '    base = mix(base, tex.rgb, tex.a);',
    '    if (sticker) { base = tex.rgb; alpha = tex.a; }',
    '  }',
    '  if (sticker && alpha < 0.5) cut = true;',
    '  return vec4(base, alpha);',
    '}',
    /* studs: a round boss on every upward face of a studded part, as a
       bump rather than a painted ring, so the light finds its edge */
    'vec3 studNormal(vec3 n, out float studAO) {',
    '  studAO = 1.0;',
    '  if (vParams.x < 0.5 || n.y < 0.75) return n;',
    '  vec2 cell = fract(vLocal.xz + vec2(0.5)) - 0.5;',
    '  float d = length(cell);',
    '  float R = 0.29;',
    '  float edge = smoothstep(R + 0.035, R - 0.02, d);',
    '  float rim = smoothstep(R + 0.035, R, d) - smoothstep(R, R - 0.035, d);',
    '  vec2 dir = d > 1e-4 ? cell / d : vec2(0.0);',
    '  vec3 bump = normalize(n + vec3(dir.x, 0.0, dir.y) * rim * 1.4);',
    '  studAO = mix(0.86, 1.0, edge) * (1.0 - 0.06 * smoothstep(R + 0.12, R + 0.02, d) * (1.0 - edge));',
    '  return normalize(mix(n, bump, 1.0));',
    '}'
  ].join('\n');

  var GBUFFER_FS = HEAD + [
    'in vec3 vWorld;', 'in vec3 vNormal;', 'in vec3 vObjN;', 'in vec2 vUV;', 'in vec3 vLocal;',
    'in vec4 vColor;', 'flat in vec4 vParams;', 'flat in vec4 vDecal;', 'flat in vec4 vExtra;',
    SURFACE,
    'layout(location=0) out vec4 oAlbedo;',
    'layout(location=1) out vec4 oNormal;',
    'layout(location=2) out vec4 oPos;',
    'void main() {',
    '  bool cut;',
    '  vec4 s = surface(cut);',
    '  if (cut) discard;',
    '  vec3 n = normalize(vNormal);',
    '  if (!gl_FrontFacing) n = -n;',
    '  float studAO;',
    '  n = studNormal(n, studAO);',
    '  vec3 albedo = toLinear(s.rgb) * studAO;',
    // material in .a (0 plastic, 1 metal, 2 neon, 3 glass, 4 grass, 5 bright:
    // plastic that the world's dimming leaves alone)
    '  oAlbedo = vec4(albedo, vParams.y / 8.0);',
    '  oNormal = vec4(n, vParams.z);',
    // layer: 1 = a character or a pet (gets the rim light), 0 = the world;
    // rim strength rides along in the fraction
    '  oPos = vec4(vWorld, vParams.w + vExtra.x * 0.1);',
    '}'
  ].join('\n');

  var DEPTH_FS = HEAD + [
    'in vec3 vWorld;', 'in vec3 vNormal;', 'in vec3 vObjN;', 'in vec2 vUV;', 'in vec3 vLocal;',
    'in vec4 vColor;', 'flat in vec4 vParams;', 'flat in vec4 vDecal;', 'flat in vec4 vExtra;',
    SURFACE,
    'out vec4 o;',
    'void main() {',
    '  bool cut;',
    '  vec4 s = surface(cut);',
    '  if (cut) discard;',
    // see-through parts throw a lighter shadow: dither them out
    '  if (vColor.a < 0.999 && vColor.a >= 0.0) {',
    '    float h = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);',
    '    if (h > vColor.a * 0.8) discard;',
    '  }',
    '  o = vec4(1.0);',
    '}'
  ].join('\n');

  var QUAD_VS = HEAD + [
    'const vec2 P[3] = vec2[3](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));',
    'out vec2 vUV;',
    'void main() {',
    '  vec2 p = P[gl_VertexID];',
    '  vUV = p * 0.5 + 0.5;',
    '  gl_Position = vec4(p, 0.0, 1.0);',
    '}'
  ].join('\n');

  /* One light direction's worth of light, added into the accumulation
     buffers: irradiance in o0, and how much of each light got through in o1
     (x sky, y sun, z key) so the composite can use them for speculars and
     for occluding the bounce light. */
  var ACCUM_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uPos;',
    'uniform sampler2D uNormal;',
    'uniform highp sampler2DShadow uShadowA;',
    'uniform highp sampler2DShadow uShadowB;',
    'uniform mat4 uLightA;',
    'uniform mat4 uLightB;',
    'uniform float uUseB;',
    'uniform vec3 uDir;',
    'uniform vec3 uRadiance;',
    'uniform vec3 uChannel;',
    'uniform float uWrap;',
    'uniform vec2 uTexelA;',
    'uniform vec2 uTexelB;',
    'uniform float uBiasA;',
    'uniform float uBiasB;',
    'uniform float uSoft;',
    'uniform int uTaps;',
    'uniform float uWorld;',
    'layout(location=0) out vec4 o0;',
    'layout(location=1) out vec4 o1;',
    'float pcf(highp sampler2DShadow map, vec3 c, vec2 texel, float soft) {',
    '  if (uTaps < 2) return texture(map, c);',
    '  float sum = 0.0;',
    '  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {',
    '    sum += texture(map, vec3(c.xy + vec2(float(x), float(y)) * texel * soft, c.z));',
    '  }',
    '  return sum / 9.0;',
    '}',
    'float visibility(vec3 wp, vec3 n) {',
    '  vec4 a = uLightA * vec4(wp + n * uBiasA, 1.0);',
    '  vec3 ca = a.xyz / a.w * 0.5 + 0.5;',
    '  if (all(greaterThan(ca, vec3(0.002))) && all(lessThan(ca, vec3(0.998)))) {',
    '    return pcf(uShadowA, ca, uTexelA, uSoft);',
    '  }',
    '  if (uUseB > 0.5) {',
    '    vec4 b = uLightB * vec4(wp + n * uBiasB, 1.0);',
    '    vec3 cb = b.xyz / b.w * 0.5 + 0.5;',
    '    if (all(greaterThan(cb, vec3(0.0))) && all(lessThan(cb, vec3(1.0)))) {',
    '      return pcf(uShadowB, cb, uTexelB, 1.0);',
    '    }',
    '  }',
    '  return 1.0;',
    '}',
    'void main() {',
    '  ivec2 px = ivec2(gl_FragCoord.xy);',
    '  vec4 P = texelFetch(uPos, px, 0);',
    '  if (P.w < -0.5) { o0 = vec4(0.0); o1 = vec4(0.0); return; }',
    '  vec3 n = texelFetch(uNormal, px, 0).xyz;',
    '  float ndl = dot(n, uDir);',
    '  float lit = uWrap > 0.0 ? clamp((ndl + uWrap) / (1.0 + uWrap), 0.0, 1.0) : max(ndl, 0.0);',
    '  if (lit <= 0.0) { o0 = vec4(0.0); o1 = vec4(0.0); return; }',
    '  float vis = visibility(P.xyz, n);',
    '  float wk = P.w > 0.5 ? 1.0 : uWorld;',
    '  o0 = vec4(uRadiance * lit * vis * wk, 0.0);',
    '  float front = ndl > 0.0 ? 1.0 : 0.0;',
    '  o1 = vec4(uChannel.x * vis * max(ndl, 0.0), uChannel.y * vis * front,',
    '            uChannel.z * vis * front, uChannel.x * max(ndl, 0.0));',
    '}'
  ].join('\n');

  /* The sky: a gradient from the zenith down to the horizon, the sun and its
     glow, and a layer of soft painted clouds lit from the sun's side.  Shared by the composite
     (sky pixels, fog colour) and the light dome (its colour per direction
     is worked out on the CPU from the same numbers). */
  var SKY_GLSL = [
    'uniform vec3 uSkyTop;',
    'uniform vec3 uSkyMid;',
    'uniform vec3 uSkyHorizon;',
    'uniform vec3 uSkyGlow;',
    'uniform vec3 uSunDir;',
    'uniform vec3 uSunColor;',
    'uniform float uCloudAmount;',
    'uniform vec3 uCloudLit;',
    'uniform vec3 uCloudShade;',
    'float hsh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    'float vnoise(vec2 p) {',
    '  vec2 i = floor(p), f = fract(p);',
    '  f = f * f * (3.0 - 2.0 * f);',
    '  float a = hsh(i), b = hsh(i + vec2(1.0, 0.0));',
    '  float c = hsh(i + vec2(0.0, 1.0)), d = hsh(i + vec2(1.0, 1.0));',
    '  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);',
    '}',
    'float fbm(vec2 p) {',
    '  float v = 0.0, amp = 0.5;',
    '  for (int i = 0; i < 6; i++) { v += amp * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); amp *= 0.5; }',
    '  return v;',
    '}',
    'vec3 skyColor(vec3 dir, bool withSun) {',
    '  float e = dir.y;',
    '  float h = clamp(e, 0.0, 1.0);',
    '  vec3 sky = mix(uSkyHorizon, uSkyMid, smoothstep(0.0, 0.22, h));',
    '  sky = mix(sky, uSkyTop, smoothstep(0.18, 0.85, h));',
    '  float s = max(dot(dir, uSunDir), 0.0);',
    // the warm glow round the sun spreads along the horizon
    '  float band = exp(-max(e, 0.0) * 7.0);',
    '  sky += uSkyGlow * (pow(s, 6.0) * 0.26 + pow(s, 70.0) * 0.38) * mix(0.6, 1.0, band);',
    '  if (withSun) {',
    '    sky += uSunColor * (pow(s, 900.0) * 0.9 + smoothstep(0.99955, 0.99975, s) * 7.0);',
    '  }',
    '  if (e < 0.0) sky = mix(sky, uSkyHorizon * 0.92, clamp(-e * 6.0, 0.0, 1.0));',
    '  return sky;',
    '}',
    'vec3 skyWithClouds(vec3 dir) {',
    '  vec3 sky = skyColor(dir, true);',
    '  if (dir.y > 0.003 && uCloudAmount > 0.0) {',
    '    vec2 uv = dir.xz / (dir.y + 0.10);',
    // a warped field: big soft heaps, broken edges
    '    vec2 w = vec2(fbm(uv * 0.22 + vec2(1.7, 9.2)), fbm(uv * 0.22 + vec2(8.3, 2.8)));',
    '    float base = fbm(uv * 0.26 + w * 1.6 + vec2(3.1, 1.3));',
    '    float detail = fbm(uv * 1.05 - vec2(0.7, 2.9) + w);',
    '    float shape = base * 0.85 + detail * 0.25;',
    '    float c = smoothstep(0.50, 0.64, shape);',
    '    c *= smoothstep(0.015, 0.16, dir.y) * uCloudAmount;',
    '    float s = max(dot(dir, uSunDir), 0.0);',
    // lit from the low sun: warm undersides toward it, cool grey tops away
    '    float thick = smoothstep(0.50, 0.80, shape);',
    '    float lit = clamp(0.55 + (detail - 0.5) * 1.4 - thick * 0.35, 0.0, 1.0);',
    '    vec3 cloud = mix(uCloudShade, uCloudLit, lit);',
    '    cloud += uSkyGlow * (pow(s, 7.0) * 0.45 + 0.08);',
    '    cloud += uSunColor * pow(s, 60.0) * (1.0 - thick) * 0.12;',
    '    c *= 1.0 - smoothstep(0.985, 0.9995, s) * 0.85;',
    '    sky = mix(sky, cloud, clamp(c, 0.0, 1.0));',
    '  }',
    '  return sky;',
    '}'
  ].join('\n');

  var COMPOSITE_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uAlbedo;',
    'uniform sampler2D uNormal;',
    'uniform sampler2D uPos;',
    'uniform sampler2D uAccum;',
    'uniform sampler2D uVis;',
    'uniform mat4 uInvViewProj;',
    'uniform vec3 uEye;',
    'uniform vec3 uBounce;',
    'uniform vec3 uRimColor;',
    'uniform vec3 uRimDir;',
    'uniform float uRimStrength;',
    'uniform vec3 uFogColor;',
    'uniform float uFogStart;',
    'uniform float uFogEnd;',
    'uniform float uFogMax;',
    'uniform vec3 uKeyDir;',
    'uniform vec3 uKeyColor;',
    'uniform float uNeon;',
    'uniform vec2 uSize;',
    'uniform vec3 uCharLift;',
    'uniform float uWorldLight;',
    'uniform float uWorldSat;',
    'uniform float uSkySat;',
    'uniform vec2 uSatRange;',
    SKY_GLSL,
    'vec3 saturate3(vec3 c, float k) { return mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, k); }',
    'out vec4 o;',
    'void main() {',
    '  ivec2 px = ivec2(gl_FragCoord.xy);',
    '  vec4 P = texelFetch(uPos, px, 0);',
    '  vec2 ndc = gl_FragCoord.xy / uSize * 2.0 - 1.0;',
    '  vec4 far = uInvViewProj * vec4(ndc, 1.0, 1.0);',
    '  vec3 ray = normalize(far.xyz / far.w - uEye);',
    '  if (P.w < -0.5) { o = vec4(saturate3(skyWithClouds(ray), uSkySat), 1.0); return; }',
    '  vec4 A = texelFetch(uAlbedo, px, 0);',
    '  vec4 N = texelFetch(uNormal, px, 0);',
    '  vec3 n = N.xyz;',
    '  vec3 albedo = A.rgb;',
    '  float material = floor(A.a * 8.0 + 0.5);',
    '  vec3 irr = texelFetch(uAccum, px, 0).rgb;',
    '  vec3 vis = texelFetch(uVis, px, 0).rgb;',
    '  vec4 visW = texelFetch(uVis, px, 0);',
    '  float skyVis = visW.w > 1e-5 ? clamp(visW.x / visW.w, 0.0, 1.0) : 1.0;',
    '  vec3 V = normalize(uEye - P.xyz);',
    // light bounced off the meadow, from below, occluded as the sky is
    '  float below = clamp(-n.y * 0.5 + 0.5, 0.0, 1.0);',
    '  vec3 bounce = uBounce * below * below * (0.35 + 0.65 * skyVis);',
    '  vec3 col = albedo * (irr + bounce);',
    '  if (material > 0.5 && material < 1.5) {',
    // metal: a sharp highlight from the sun and a broad one from the key
    '    vec3 h1 = normalize(V + uSunDir);',
    '    vec3 h2 = normalize(V + uKeyDir);',
    '    float sp = pow(max(dot(n, h1), 0.0), 60.0) * vis.y * 2.2;',
    '    float sp2 = pow(max(dot(n, h2), 0.0), 24.0) * vis.z * 0.9;',
    '    vec3 refl = reflect(-V, n);',
    '    vec3 env = skyColor(normalize(vec3(refl.x, abs(refl.y), refl.z)), false);',
    '    col = col * 0.75 + albedo * env * 0.35 * skyVis + (uSunColor * sp + uKeyColor * sp2) * mix(vec3(1.0), albedo * 2.0, 0.5);',
    '  } else if (material > 1.5 && material < 2.5) {',
    // neon: lit from inside -- real light, so it blooms
    '    col = albedo * uNeon + col * 0.25;',
    '  } else if (material > 2.5 && material < 3.5) {',
    '    float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);',
    '    col += vec3(0.3) * fres;',
    '  } else {',
    // plastic: the engine's look is moulded plastic -- a soft sheen
    '    vec3 h = normalize(V + uSunDir);',
    '    vec3 hk = normalize(V + uKeyDir);',
    '    float sp = pow(max(dot(n, h), 0.0), 36.0) * vis.y * 0.10;',
    '    float spk = pow(max(dot(n, hk), 0.0), 20.0) * vis.z * 0.07;',
    '    col += uSunColor * sp + uKeyColor * spk;',
    '  }',
    '  col += albedo * N.w;',
    // the rim: characters catch the low sun round their edges
    '  float layer = floor(P.w + 0.001);',
    // the world sits a little under the cast, so the characters stand out
    // from it -- all but what is marked bright (the confetti in the air)
    '  if (layer < 0.5 && abs(material - 5.0) > 0.5) col *= uWorldLight;',
    // ...and quieter in colour, the confetti included, so the cast's colours
    // are the loudest thing in the picture
    '  float wd = length(P.xyz - uEye);',
    '  if (layer < 0.5) col = saturate3(col, mix(1.0, uWorldSat, smoothstep(uSatRange.x, uSatRange.y, wd)));',
    '  float rimK = fract(P.w + 0.001) * 10.0;',
    '  if (layer > 0.5) {',
    // shade on a character stays warm: a little of the bounce off the
    // meadow and the light through skin, so yellow never goes olive
    '    col += albedo * uCharLift * (1.0 - 0.75 * clamp(vis.y, 0.0, 1.0)) * (0.5 + 0.5 * skyVis);',
    '  }',
    '  if (rimK > 0.01) {',
    '    float fres = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 2.6);',
    '    float side = clamp(dot(n, uRimDir) * 0.75 + 0.35, 0.0, 1.0);',
    '    col += uRimColor * fres * side * uRimStrength * rimK * (0.3 + 0.7 * clamp(vis.z, 0.0, 1.0));',
    '  }',
    // aerial perspective: distance fades toward the haze of the horizon
    '  float dist = length(P.xyz - uEye);',
    '  float f = clamp((dist - uFogStart) / max(uFogEnd - uFogStart, 1.0), 0.0, 1.0);',
    '  f = f * f * (3.0 - 2.0 * f) * uFogMax;',
    '  vec3 haze = saturate3(mix(uFogColor, skyColor(normalize(vec3(ray.x, max(ray.y, 0.02), ray.z)), false), 0.55), uSkySat);',
    '  col = mix(col, haze, f);',
    '  o = vec4(col, 1.0);',
    '}'
  ].join('\n');

  /* See-through parts (fairy wings, lenses, glass): drawn forward over the
     composite, with an approximation of the same light. */
  var FORWARD_FS = HEAD + [
    'in vec3 vWorld;', 'in vec3 vNormal;', 'in vec3 vObjN;', 'in vec2 vUV;', 'in vec3 vLocal;',
    'in vec4 vColor;', 'flat in vec4 vParams;', 'flat in vec4 vDecal;', 'flat in vec4 vExtra;',
    SURFACE,
    'uniform vec3 uEye;',
    'uniform vec3 uSunDir;',
    'uniform vec3 uSunColor;',
    'uniform vec3 uKeyDir;',
    'uniform vec3 uKeyColor;',
    'uniform vec3 uAmbient;',
    'uniform float uNeon;',
    'uniform float uWorldLight;',
    'uniform float uWorldSat;',
    'out vec4 o;',
    'void main() {',
    '  bool cut;',
    '  vec4 s = surface(cut);',
    '  if (cut) discard;',
    '  vec3 n = normalize(vNormal);',
    '  if (!gl_FrontFacing) n = -n;',
    '  vec3 albedo = toLinear(s.rgb);',
    '  vec3 V = normalize(uEye - vWorld);',
    '  float ndl = max(dot(n, uSunDir), 0.0) * 0.6 + 0.4;',
    '  float ndk = max(dot(n, uKeyDir), 0.0) * 0.6 + 0.4;',
    '  vec3 col = albedo * (uAmbient + uSunColor * ndl * 0.5 + uKeyColor * ndk * 0.6);',
    '  float material = vParams.y;',
    '  float alpha = s.a;',
    '  if (material > 1.5 && material < 2.5) col = albedo * uNeon;',
    '  if (material > 2.5 && material < 3.5) {',
    '    float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);',
    '    col += vec3(0.35) * fres; alpha = min(1.0, alpha + fres * 0.35);',
    '  }',
    '  vec3 h = normalize(V + uSunDir);',
    '  col += uSunColor * pow(max(dot(n, h), 0.0), 50.0) * 0.6;',
    '  col += albedo * vParams.z;',
    '  if (vParams.w < 0.5 && abs(material - 5.0) > 0.5) col *= uWorldLight;',
    '  if (vParams.w < 0.5) col = mix(vec3(dot(col, vec3(0.2126, 0.7152, 0.0722))), col, uWorldSat);',
    '  o = vec4(col, clamp(alpha, 0.0, 1.0));',
    '}'
  ].join('\n');

  /* Circle of confusion, from distance, into .a of a copy of the image. */
  var COC_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uColor;',
    'uniform sampler2D uPos;',
    'uniform vec3 uEye;',
    'uniform float uFocus;',
    'uniform float uAperture;',
    'uniform float uMaxCoc;',
    'uniform float uNearKeep;',
    'out vec4 o;',
    'void main() {',
    '  ivec2 px = ivec2(gl_FragCoord.xy);',
    '  vec3 c = texelFetch(uColor, px, 0).rgb;',
    '  vec4 P = texelFetch(uPos, px, 0);',
    '  float d = P.w < -0.5 ? 10000.0 : length(P.xyz - uEye);',
    '  float coc = uAperture * (d - uFocus) / d;',
    // the subjects stay sharp however deep the group stands
    '  if (P.w > 0.5) coc *= 0.0;',
    '  if (coc < 0.0) coc *= uNearKeep;',
    '  coc = clamp(coc, -uMaxCoc, uMaxCoc);',
    '  o = vec4(c, coc);',
    '}'
  ].join('\n');

  /* A gather blur over a golden-angle disc.  Each sample counts if its own
     circle of confusion reaches this pixel, so sharp subjects never smear
     into the blurred world behind them, and the world behind never bleeds
     onto them. */
  var DOF_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uSrc;',
    'uniform vec2 uTexel;',
    'uniform float uMaxCoc;',
    'out vec4 o;',
    'const int TAPS = 96;',
    'void main() {',
    '  vec4 centre = texture(uSrc, vUV);',
    '  float cc = abs(centre.a);',
    '  if (uMaxCoc < 0.5) { o = centre; return; }',
    '  vec3 acc = centre.rgb;',
    '  float wsum = 1.0;',
    '  float radius = uMaxCoc;',
    '  for (int i = 1; i < TAPS; i++) {',
    '    float fi = float(i);',
    '    float r = sqrt(fi / float(TAPS)) * radius;',
    '    float th = fi * 2.39996323;',
    '    vec2 off = vec2(cos(th), sin(th)) * r;',
    '    vec4 s = texture(uSrc, vUV + off * uTexel);',
    '    float sc = abs(s.a);',
    // a sample contributes if its blur disc covers us; a sharp sample only
    // contributes to pixels that are themselves blurred less than it is far
    '    float reach = smoothstep(r - 1.0, r + 1.0, sc);',
    '    float own = smoothstep(r - 1.0, r + 1.0, cc);',
    '    float w = s.a > centre.a + 0.5 ? min(reach, own) : reach;',
    '    w = max(w, 0.0);',
    '    acc += s.rgb * w;',
    '    wsum += w;',
    '  }',
    '  vec3 blurred = acc / wsum;',
    '  float k = smoothstep(0.5, 2.0, cc);',
    '  o = vec4(mix(centre.rgb, blurred, k), centre.a);',
    '}'
  ].join('\n');

  var BRIGHT_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uSrc;',
    'uniform float uThreshold;',
    'uniform vec2 uTexel;',
    'out vec4 o;',
    'void main() {',
    '  vec3 c = vec3(0.0);',
    '  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {',
    '    c += texture(uSrc, vUV + vec2(float(x), float(y)) * uTexel).rgb;',
    '  }',
    '  c /= 9.0;',
    '  c = min(c, vec3(3.0));',
    '  float l = max(c.r, max(c.g, c.b));',
    '  float k = smoothstep(uThreshold, uThreshold * 2.2, l);',
    '  o = vec4(c * k, 1.0);',
    '}'
  ].join('\n');

  var BLUR_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uSrc;',
    'uniform vec2 uDir;',
    'out vec4 o;',
    'void main() {',
    '  float w[7] = float[7](0.1964825501511404, 0.2969069646728344, 0.09447039785044732,',
    '                        0.010381362401148057, 0.0, 0.0, 0.0);',
    '  vec3 c = texture(uSrc, vUV).rgb * w[0];',
    '  c += (texture(uSrc, vUV + uDir * 1.411764705882353).rgb + texture(uSrc, vUV - uDir * 1.411764705882353).rgb) * w[1];',
    '  c += (texture(uSrc, vUV + uDir * 3.2941176470588234).rgb + texture(uSrc, vUV - uDir * 3.2941176470588234).rgb) * w[2];',
    '  c += (texture(uSrc, vUV + uDir * 5.176470588235294).rgb + texture(uSrc, vUV - uDir * 5.176470588235294).rgb) * w[3];',
    '  o = vec4(c, 1.0);',
    '}'
  ].join('\n');

  /* Light shafts: the bright sky is smeared toward the sun's place on the
     screen, so the low sun streams through every gap -- between friends,
     through the confetti -- the way it does at golden hour. */
  var SKYMASK_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uColor;',
    'uniform sampler2D uPos;',
    'uniform vec2 uSrcSize;',
    'uniform float uThreshold;',
    'out vec4 o;',
    'void main() {',
    '  vec2 px = vUV * uSrcSize;',
    '  float sky = 0.0;',
    '  vec3 c = vec3(0.0);',
    '  for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) {',
    '    ivec2 q = ivec2(px) + ivec2(x, y) - 1;',
    '    float isSky = texelFetch(uPos, q, 0).w < -0.5 ? 1.0 : 0.0;',
    '    sky += isSky;',
    '    c += texelFetch(uColor, q, 0).rgb * isSky;',
    '  }',
    '  c /= 4.0;',
    '  float l = dot(c, vec3(0.3, 0.5, 0.2));',
    '  o = vec4(c * smoothstep(uThreshold, uThreshold * 1.8, l), 1.0);',
    '}'
  ].join('\n');

  var SHAFTS_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uMask;',
    'uniform vec2 uSun;',
    'uniform float uDensity;',
    'uniform float uDecay;',
    'out vec4 o;',
    'const int N = 96;',
    'void main() {',
    '  vec2 d = (uSun - vUV) * (uDensity / float(N));',
    '  vec2 uv = vUV;',
    '  float w = 1.0;',
    '  vec3 acc = vec3(0.0);',
    '  float jitter = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);',
    '  uv += d * jitter;',
    '  for (int i = 0; i < N; i++) {',
    '    uv += d;',
    '    acc += texture(uMask, uv).rgb * w;',
    '    w *= uDecay;',
    '  }',
    '  o = vec4(acc / float(N), 1.0);',
    '}'
  ].join('\n');

  var FINAL_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uSrc;',
    'uniform sampler2D uBloom0;',
    'uniform sampler2D uBloom1;',
    'uniform sampler2D uBloom2;',
    'uniform sampler2D uBloom3;',
    'uniform sampler2D uShafts;',
    'uniform vec3 uShaftColor;',
    'uniform float uExposure;',
    'uniform float uBloomK;',
    'uniform float uVignette;',
    'uniform float uGrain;',
    'uniform float uSaturation;',
    'uniform float uContrast;',
    'uniform vec3 uLift;',
    'uniform vec3 uGain;',
    'uniform vec2 uSize;',
    'out vec4 o;',
    /* Hue-preserving: the brightest channel is compressed and the others
       scaled with it, so a bright yellow stays yellow rather than drifting to
       a greenish white; only the very brightest things (the sun, a hot
       highlight) bleach toward white, the way film does. */
    'vec3 tonemap(vec3 x) {',
    '  float m = max(x.r, max(x.g, x.b));',
    '  if (m <= 1e-5) return x;',
    '  const float k = 0.8;',
    '  float mm = m < k ? m : k + (1.0 - k) * (1.0 - exp(-(m - k) / (1.0 - k)));',
    '  vec3 hue = x * (mm / m);',
    '  float over = clamp((m - 1.6) / 3.0, 0.0, 1.0);',
    '  return mix(hue, vec3(mm), over * 0.55);',
    '}',
    'float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }',
    'void main() {',
    '  vec3 c = texture(uSrc, vUV).rgb;',
    '  vec3 b = texture(uBloom0, vUV).rgb * 0.45 + texture(uBloom1, vUV).rgb * 0.30 +',
    '           texture(uBloom2, vUV).rgb * 0.17 + texture(uBloom3, vUV).rgb * 0.08;',
    '  c += b * uBloomK;',
    '  c += texture(uShafts, vUV).rgb * uShaftColor;',
    '  c *= uExposure;',
    '  c = tonemap(max(c, vec3(0.0)));',
    '  c = pow(c, vec3(1.0 / 2.2));',
    // a gentle grade: lifted warm shadows, a touch of contrast, saturation
    '  float l = dot(c, vec3(0.299, 0.587, 0.114));',
    '  c = mix(vec3(l), c, uSaturation);',
    '  c = (c - 0.5) * uContrast + 0.5;',
    '  c = c * uGain + uLift * (1.0 - c);',
    '  vec2 q = vUV - 0.5;',
    '  q.x *= uSize.x / uSize.y;',
    '  float v = 1.0 - uVignette * smoothstep(0.35, 1.05, length(q));',
    '  c *= v;',
    '  c += (h(gl_FragCoord.xy) - 0.5) * uGrain;',
    '  o = vec4(clamp(c, 0.0, 1.0), 1.0);',
    '}'
  ].join('\n');

  /* The supersampled image down to the output, through a small Lanczos-ish
     kernel so edges stay crisp without stair-stepping. */
  var DOWN_FS = HEAD + [
    'in vec2 vUV;',
    'uniform sampler2D uSrc;',
    'uniform vec2 uSrcSize;',
    'uniform float uScale;',
    'out vec4 o;',
    'float lanczos(float x) {',
    '  x = abs(x);',
    '  if (x < 1e-4) return 1.0;',
    '  if (x >= 2.0) return 0.0;',
    '  float px = 3.14159265 * x;',
    '  return 2.0 * sin(px) * sin(px * 0.5) / (px * px);',
    '}',
    'void main() {',
    '  vec2 centre = vUV * uSrcSize;',
    '  vec3 acc = vec3(0.0);',
    '  float wsum = 0.0;',
    '  int R = int(ceil(2.0 * uScale));',
    '  for (int y = -R; y <= R; y++) for (int x = -R; x <= R; x++) {',
    '    vec2 p = floor(centre) + vec2(float(x), float(y)) + 0.5;',
    '    vec2 d = (p - centre) / uScale;',
    '    float w = lanczos(d.x) * lanczos(d.y);',
    '    acc += texture(uSrc, p / uSrcSize).rgb * w;',
    '    wsum += w;',
    '  }',
    '  o = vec4(clamp(acc / wsum, 0.0, 1.0), 1.0);',
    '}'
  ].join('\n');

  // ------------------------------------------------------------ the studio
  function Studio(opts) {
    this.outW = opts.width;
    this.outH = opts.height;
    this.ss = opts.supersample || 2;
    this.W = Math.round(this.outW * this.ss);
    this.H = Math.round(this.outH * this.ss);
    var canvas = this.canvas = document.createElement('canvas');
    canvas.width = this.outW;
    canvas.height = this.outH;
    var gl = this.gl = canvas.getContext('webgl2', {
      antialias: false, alpha: false, depth: true, stencil: false,
      preserveDrawingBuffer: true, premultipliedAlpha: false
    });
    if (!gl) throw new Error('WebGL2 is not available');
    if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('no float render targets');
    gl.getExtension('EXT_float_blend');
    gl.getExtension('OES_texture_float_linear');
    this.log = opts.log || function () {};
    this.programs = {
      gbuffer: this.compile(INSTANCE_VS, GBUFFER_FS, 'gbuffer'),
      depth: this.compile(INSTANCE_VS, DEPTH_FS, 'depth'),
      forward: this.compile(INSTANCE_VS, FORWARD_FS, 'forward'),
      accum: this.compile(QUAD_VS, ACCUM_FS, 'accum'),
      composite: this.compile(QUAD_VS, COMPOSITE_FS, 'composite'),
      coc: this.compile(QUAD_VS, COC_FS, 'coc'),
      dof: this.compile(QUAD_VS, DOF_FS, 'dof'),
      bright: this.compile(QUAD_VS, BRIGHT_FS, 'bright'),
      blur: this.compile(QUAD_VS, BLUR_FS, 'blur'),
      final: this.compile(QUAD_VS, FINAL_FS, 'final'),
      skymask: this.compile(QUAD_VS, SKYMASK_FS, 'skymask'),
      shafts: this.compile(QUAD_VS, SHAFTS_FS, 'shafts'),
      down: this.compile(QUAD_VS, DOWN_FS, 'down')
    };
    this.emptyVAO = gl.createVertexArray();
    this.meshes = {};
  }

  Studio.prototype.compile = function (vs, fs, name) {
    var gl = this.gl;
    function sh(type, src) {
      var s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
        throw new Error('[' + name + '] ' + gl.getShaderInfoLog(s));
      }
      return s;
    }
    var p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      throw new Error('[' + name + ' link] ' + gl.getProgramInfoLog(p));
    }
    p.u = {};
    var n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (var i = 0; i < n; i++) {
      var info = gl.getActiveUniform(p, i);
      var key = info.name.replace(/\[0\]$/, '');
      p.u[key] = gl.getUniformLocation(p, info.name);
    }
    return p;
  };

  Studio.prototype.texture = function (w, h, internal, format, type, filter) {
    var gl = this.gl;
    var t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, internal, w, h);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter || gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter || gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    t.w = w; t.h = h;
    return t;
  };

  Studio.prototype.target = function (colours, depth) {
    var gl = this.gl;
    var fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    var bufs = [];
    colours.forEach(function (t, i) {
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0);
      bufs.push(gl.COLOR_ATTACHMENT0 + i);
    });
    if (depth) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, depth, 0);
    gl.drawBuffers(bufs.length ? bufs : [gl.NONE]);
    if (!bufs.length) gl.readBuffer(gl.NONE);
    var status = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
    if (status !== gl.FRAMEBUFFER_COMPLETE) throw new Error('framebuffer incomplete: ' + status);
    fb.w = (colours[0] || depth).w;
    fb.h = (colours[0] || depth).h;
    return fb;
  };

  Studio.prototype.depthTexture = function (w, h, compare) {
    var gl = this.gl;
    var t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT32F, w, h);
    var f = compare ? gl.LINEAR : gl.NEAREST;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (compare) {
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    }
    t.w = w; t.h = h;
    return t;
  };

  /* Upload the engine's meshes: one vertex and one index buffer each. */
  Studio.prototype.prepareMeshes = function () {
    var gl = this.gl, self = this;
    var built = Geometry.build();
    Object.keys(built).forEach(function (name) {
      if (name === 'quad') return;
      var m = built[name];
      var count = m.positions.length / 3;
      var inter = new Float32Array(count * 8);
      for (var i = 0; i < count; i++) {
        inter[i * 8] = m.positions[i * 3];
        inter[i * 8 + 1] = m.positions[i * 3 + 1];
        inter[i * 8 + 2] = m.positions[i * 3 + 2];
        inter[i * 8 + 3] = m.normals[i * 3];
        inter[i * 8 + 4] = m.normals[i * 3 + 1];
        inter[i * 8 + 5] = m.normals[i * 3 + 2];
        inter[i * 8 + 6] = m.uvs[i * 2];
        inter[i * 8 + 7] = m.uvs[i * 2 + 1];
      }
      var vbo = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
      gl.bufferData(gl.ARRAY_BUFFER, inter, gl.STATIC_DRAW);
      var ibo = gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.indices, gl.STATIC_DRAW);
      var native = (global.Shapes && Shapes.native && Shapes.native[name]) || [1, 1, 1];
      self.meshes[name] = {
        vbo: vbo, ibo: ibo, count: m.indices.length,
        type: (m.indices instanceof Uint32Array) ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT,
        native: native, tris: m.indices.length / 3
      };
    });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null);
  };

  /* Sort the parts into batches -- one per mesh, opaque and see-through
     apart -- each with its own VAO and instance buffer, uploaded once.  The
     parts that throw a shadow go first, so a shadow pass draws a prefix. */
  Studio.prototype.setParts = function (parts) {
    var gl = this.gl, self = this;
    var groups = {};
    var MAT = { metal: 1, neon: 2, glass: 3, grass: 4, bright: 5 };
    parts.forEach(function (part) {
      var kind = part.t || 'box';
      if (!self.meshes[kind]) kind = 'box';
      var see = part.a !== undefined && part.a >= 0 && part.a < 0.999;
      // a character's see-through parts are drawn apart from the world's: after
      // the depth of field, so they stay as sharp as whoever is wearing them
      var key = kind + (see ? (part.layer ? '|ac' : '|aw') : '|o');
      var g = groups[key] || (groups[key] = { kind: kind, see: see, char: see && !!part.layer, list: [] });
      g.list.push(part);
    });
    this.groups = [];
    var tris = 0;
    Object.keys(groups).forEach(function (key) {
      var g = groups[key];
      g.list.sort(function (a, b) { return (a.noShadow ? 1 : 0) - (b.noShadow ? 1 : 0); });
      var data = new Float32Array(g.list.length * STRIDE);
      g.shadowN = 0;
      g.list.forEach(function (part, i) {
        var off = i * STRIDE;
        var p = part.p, s = part.s, r = part.r || [0, 0, 0];
        M.compose(data, off, p[0], p[1], p[2], r[0] || 0, r[1] || 0, r[2] || 0,
                  s[0], s[1], s[2]);
        var c = M.hexToRgb(part.c);
        data[off + 16] = c[0]; data[off + 17] = c[1]; data[off + 18] = c[2];
        data[off + 19] = part.a === undefined ? 1 : part.a;
        data[off + 20] = part.st ? 1 : 0;
        data[off + 21] = MAT[part.m] || 0;
        data[off + 22] = part.glow || 0;
        data[off + 23] = part.layer || 0;
        var decal = part.decSlot || (part.dec ? Textures.decal(part.dec) : null);
        if (decal) {
          data[off + 24] = decal.u; data[off + 25] = decal.v; data[off + 26] = decal.s;
          data[off + 27] = part.dw ? 2 : 1;
        }
        data[off + 28] = part.rim === undefined ? (part.layer ? 1 : 0) : part.rim;
        if (!part.noShadow) g.shadowN++;
      });
      var mesh = self.meshes[g.kind];
      var vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.vbo);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 32, 0);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 32, 12);
      gl.enableVertexAttribArray(2);
      gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 32, 24);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.ibo);
      var inst = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, inst);
      gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      for (var a = 0; a < 8; a++) {
        gl.enableVertexAttribArray(3 + a);
        gl.vertexAttribPointer(3 + a, 4, gl.FLOAT, false, STRIDE * 4, a * 16);
        gl.vertexAttribDivisor(3 + a, 1);
      }
      gl.bindVertexArray(null);
      g.vao = vao;
      g.n = g.list.length;
      tris += g.n * mesh.tris;
      self.groups.push(g);
    });
    this.log('parts: ' + parts.length + ' in ' + this.groups.length + ' batches, ' +
             Math.round(tris / 1000) + 'k triangles');
  };

  Studio.prototype.uploadAtlas = function () {
    var gl = this.gl;
    var t = this.atlas = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, Textures.atlasCanvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    var aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  };

  /* Draw every batch with ``program`` and ``viewProj``: the opaque ones,
     the see-through ones (the world's, or the characters'), or (a shadow
     pass) the ones that throw a shadow. */
  Studio.prototype.drawGroups = function (program, viewProj, see, shadowPass) {
    var gl = this.gl, self = this;
    gl.uniformMatrix4fv(program.u.uViewProj, false, viewProj);
    this.groups.forEach(function (g) {
      if (see === 'opaque' && g.see) return;
      if (see === 'see' && !g.see) return;
      if (see === 'seeWorld' && (!g.see || g.char)) return;
      if (see === 'seeChar' && (!g.see || !g.char)) return;
      var n = shadowPass ? g.shadowN : g.n;
      if (!n) return;
      var mesh = self.meshes[g.kind];
      gl.bindVertexArray(g.vao);
      gl.uniform3fv(program.u.uNative, mesh.native);
      gl.drawElementsInstanced(gl.TRIANGLES, mesh.count, mesh.type, 0, n);
    });
    gl.bindVertexArray(null);
  };

  Studio.prototype.quad = function () {
    var gl = this.gl;
    gl.bindVertexArray(this.emptyVAO);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };

  Studio.prototype.bindTex = function (program, name, unit, tex) {
    var gl = this.gl;
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    if (program.u[name] !== undefined && program.u[name] !== null) gl.uniform1i(program.u[name], unit);
  };

  /* An orthographic light looking along -dir at a box (centre, half
     extents), oriented so the whole box fits. */
  function lightMatrix(dir, centre, radius, depthRadius) {
    var d = norm3(dir);
    var up = Math.abs(d[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0];
    var eye = [centre[0] + d[0] * depthRadius, centre[1] + d[1] * depthRadius,
               centre[2] + d[2] * depthRadius];
    var view = M.lookAt(new Float32Array(16), eye, centre, up);
    var proj = M.ortho(new Float32Array(16), -radius, radius, -radius, radius,
                       0.01, depthRadius * 2);
    return M.multiply(new Float32Array(16), proj, view);
  }

  Studio.prototype.render = function (cfg) {
    var gl = this.gl, self = this;
    var W = this.W, H = this.H;
    var t0 = performance.now();
    function stamp(what) { self.log(what + ' ' + Math.round(performance.now() - t0) + ' ms'); }

    // ---------------------------------------------------- camera
    var cam = cfg.camera;
    var view = M.lookAt(new Float32Array(16), cam.eye, cam.target, [0, 1, 0]);
    var proj = M.perspective(new Float32Array(16), cam.fov * Math.PI / 180, W / H,
                             cam.near || 0.5, cam.far || 2000);
    // a lens shift moves the frame without tilting the verticals
    if (cam.shiftY) proj[9] += cam.shiftY;
    if (cam.shiftX) proj[8] += cam.shiftX;
    var viewProj = M.multiply(new Float32Array(16), proj, view);
    var invViewProj = M.invert(new Float32Array(16), viewProj);
    this.viewProj = viewProj;

    // ---------------------------------------------------- G-buffer
    var albedo = this.texture(W, H, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE);
    var normal = this.texture(W, H, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT);
    var pos = this.texture(W, H, gl.RGBA32F, gl.RGBA, gl.FLOAT);
    var depth = this.depthTexture(W, H, false);
    var gfb = this.target([albedo, normal, pos], depth);
    gl.viewport(0, 0, W, H);
    gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]);
    gl.clearBufferfv(gl.COLOR, 1, [0, 1, 0, 0]);
    gl.clearBufferfv(gl.COLOR, 2, [0, 0, 0, -1]);
    gl.clearBufferfv(gl.DEPTH, 0, [1]);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.BLEND);
    gl.disable(gl.CULL_FACE);
    var gp = this.programs.gbuffer;
    gl.useProgram(gp);
    this.bindTex(gp, 'uAtlas', 0, this.atlas);
    this.drawGroups(gp, viewProj, 'opaque');
    gl.finish();
    stamp('gbuffer');

    // ---------------------------------------------------- light accumulation
    var accum = this.texture(W, H, gl.RGBA32F, gl.RGBA, gl.FLOAT);
    var visT = this.texture(W, H, gl.RGBA32F, gl.RGBA, gl.FLOAT);
    var afb = this.target([accum, visT], null);
    gl.viewport(0, 0, W, H);
    gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]);
    gl.clearBufferfv(gl.COLOR, 1, [0, 0, 0, 0]);

    var nearRes = cfg.shadow.nearRes || 2048, farRes = cfg.shadow.farRes || 2048;
    var shadowA = this.depthTexture(nearRes, nearRes, true);
    var shadowB = this.depthTexture(farRes, farRes, true);
    var sfbA = this.target([], shadowA);
    var sfbB = this.target([], shadowB);
    var dp = this.programs.depth;
    var ap = this.programs.accum;
    var near = cfg.shadow.near;   // {centre, radius, depth}
    var farBox = cfg.shadow.far;

    function shadowPass(fb, res, matrix) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.viewport(0, 0, res, res);
      gl.clearBufferfv(gl.DEPTH, 0, [1]);
      gl.enable(gl.DEPTH_TEST);
      gl.depthFunc(gl.LEQUAL);
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.enable(gl.POLYGON_OFFSET_FILL);
      gl.polygonOffset(1.6, 3.0);
      gl.useProgram(dp);
      self.bindTex(dp, 'uAtlas', 0, self.atlas);
      self.drawGroups(dp, matrix, 'all', true);
      gl.disable(gl.POLYGON_OFFSET_FILL);
    }

    var lights = cfg.lights;      // [{dir, radiance:[r,g,b], channel:[x,y,z], wrap, far:bool, soft}]
    var useFarFor = cfg.shadow.farFor || {};
    lights.forEach(function (L, i) {
      var mA = lightMatrix(L.dir, near.centre, near.radius, near.depth);
      shadowPass(sfbA, nearRes, mA);
      var mB = null;
      if (L.far) {
        mB = lightMatrix(L.dir, farBox.centre, farBox.radius, farBox.depth);
        shadowPass(sfbB, farRes, mB);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, afb);
      gl.viewport(0, 0, W, H);
      gl.disable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(ap);
      self.bindTex(ap, 'uPos', 0, pos);
      self.bindTex(ap, 'uNormal', 1, normal);
      self.bindTex(ap, 'uShadowA', 2, shadowA);
      self.bindTex(ap, 'uShadowB', 3, shadowB);
      gl.uniformMatrix4fv(ap.u.uLightA, false, mA);
      gl.uniformMatrix4fv(ap.u.uLightB, false, mB || mA);
      gl.uniform1f(ap.u.uUseB, mB ? 1 : 0);
      gl.uniform3fv(ap.u.uDir, norm3(L.dir));
      gl.uniform3fv(ap.u.uRadiance, L.radiance);
      gl.uniform3fv(ap.u.uChannel, L.channel || [0, 0, 0]);
      gl.uniform1f(ap.u.uWrap, L.wrap || 0);
      gl.uniform2f(ap.u.uTexelA, 1 / nearRes, 1 / nearRes);
      gl.uniform2f(ap.u.uTexelB, 1 / farRes, 1 / farRes);
      gl.uniform1f(ap.u.uBiasA, (near.radius * 2 / nearRes) * 1.5);
      gl.uniform1f(ap.u.uBiasB, (farBox.radius * 2 / farRes) * 1.5);
      gl.uniform1f(ap.u.uSoft, L.soft || 1.0);
      gl.uniform1i(ap.u.uTaps, L.taps || 9);
      gl.uniform1f(ap.u.uWorld, L.world === undefined ? 1 : L.world);
      self.quad();
      gl.disable(gl.BLEND);
      if (i % 8 === 7) gl.finish();
    });
    gl.finish();
    stamp('lights x' + lights.length);

    // ---------------------------------------------------- composite
    var hdr = this.texture(W, H, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
    var cfb = this.target([hdr], depth);
    gl.viewport(0, 0, W, H);
    gl.disable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    var cp = this.programs.composite;
    gl.useProgram(cp);
    this.bindTex(cp, 'uAlbedo', 0, albedo);
    this.bindTex(cp, 'uNormal', 1, normal);
    this.bindTex(cp, 'uPos', 2, pos);
    this.bindTex(cp, 'uAccum', 3, accum);
    this.bindTex(cp, 'uVis', 4, visT);
    gl.uniformMatrix4fv(cp.u.uInvViewProj, false, invViewProj);
    gl.uniform3fv(cp.u.uEye, cam.eye);
    gl.uniform2f(cp.u.uSize, W, H);
    this.setSky(cp, cfg.sky);
    gl.uniform3fv(cp.u.uBounce, cfg.bounce);
    gl.uniform3fv(cp.u.uRimColor, cfg.rim.color);
    gl.uniform3fv(cp.u.uRimDir, norm3(cfg.rim.dir));
    gl.uniform1f(cp.u.uRimStrength, cfg.rim.strength);
    gl.uniform3fv(cp.u.uFogColor, cfg.fog.color);
    gl.uniform1f(cp.u.uFogStart, cfg.fog.start);
    gl.uniform1f(cp.u.uFogEnd, cfg.fog.end);
    gl.uniform1f(cp.u.uFogMax, cfg.fog.max);
    gl.uniform3fv(cp.u.uKeyDir, norm3(cfg.key.dir));
    gl.uniform3fv(cp.u.uKeyColor, cfg.key.color);
    gl.uniform1f(cp.u.uNeon, cfg.neon || 2.0);
    gl.uniform3fv(cp.u.uCharLift, cfg.charLift || [0, 0, 0]);
    gl.uniform1f(cp.u.uWorldLight, cfg.worldLight === undefined ? 1 : cfg.worldLight);
    gl.uniform1f(cp.u.uWorldSat, cfg.worldSaturation === undefined ? 1 : cfg.worldSaturation);
    gl.uniform1f(cp.u.uSkySat, cfg.skySaturation === undefined ? 1 : cfg.skySaturation);
    var sr = cfg.worldSaturationRange || [0, 0.001];
    gl.uniform2f(cp.u.uSatRange, sr[0], sr[1]);
    this.quad();

    // see-through parts, forward, depth-tested against the G-buffer
    var fp = this.programs.forward;
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(false);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(fp);
    this.bindTex(fp, 'uAtlas', 0, this.atlas);
    gl.uniform3fv(fp.u.uEye, cam.eye);
    gl.uniform3fv(fp.u.uSunDir, norm3(cfg.sky.sunDir));
    gl.uniform3fv(fp.u.uSunColor, cfg.sky.sunColor);
    gl.uniform3fv(fp.u.uKeyDir, norm3(cfg.key.dir));
    gl.uniform3fv(fp.u.uKeyColor, cfg.key.color);
    gl.uniform3fv(fp.u.uAmbient, cfg.ambient);
    gl.uniform1f(fp.u.uNeon, cfg.neon || 2.0);
    gl.uniform1f(fp.u.uWorldLight, cfg.worldLight === undefined ? 1 : cfg.worldLight);
    gl.uniform1f(fp.u.uWorldSat, cfg.worldSaturation === undefined ? 1 : cfg.worldSaturation);
    this.drawGroups(fp, viewProj, 'seeWorld');
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.disable(gl.DEPTH_TEST);
    gl.finish();
    stamp('composite');

    // ---------------------------------------------------- depth of field
    var cocT = this.texture(W, H, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
    var cocFb = this.target([cocT], null);
    var kp = this.programs.coc;
    gl.useProgram(kp);
    this.bindTex(kp, 'uColor', 0, hdr);
    this.bindTex(kp, 'uPos', 1, pos);
    gl.uniform3fv(kp.u.uEye, cam.eye);
    var dof = cfg.dof;
    gl.uniform1f(kp.u.uFocus, dof.focus);
    gl.uniform1f(kp.u.uAperture, dof.aperture * this.ss);
    gl.uniform1f(kp.u.uMaxCoc, dof.maxCoc * this.ss);
    gl.uniform1f(kp.u.uNearKeep, dof.nearKeep === undefined ? 1 : dof.nearKeep);
    this.quad();
    var dofT = this.texture(W, H, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
    var dofFb = this.target([dofT], null);
    var bp = this.programs.dof;
    gl.useProgram(bp);
    this.bindTex(bp, 'uSrc', 0, cocT);
    gl.uniform2f(bp.u.uTexel, 1 / W, 1 / H);
    gl.uniform1f(bp.u.uMaxCoc, dof.maxCoc * this.ss);
    this.quad();
    // the characters' see-through parts -- fairy wings, neon fins, glass
    // balloons -- go on over the blurred picture, depth-tested against the
    // G-buffer, so they are as sharp as the characters and what shows through
    // them is as soft as the rest of the world
    var sfb = this.target([dofT], depth);
    gl.viewport(0, 0, W, H);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.depthMask(false);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(fp);
    this.bindTex(fp, 'uAtlas', 0, this.atlas);
    this.drawGroups(fp, viewProj, 'seeChar');
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.disable(gl.DEPTH_TEST);
    gl.finish();
    stamp('dof');

    // ---------------------------------------------------- bloom
    var levels = [];
    var src = dofT, sw = W, sh = H;
    var brp = this.programs.bright, blp = this.programs.blur;
    for (var lv = 0; lv < 4; lv++) {
      sw = Math.max(1, Math.round(sw / 2));
      sh = Math.max(1, Math.round(sh / 2));
      var a = this.texture(sw, sh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
      var b = this.texture(sw, sh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
      var fa = this.target([a], null), fbb = this.target([b], null);
      gl.viewport(0, 0, sw, sh);
      gl.bindFramebuffer(gl.FRAMEBUFFER, fa);
      gl.useProgram(brp);
      this.bindTex(brp, 'uSrc', 0, src);
      gl.uniform1f(brp.u.uThreshold, lv === 0 ? cfg.bloom.threshold : 0.0);
      gl.uniform2f(brp.u.uTexel, 1 / (sw * 2), 1 / (sh * 2));
      this.quad();
      gl.useProgram(blp);
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbb);
      this.bindTex(blp, 'uSrc', 0, a);
      gl.uniform2f(blp.u.uDir, 1 / sw, 0);
      this.quad();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fa);
      this.bindTex(blp, 'uSrc', 0, b);
      gl.uniform2f(blp.u.uDir, 0, 1 / sh);
      this.quad();
      levels.push(a);
      src = a;
    }
    gl.finish();
    stamp('bloom');

    // ---------------------------------------------------- light shafts
    var hw = Math.round(W / 2), hh = Math.round(H / 2);
    var maskT = this.texture(hw, hh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
    var shaftT = this.texture(hw, hh, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.LINEAR);
    var mfb = this.target([maskT], null), sfb2 = this.target([shaftT], null);
    var sh_ = cfg.shafts || { strength: 0 };
    var sunScreen = [0.5, 0.5];
    if (sh_.strength > 0) {
      var sd = norm3(cfg.sky.sunDir);
      var far = [cam.eye[0] + sd[0] * 1000, cam.eye[1] + sd[1] * 1000, cam.eye[2] + sd[2] * 1000];
      var v = [0, 0, 0, 0];
      for (var row = 0; row < 4; row++) {
        v[row] = viewProj[row] * far[0] + viewProj[4 + row] * far[1] + viewProj[8 + row] * far[2] + viewProj[12 + row];
      }
      sunScreen = [v[0] / v[3] * 0.5 + 0.5, v[1] / v[3] * 0.5 + 0.5];
      gl.viewport(0, 0, hw, hh);
      gl.bindFramebuffer(gl.FRAMEBUFFER, mfb);
      var smp = this.programs.skymask;
      gl.useProgram(smp);
      this.bindTex(smp, 'uColor', 0, hdr);
      this.bindTex(smp, 'uPos', 1, pos);
      gl.uniform2f(smp.u.uSrcSize, W, H);
      gl.uniform1f(smp.u.uThreshold, sh_.threshold || 0.8);
      this.quad();
      gl.bindFramebuffer(gl.FRAMEBUFFER, sfb2);
      var shp = this.programs.shafts;
      gl.useProgram(shp);
      this.bindTex(shp, 'uMask', 0, maskT);
      gl.uniform2f(shp.u.uSun, sunScreen[0], sunScreen[1]);
      gl.uniform1f(shp.u.uDensity, sh_.density || 0.9);
      gl.uniform1f(shp.u.uDecay, sh_.decay || 0.975);
      this.quad();
      gl.finish();
      stamp('shafts at ' + sunScreen.map(function (x) { return x.toFixed(3); }).join(','));
    }

    // ---------------------------------------------------- tone, grade
    var ldr = this.texture(W, H, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, gl.LINEAR);
    var lfb = this.target([ldr], null);
    gl.viewport(0, 0, W, H);
    var fn = this.programs.final;
    gl.useProgram(fn);
    this.bindTex(fn, 'uSrc', 0, dofT);
    for (var q = 0; q < 4; q++) this.bindTex(fn, 'uBloom' + q, 1 + q, levels[q]);
    this.bindTex(fn, 'uShafts', 5, shaftT);
    var sc = sh_.color || [1, 0.8, 0.5];
    gl.uniform3f(fn.u.uShaftColor, sc[0] * (sh_.strength || 0), sc[1] * (sh_.strength || 0),
                 sc[2] * (sh_.strength || 0));
    var g = cfg.grade;
    gl.uniform1f(fn.u.uExposure, g.exposure);
    gl.uniform1f(fn.u.uBloomK, cfg.bloom.strength);
    gl.uniform1f(fn.u.uVignette, g.vignette);
    gl.uniform1f(fn.u.uGrain, g.grain);
    gl.uniform1f(fn.u.uSaturation, g.saturation);
    gl.uniform1f(fn.u.uContrast, g.contrast);
    gl.uniform3fv(fn.u.uLift, g.lift);
    gl.uniform3fv(fn.u.uGain, g.gain);
    gl.uniform2f(fn.u.uSize, W, H);
    this.quad();

    // ---------------------------------------------------- down to size
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, this.outW, this.outH);
    var dn = this.programs.down;
    gl.useProgram(dn);
    this.bindTex(dn, 'uSrc', 0, ldr);
    gl.uniform2f(dn.u.uSrcSize, W, H);
    gl.uniform1f(dn.u.uScale, this.ss);
    this.quad();
    gl.finish();
    stamp('done');
    return this.canvas;
  };

  Studio.prototype.setSky = function (p, sky) {
    var gl = this.gl;
    gl.uniform3fv(p.u.uSkyTop, sky.top);
    gl.uniform3fv(p.u.uSkyMid, sky.mid);
    gl.uniform3fv(p.u.uSkyHorizon, sky.horizon);
    gl.uniform3fv(p.u.uSkyGlow, sky.glow);
    gl.uniform3fv(p.u.uSunDir, norm3(sky.sunDir));
    gl.uniform3fv(p.u.uSunColor, sky.sunColor);
    gl.uniform1f(p.u.uCloudAmount, sky.clouds);
    gl.uniform3fv(p.u.uCloudLit, sky.cloudLit);
    gl.uniform3fv(p.u.uCloudShade, sky.cloudShade);
  };

  /* The light rig: the sun as a disc of jittered directions, a soft key, and
     a dome of sky directions each carrying the sky's own colour. */
  Studio.lightRig = function (opt) {
    var R = rng(opt.seed || 7);
    var lights = [];
    function basis(d) {
      d = norm3(d);
      var t = Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
      var u = norm3(cross(t, d));
      var v = cross(d, u);
      return [u, v, d];
    }
    function disc(d, radius, n, radiance, channel, extra) {
      var b = basis(d);
      for (var i = 0; i < n; i++) {
        // stratified over the disc (golden angle), uniform in area
        var rr = Math.sqrt((i + R()) / n) * radius;
        var th = i * 2.39996323 + R() * 0.5;
        var x = Math.cos(th) * rr, y = Math.sin(th) * rr;
        var dir = norm3([b[2][0] + b[0][0] * x + b[1][0] * y,
                         b[2][1] + b[0][1] * x + b[1][1] * y,
                         b[2][2] + b[0][2] * x + b[1][2] * y]);
        var L = { dir: dir, radiance: [radiance[0] / n, radiance[1] / n, radiance[2] / n],
                  channel: [channel[0] / n, channel[1] / n, channel[2] / n] };
        for (var k in extra) L[k] = extra[k];
        lights.push(L);
      }
    }
    disc(opt.sun.dir, opt.sun.spread, opt.sun.samples, opt.sun.radiance, [0, 1, 0],
         { far: true, wrap: opt.sun.wrap || 0 });
    disc(opt.key.dir, opt.key.spread, opt.key.samples, opt.key.radiance, [0, 0, 1],
         { far: !!opt.key.far, wrap: opt.key.wrap || 0,
           world: opt.key.world === undefined ? 1 : opt.key.world });
    if (opt.extra) {
      opt.extra.forEach(function (e) {
        disc(e.dir, e.spread, e.samples, e.radiance, [0, 0, 0], { far: !!e.far, wrap: e.wrap || 0 });
      });
    }
    // the sky dome: cosine-weighted directions over the upper hemisphere,
    // each worth the sky's radiance that way (pi * L / N with cosine sampling
    // and the cosine applied in the shader means weight = pi / N / cos ...);
    // simpler and stable: uniform hemisphere, weight 2*pi/N, cosine in shader
    var n = opt.sky.samples;
    var total = [0, 0, 0];
    for (var i = 0; i < n; i++) {
      var u1 = (i + R()) / n;
      var u2 = (i * 0.61803398875 + R() * 0.05) % 1;
      var y = u1 * 0.96 + 0.04;               // keep off the horizon a touch
      var rxz = Math.sqrt(1 - y * y);
      var th = u2 * Math.PI * 2;
      var dir = [Math.cos(th) * rxz, y, Math.sin(th) * rxz];
      var L = opt.sky.color(dir);
      var w = 2 * Math.PI / n * opt.sky.intensity;
      lights.push({ dir: dir, radiance: [L[0] * w, L[1] * w, L[2] * w],
                    channel: [1, 0, 0], far: !!opt.sky.far, taps: 1 });
      total[0] += L[0] * w; total[1] += L[1] * w; total[2] += L[2] * w;
    }
    return lights;
  };

  Studio.hexLinear = hexLinear;
  Studio.rng = rng;
  global.Studio = Studio;
})(window);
