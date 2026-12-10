/* Whodunit's twists that are more than the lights going out -- the client's
   half of each (the rules are in app/game/worlds/whodunit.py, ``_tw_<kind>_*``).

   Each registers with the plugin (whodunit.js):

     WdTwists.register(kind, function (api) { return {
       text: {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound},
       map(map), reset(), warn(msg), start(msg), end(msg), message(msg),
       snapshot(ax), step(dt, time) -> {dark, fog, fogColor, fogFar, ambient, veil, veilAlpha},
       draw(renderer, dt, time), nameTag(player), avatarParts(player, parts, self),
       disguised(player), moveScale(), jolt()
     }; });

   ``api`` is the plugin's: arena, client, extra(), centre(), local(p), play(name,
   at, vol), now(), rgb(hex), hash(n), esc(text), drawParts(...), playerPos(id),
   nameOf(id), inPlay(), eye(), role(), ax(), rigs(). */
(function (global) {
  'use strict';
  var WdTwists = global.WdTwists = global.WdTwists || {
    kinds: {},
    register: function (kind, factory) { this.kinds[kind] = factory; }
  };
  var GA = global.GameAudio;
  void WdTwists;
  void GA;
})(window);
