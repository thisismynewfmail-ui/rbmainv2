/* A whole pocket world in one page: "Star Picnic".  The how-to
   (howto_readmes/pocket_worlds.txt) walks through it, and the workbench
   serves it at /play/example.  Drag to walk, gather stars before the clock
   runs out, keep the combo alive; the pet comes along, the sheep mind their
   own business, and there is something golden behind the big tree. */
(function () {
  'use strict';

  PK.game('example', {
    howto: [{ g: 'drag-free', text: 'Drag anywhere to walk' }, { g: 'tap', text: 'Tap to hop', sub: 'Stars in the air are worth more' }],

    create: function (ctx) {
      var g = ctx.g, ui = ctx.ui, map = ctx.map, rng = ctx.rng, R = 34;

      // ---- the place: light, ground, dressing -- baked once
      g.look(map.look);
      g.shadow.size = 44;
      var parts = [{ t: 'cyl', p: [0, -1, 0], s: [R * 2 + 6, 2, R * 2 + 6], c: map.ground, st: 1 },
                   { t: 'cyl', p: [0, -5, 0], s: [R * 2 - 4, 8, R * 2 - 4], c: PK.color.shade(map.ground, -0.45) }];
      map.build(parts, PK.rng(ctx.mapId));
      g.group(parts);
      ctx.fx.weather(map.weather);

      // ---- who is here
      var me = ctx.hero(), pet = ctx.pet(), vel = [0, 0], y = 0, vy = 0, combo = 0, comboT = 0, left = 60, stars = [], auto = null;
      var sheep = [1, 2, 3].map(function (i) { return { a: PK.animal('sheep', i), at: rng() * 6.28, r: 12 + i * 6 }; });
      var star = g.prefab([{ t: 'star', p: [0, 0, 0], s: [1.5, 1.5, 0.5], c: '#ffd23a', m: 'metal' }]);
      var gold = ctx.golden(map.golden);
      function drop() {
        var a = rng() * 6.28, r = Math.sqrt(rng()) * (R - 5);
        stars.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, y: rng.chance(0.3) ? 6 : 1.6, t: rng() * 6, k: 0 });
      }
      for (var i = 0; i < 9; i++) drop();

      // ---- the controls
      var stick = ctx.input.stick({});
      var coach = null;
      ctx.input.on('tap', function () { if (y <= 0.01) { vy = 17; me.to('jump'); me.squash(0.25); ctx.sound.play('jump'); } });

      return {
        start: function () { coach = ui.coach({ g: 'drag-free', text: 'Drag to walk' }); },

        update: function (dt) {
          left -= dt;
          var sx = auto ? auto[0] : stick.x, sy = auto ? auto[1] : stick.y, speed = 17;
          if (coach && (sx || sy)) { coach.done(); coach = null; }
          vel[0] = PK.approach(vel[0], -sx * speed, 12, dt);
          vel[1] = PK.approach(vel[1], -sy * speed, 12, dt);
          me.pos[0] += vel[0] * dt; me.pos[2] += vel[1] * dt;
          var d = Math.hypot(me.pos[0], me.pos[2]);
          if (d > R - 1) { me.pos[0] *= (R - 1) / d; me.pos[2] *= (R - 1) / d; }
          vy -= 46 * dt; y += vy * dt;
          if (y <= 0) { if (vy < -8) { me.to('land', 0); me.squash(-0.3); ctx.fx.dust(me.pos); } y = 0; vy = 0; }
          me.pos[1] = y;
          me.speed = Math.hypot(vel[0], vel[1]);
          if (me.speed > 1) me.yaw = PK.approachAngle(me.yaw, Math.atan2(vel[0], vel[1]), 14, dt);
          if (y === 0 && !(me.state === 'land' && me.t < 0.12)) me.to(me.speed > 11 ? 'run' : me.speed > 1 ? 'walk' : 'idle');
          me.update(dt);
          if (pet) { pet.follow(me.pos, me.yaw, dt); pet.pos[1] = 0; pet.update(dt); }
          sheep.forEach(function (s) { s.at += dt * 0.06; s.a.go([Math.cos(s.at) * s.r, 0, Math.sin(s.at) * s.r], dt, { graze: Math.sin(s.at * 9) > 0 ? 1 : 0 }); });

          comboT -= dt;
          if (comboT <= 0 && combo) { combo = 0; ctx.sound.play('combo_break'); }
          ui.combo(combo, comboT / 2.6);
          for (var i = stars.length - 1; i >= 0; i--) {
            var s = stars[i];
            s.t += dt; s.k = Math.min(1, s.k + dt * 4);
            if (Math.hypot(s.x - me.pos[0], s.z - me.pos[2]) < 2.6 && Math.abs(s.y - (y + 2.6)) < 3) {
              combo++; comboT = 2.6;
              var p = [s.x, s.y, s.z];
              ctx.add((s.y > 4 ? 25 : 10) * combo, p, { color: '#ffd95e', size: 20 + Math.min(16, combo) });
              ctx.fx.stars(p, '#ffd95e', 9); ctx.fx.ring(p, '#ffe9a0', 0.6, 3, 0.4);
              ctx.sound.play('coin', { step: combo }); PK.device.buzz(10);
              ctx.cam.zoomKick(0.4);
              stars.splice(i, 1); drop();
              if (combo % 10 === 0) { ui.call('x' + combo + '!', { color: '#ffd95e' }); ctx.fx.confetti(me.head(1), 20); me.play('cheer', 0.8); }
            }
          }
          gold.touch(me.chest());
          if (!ctx.demo) ui.timer(left);
          if (left <= 0) {
            me.to('cheer');
            ctx.finish({ lines: [['Best combo', 'x' + combo]], delay: 1 });
          }
          ctx.cam.fov = 50; ctx.cam.hfov = 38;
          ctx.cam.follow([me.pos[0] * 0.7, 24, me.pos[2] * 0.8 + 30], [me.pos[0] * 0.85, 1, me.pos[2] * 0.85], 5, dt);
        },

        draw: function (g) {
          me.draw(g);
          if (pet) pet.draw(g);
          sheep.forEach(function (s) { s.a.draw(g); });
          stars.forEach(function (s) { g.stamp(star, s.x, s.y + Math.sin(s.t * 3) * 0.25, s.z, { yaw: s.t * 2.4, s: PK.ease.outBack(s.k), glow: 0.35 }); });
          gold.draw(g);
        },

        // the demo behind the title, and the tests, play it like this
        auto: function () {
          var best = null, bd = 1e9;
          stars.forEach(function (s) { var d = Math.hypot(s.x - me.pos[0], s.z - me.pos[2]); if (d < bd) { bd = d; best = s; } });
          if (!best) { auto = [0, 0]; return; }
          auto = [-(best.x - me.pos[0]) / (bd || 1), -(best.z - me.pos[2]) / (bd || 1)];
          if (best.y > 4 && bd < 5 && y === 0) ctx.input.fake.tap();
        }
      };
    }
  });

  PK.map('example', 'meadow', {
    ground: '#5fb04a', weather: 'petals', golden: [-19, 0, -21], music: { style: 'folk', key: 'G', bpm: 104, seed: 3 },
    look: { sky: { top: '#3f97ea', horizon: '#d6effc', sun: [0.5, 0.75, 0.45], clouds: 0.7 }, fog: { near: 70, far: 220 } },
    build: function (parts, r) {
      function tree(x, z, k) {
        parts.push({ t: 'cyl', p: [x, 2 * k, z], s: [1.2 * k, 4 * k, 1.2 * k], c: '#7a4e2c' }, { t: 'sph', p: [x, 6 * k, z], s: [6 * k, 5.4 * k, 6 * k], c: '#3f9a42' },
                   { t: 'sph', p: [x + 1.6 * k, 5.2 * k, z + 1.2 * k], s: [3.6 * k, 3.2 * k, 3.6 * k], c: '#55b04f' });
      }
      tree(-18, -17, 1.6); tree(22, -14, 1.1); tree(16, 20, 0.9); tree(-24, 10, 1);
      for (var i = 0; i < 46; i++) { var a = r() * 6.28, d = 6 + r() * 26; parts.push({ t: 'sph', p: [Math.cos(a) * d, 0.25, Math.sin(a) * d], s: [0.6, 0.5, 0.6], c: r.pick(['#ff7aa8', '#fff', '#ffd23a']) }); }
    }
  });
  PK.map('example', 'dusk', {
    ground: '#4a5a9a', weather: 'fireflies', golden: [20, 0, -18], music: { style: 'lofi', key: 'A', bpm: 84, seed: 5 },
    look: { sky: { top: '#1c1f52', horizon: '#e88a6a', sun: [-0.6, 0.35, 0.5], clouds: 0.4, cloudTint: '#ffb79a', stars: 0.8, disc: { c: '#ffe0b0', size: 0.06 } }, sun: '#ffb48a', ambient: '#8a7ad0', fog: { near: 60, far: 200 } },
    build: function (parts, r) {
      for (var i = 0; i < 9; i++) {
        var a = i / 9 * 6.28, x = Math.cos(a) * 27, z = Math.sin(a) * 27, h = 4 + r() * 6;
        parts.push({ t: 'cyl', p: [x, h / 2, z], s: [2.2, h, 2.2], c: '#e9e0f5' }, { t: 'hemi', p: [x, h + 1, z], s: [7, 3.4, 7], c: r.pick(['#c84a8a', '#8a5ae0', '#3ab0c8']) }, { t: 'sph', p: [x + 1.6, h + 1.8, z + 1.4], s: [1, 0.7, 1], c: '#fff0c0', m: 'neon' });
      }
    }
  });
})();
