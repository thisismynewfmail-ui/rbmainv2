/* Penguin Station Zero (Prop Panic): its moving scenery, its twist's client
   half, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/penguins.py builds the place). */
(function (global) {
  'use strict';
  var NAME = 'Penguin Station Zero', ACCENT = '#d8402a', TAU = Math.PI * 2;

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_pg_honk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 260, dur: 0.18, gain: 0.07 * vol });
      this.later(200, function () { this.tone({ type: 'sawtooth', freq: 380, freqEnd: 240, dur: 0.24, gain: 0.07 * vol }); });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    Rigs.register('penguins_flag', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var h = spec.h || 14, f = Rigs.frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, h / 2, 0], [0.4, h, 0.4], '#8a96a2', { m: 'metal' });
          for (var i = 0; i < 5; i++) {
            pen.part(f, 'box', [0.7 + i * 1.1, h - 1.6 + Math.sin(t * 5 - i * 0.9) * 0.14 * i, Math.sin(t * 4 - i * 0.8) * 0.12 * i],
                     [1.1, 2.6, 0.1], i % 2 ? '#ffffff' : ACCENT);
          }
        }
      };
    });
  }

  // ================================================== the twist's client half
  if (global.PPTwists) {
    var flock = new global.PPTwists.Movers({ rate: 8 }), birds = {};      // id -> its looks (A) and its state (S)
    global.PPTwists.register('huddle', {
      reset: function () { flock.clear(); },
      snapshot: function (data) { if (data) flock.set(data.p); },
      messages: {
        huddle: function (msg) {
          this.play('pp_pg_honk', msg.p, 1);
          if (this.isMe(msg.id)) this.banner('HUDDLE!', 'The penguins have found you', 'bad', 2200);
        }
      },
      hud: function () {
        var mine = this.me();
        if (mine.still !== undefined) return '<b>MOVE!</b> The penguins have noticed you (' + mine.still + 's)';
        return this.amHider() ? 'keep still too long and the penguins gather round' : 'watch what the penguins huddle round';
      },
      reveal: 'The penguins are huddled round you!',
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), self = this, F = global.Fauna;
        pen.blocks = true;                                  // an animal is boxes, nothing round
        flock.step(dt).forEach(function (m) {
          if (!self.near(m.p, 160)) return;
          var b = birds[m.id] || (birds[m.id] = { A: F.bird('penguin', m.id), S: F.state(m.p, m.yaw, m.id) });
          F.place(b.A, b.S, m.p, time, 'stand', { yaw: m.yaw, peck: m.more[0] ? 0.4 : 0 });
          F.draw(pen, b.A, b.S, time, F.lod(pen, m.p));
        });
      }
    });
  }

  // ================================================= the arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_penguins', {
      name: NAME, tagline: 'Do not stand still. They will notice.', accent: ACCENT,
      cues: [[0.6, 'pp_pg_honk', 0.7], [2.4, 'pp_pg_honk', 0.8], [3.4, 'slam', 0.3]],
      shakes: [[3.4, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function (r) {
        var d = { snow: [] };
        for (var i = 0; i < 90; i++) d.snow.push({ x: r() * VW, y: r() * VH, v: K.between(r, 60, 160), s: K.between(r, 2, 6) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#5a9ad8'); sky.addColorStop(1, '#eaf6ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 640, VW, VH - 640);
        for (var i = 0; i < 9; i++) {
          var x = K.lerp(-900, 200, K.outCubic(seg(t, 0.2, 3.0))) + i * 150, hop = Math.abs(Math.sin(t * 7 + i)) * 14;
          ctx.fillStyle = '#20242c'; ctx.fillRect(x, 560 - hop, 70, 110);
          ctx.fillStyle = '#f6f8fa'; ctx.fillRect(x + 14, 584 - hop, 42, 80);
          ctx.fillStyle = '#f0a030'; ctx.fillRect(x + 58, 580 - hop, 26, 10);
        }
        ctx.fillStyle = 'rgba(255,255,255,0.9)';
        d.snow.forEach(function (s) { ctx.fillRect((s.x + t * 40) % VW, (s.y + t * s.v) % VH, s.s, s.s); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.2, 3.7), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 260); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = ACCENT; ctx.fillRect(-640, -size * 0.8, 1280, size * 1.6);
        ctx.fillStyle = '#ffffff'; ctx.fillText(name, 0, 4);
        ctx.restore();
      }
    });
  }

  // ======================================================= world page
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_penguins', {
      sky: { top: '#7ab8e8', horizon: '#eaf6ff', sun: [0.5, 0.6, 0.6], clouds: 0.4, tint: '#f4fbff' },
      camera: [[9, 6, 14], [0, 2.4, -2], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#eef6fb');
        k.box([-4, 5, -12], [24, 10, 8], ACCENT); k.box([-4, 10.6, -12], [26, 1.2, 10], '#ffffff');
        [[-3, 2, 0.4], [1, 0, -0.2], [4, 3, -0.8]].forEach(function (p) {
          k.attach(p[0], 0, p[1], p[2], [{ t: 'box', p: [0, 1.25, 0], s: [1.3, 1.9, 1.0], c: '#20242c' },
            { t: 'box', p: [0, 1.15, 0.32], s: [0.95, 1.5, 0.44], c: '#f6f8fa' }, { t: 'box', p: [0, 2.45, 0.05], s: [0.95, 0.75, 0.85], c: '#20242c' },
            { t: 'box', p: [0, 2.4, 0.6], s: [0.3, 0.2, 0.45], c: '#f0a030' }]);
        });
        k.attach(0.4, 0, 3.4, 0, [{ t: 'cyl', p: [0, 1.35, 0], s: [1.7, 2.7, 1.7], c: '#3a6ab0', m: 'metal' },
          { t: 'sph', p: [-0.35, 1.9, 0.85], s: [0.45, 0.45, 0.2], c: '#ffffff' }, { t: 'sph', p: [0.35, 1.9, 0.85], s: [0.45, 0.45, 0.2], c: '#ffffff' }]);
      }
    });
  }
})(window);
