/* Plunder Bay -- the newer islands' twists, the Game View half
   (app/game/worlds/plunder_twists.py has the rules).

   Each twist registers itself with the plugin (plunder_bay.js) under its
   kind -- the island's extra.twist -- and gets the island's state through
   the plugin's ``api``:

     PBTwists.register(kind, {
       text:      {warn, warnSub, on, onSub, off, colour, chip}  its words
       npcKinds:  {code: 'name'}   its creatures as the snapshots number them
       map(api) / reset(api)       a new island / a new haul
       message(msg, api)           a 'tw_*' pbx message of its own
       blast(msg, api)             a ring of its own came down (true: drawn)
       draw(r, dt, time, api)      every frame
       drawNpc(r, n, id, time, t, api)  one of its creatures (true: drawn)
       downText(msg, api)          {title, sub, sound} when one is cut down
       afterStep(local, result, dt, api)  what it does to your own body
       moveScale(api)              how fast you can go through it
       prompt(api)                 what the prompt line says, if anything
       startShake                  shake the view when it starts
     });

   It draws with api.put(r, kind, x, y, z, rx, ry, rz, sx, sy, sz, colour,
   alpha, material, emissive) -- material 1 metal, 2 neon, 3 glass. */
(function (global) {
  'use strict';
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var GA = global.GameAudio;
  var TAU = Math.PI * 2;

  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  // (the twists are added below, island by island)
  void EXT; void GA; void TAU; void hash; void clamp; void lerp;
})(window);
