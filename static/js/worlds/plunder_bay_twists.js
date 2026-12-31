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
       leave(api)                  the server has moved on: put away anything
                                   of yours that outlives an island
     and, where an island wants them (undefined leaves things as they are):
       canUse(api)                 true: E here is for something of the
                                   island's own (Twist.use answers it)
       canFire(api) canJump(api) jumpScale(api) gravityScale(api)
                                   what your own body can do
       hud(out, api)               the objective panel, before it is drawn:
                                   out.title, out.sub, out.bars
       nameTag(player, api)        {sub, colour} over somebody's head
       drawLoot(r, kind, x, y, z, yaw, s, id, time, api)  a piece of
                                   treasure dressed for the place (true: drawn)
       avatarParts(player, parts, self, api)  somebody's body, changed
       hidden(player, api)         true: somebody is not drawn at all
       camera(api) thirdPerson(api)  the view: {eye, yaw, pitch}; your body in it
     });

   It draws with api.put(r, kind, x, y, z, rx, ry, rz, sx, sy, sz, colour,
   alpha, material, emissive) -- material 1 metal, 2 neon, 3 glass -- or,
   with PBTwists.pen(r, api), the way the rigs do (static/js/game/rigs.js):
   frames, the fauna, the mannequins.

   The islands built since the ones in here register theirs from their own
   script (static/js/worlds/plunder_bay/<island>.js), under the island's id. */
(function (global) {
  'use strict';
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var GA = global.GameAudio;
  var TAU = Math.PI * 2;

  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  /* Parts in a creature's own frame: (dx, dy, dz) from its feet, +z the way
     it faces, turned by ``yaw`` -- the same as the plugin's redcoats. */
  function framer(api, r, x, y, z, yaw, fade) {
    var c = Math.cos(yaw), s = Math.sin(yaw);
    return {
      at: function (dx, dy, dz) { return [x + dx * c + dz * s, y + dy, z - dx * s + dz * c]; },
      part: function (kind, dx, dy, dz, sx, sy, sz, colour, rx, ry, rz, mat, em) {
        var q = this.at(dx, dy, dz);
        api.put(r, kind, q[0], q[1], q[2], rx || 0, yaw + (ry || 0), rz || 0, sx, sy, sz, colour,
                fade === undefined ? 1 : fade, mat || 0, em || 0);
      }
    };
  }

  EXT.framer = framer;
  /* The rigs' own pen on the renderer a twist is handed, near and with the
     eye where it is: for creatures made of frames, animals and people. */
  EXT.pen = function (r, api) {
    var pen = new global.Rigs.Pen(r);
    pen.eye = api.eye();
    pen.near = true;
    return pen;
  };

  // ================================================================ the T-Rex
  /* Isla Rex: the Rex is a creature of the snapshots (code 3).  A blocky
     tyrant in olive and moss, stripes down its back, a cream belly: legs
     that stride and plant (the body rides on the planted one), a tail that
     sways, little arms that paw the air; head down and jaws wide before a
     bite.  The one it hunts has a red ring at their feet. */
  var REX = { back: '#4e6e34', flank: '#5f8240', stripe: '#3a5226', belly: '#c9b98a', tooth: '#f4efe0',
              claw: '#2e2e26', eye: '#ffd23a', mouth: '#a8343a' };

  function drawRex(api, r, n, id, time, t) {
    var fade = 1;
    if (n.state === 'down' || n.state === 'gone') {
      n.downAt = n.downAt || t;
      fade = Math.max(0, 1 - (t - n.downAt - 1.6) / 1.2);
      if (fade <= 0) return true;
    }
    var p = n.p, yaw = n.yaw || 0;
    // how fast it is going, and the stride
    var last = n.rexLast || p.slice(), dt = Math.max(1e-3, t - (n.rexT || t - 0.016));
    var speed = Math.hypot(p[0] - last[0], p[2] - last[2]) / dt;
    n.rexLast = p.slice(); n.rexT = t;
    n.rexSpeed = (n.rexSpeed || 0) + (Math.min(22, speed) - (n.rexSpeed || 0)) * Math.min(1, dt * 6);
    var going = n.rexSpeed;
    n.phase = (n.phase || 0) + dt * (0.6 + going * 0.32);
    var ph = n.phase;
    var down = n.state === 'down' || n.state === 'gone';
    var winding = n.state === 'wind';
    if (winding) { n.windAt = n.windAt || t; } else n.windAt = 0;
    var wk = winding ? Math.min(1, (t - n.windAt) / 0.8) : 0;
    var stride = Math.min(1, going / 12) * 0.62;
    var legA = [Math.sin(ph) * stride, Math.sin(ph + Math.PI) * stride];
    // the planted leg sets the hips' height
    var L1 = 4.6, L2 = 4.4, hipY = 0;
    var legs = legA.map(function (a) {
      var b = a + 0.55;
      var h = L1 * Math.cos(a) + L2 * Math.cos(b) + 0.9;
      hipY = Math.max(hipY, h);
      return { a: a, b: b };
    });
    var F = framer(api, r, p[0], p[1], p[2], yaw, fade);
    if (down) {
      // on its side, legs out, the tail flat; it fades away
      var D = framer(api, r, p[0], p[1], p[2], yaw, fade);
      D.part('box', 0, 2.8, 0, 6.0, 5.6, 11, REX.flank, 0, 0, Math.PI / 2);
      D.part('box', 2.6, 2.6, 0.6, 1.2, 5.0, 8.4, REX.belly, 0, 0, Math.PI / 2);
      D.part('box', -0.6, 2.4, 8.4, 4.2, 4.4, 7.2, REX.back, 0.2, 0, Math.PI / 2);
      D.part('box', 1.6, 1.0, 9.6, 3.6, 1.2, 6.0, REX.flank, 0.5, 0, Math.PI / 2);
      for (var dk = 0; dk < 5; dk++) D.part('box', -0.4, 2.0 - dk * 0.25, -6.5 - dk * 3.2, 4.2 - dk * 0.7, 3.8 - dk * 0.6, 3.6, dk % 2 ? REX.back : REX.flank, 0, 0, Math.PI / 2);
      D.part('box', 3.8, 3.2, -1.0, 4.4, 2.0, 2.4, REX.flank, 0, 0, 0.2);
      D.part('box', 6.6, 3.2, -0.4, 2.4, 1.6, 3.6, REX.claw);
      D.part('box', -0.2, 3.6, 10.4, 0.2, 0.6, 1.0, '#1a1a1a');
      return true;
    }
    var bob = Math.abs(Math.sin(ph)) * 0.35 * Math.min(1, going / 6);
    var hip = [0, hipY + bob, -1.0];
    // legs: thigh, shin, foot with three claws
    legs.forEach(function (lg, k) {
      var side = k ? 2.5 : -2.5;
      var kneeY = hip[1] - L1 * Math.cos(lg.a), kneeZ = hip[2] - L1 * Math.sin(lg.a);
      F.part('box', side, (hip[1] + kneeY) / 2, (hip[2] + kneeZ) / 2, 2.6, L1 + 0.6, 3.4, REX.flank, lg.a);
      var ankY = kneeY - L2 * Math.cos(lg.b), ankZ = kneeZ - L2 * Math.sin(lg.b);
      F.part('box', side, (kneeY + ankY) / 2, (kneeZ + ankZ) / 2, 1.7, L2 + 0.4, 1.9, REX.back, lg.b);
      var fy = Math.max(0.45, ankY - 0.2);
      F.part('box', side, fy, ankZ + 1.5, 2.6, 0.9, 4.2, REX.back);
      for (var c = -1; c <= 1; c++) F.part('cone', side + c * 0.8, fy, ankZ + 3.9, 0.5, 0.9, 0.5, REX.claw, Math.PI / 2);
      if (!n.planted) n.planted = [0, 0];
      var plantedNow = Math.sin(ph + (k ? Math.PI : 0)) < -0.2;
      if (plantedNow && !n.planted[k] && going > 3) {
        var fq = F.at(side, 0.2, ankZ + 1.5);
        stepFx(api, fq, going);
      }
      n.planted[k] = plantedNow;
    });
    // body, belly, stripes
    var tilt = -0.2 + (winding ? 0.15 * wk : 0) + Math.min(0.12, going * 0.006);
    var body = [0, hip[1] + 2.3, hip[2] + 1.6];
    F.part('box', body[0], body[1], body[2], 6.2, 6.0, 10.4, REX.flank, tilt);
    F.part('box', 0, body[1] - 2.3, body[2] + 0.8, 5.4, 2.4, 8.6, REX.belly, tilt);
    F.part('box', 0, body[1] + 3.05, body[2], 4.6, 0.3, 9.6, REX.back, tilt);
    for (var s = 0; s < 4; s++) F.part('box', 0, body[1] + 3.1, body[2] - 3.6 + s * 2.4, 6.3, 0.5, 0.7, REX.stripe, tilt);
    // the neck and the head: low and forward on the hunt, reared back with
    // the jaws wide before a bite, snapping shut
    var huntK = n.state === 'hunt' ? 1 : 0;
    var headPitch = -0.08 + Math.sin(ph * 2) * 0.05 + huntK * 0.12 - wk * 0.55;
    var snap = winding && wk >= 1 ? Math.min(1, (t - n.windAt - 0.8) / 0.12) : 0;
    var jaw = winding ? (wk < 1 ? wk * 0.95 : 0.95 * (1 - snap)) : 0.08 + 0.05 * Math.sin(time * 1.7 + id) + (n.roarUntil && t < n.roarUntil ? 0.7 : 0);
    if (n.roarUntil && t < n.roarUntil) headPitch -= 0.35;
    var neck = [0, body[1] + 2.2, body[2] + 5.4];
    F.part('box', 0, neck[1], neck[2], 4.4, 5.2, 4.4, REX.flank, -0.55 + headPitch * 0.5);
    var hp = headPitch, hc = Math.cos(hp), hs = Math.sin(hp);
    var pv = [0, neck[1] + 2.0, neck[2] + 1.6];
    function H(dy, dz) { return [pv[1] + dy * hc + dz * hs, pv[2] - dy * hs + dz * hc]; }
    var q = H(0.8, 3.2);
    F.part('box', 0, q[0], q[1], 4.8, 3.6, 6.8, REX.back, -hp);
    q = H(0.2, 6.6); F.part('box', 0, q[0], q[1], 4.0, 2.0, 3.2, REX.flank, -hp);
    q = H(2.5, 2.4); F.part('box', 0, q[0], q[1], 3.6, 0.5, 4.0, REX.stripe, -hp);
    [-1, 1].forEach(function (e) {
      q = H(1.6, 2.0); F.part('box', e * 2.45, q[0], q[1], 0.16, 0.8, 1.0, REX.eye, -hp, 0, 0, 2, 0.6);
      q = H(1.6, 2.2); F.part('box', e * 2.5, q[0], q[1], 0.12, 0.5, 0.35, '#1a1a1a', -hp);
      q = H(2.2, 2.0); F.part('box', e * 2.1, q[0], q[1], 1.0, 0.5, 1.6, REX.stripe, -hp);
      for (var tk = 0; tk < 4; tk++) { q = H(-0.95, 3.4 + tk * 1.1); F.part('cone', e * 1.7, q[0], q[1], 0.4, 0.8, 0.4, REX.tooth, -hp + Math.PI); }
    });
    // the lower jaw on its hinge
    var ja = hp + jaw;
    var hinge = H(-0.7, 0.9), jc = Math.cos(ja), js = Math.sin(ja);
    F.part('box', 0, hinge[0] - 0.5 * jc - 3.0 * js, hinge[1] + 0.5 * js - 3.0 * jc, 3.8, 1.2, 6.2, REX.flank, -ja);
    if (jaw > 0.2) {
      F.part('box', 0, hinge[0] - 0.1 * jc - 2.6 * js, hinge[1] + 0.1 * js - 2.6 * jc, 3.2, 0.3, 5.2, REX.mouth, -ja);
      for (var lt = 0; lt < 3; lt++) {
        F.part('cone', -1.5, hinge[0] + 0.3 * jc - (2.0 + lt * 1.3) * js, hinge[1] - 0.3 * js - (2.0 + lt * 1.3) * jc, 0.35, 0.7, 0.35, REX.tooth, -ja);
        F.part('cone', 1.5, hinge[0] + 0.3 * jc - (2.0 + lt * 1.3) * js, hinge[1] - 0.3 * js - (2.0 + lt * 1.3) * jc, 0.35, 0.7, 0.35, REX.tooth, -ja);
      }
    }
    // the little arms, pawing
    [-1, 1].forEach(function (e, k) {
      var paw = Math.sin(time * 5 + k * 2) * 0.3 + (winding ? -0.6 : 0);
      F.part('box', e * 2.9, body[1] - 0.2, body[2] + 4.4, 0.8, 2.2, 0.8, REX.flank, 0.7 + paw);
      F.part('box', e * 2.9, body[1] - 1.4, body[2] + 5.6, 0.6, 1.6, 0.6, REX.flank, 1.4 + paw);
      F.part('cone', e * 2.9, body[1] - 1.9, body[2] + 6.5, 0.4, 0.6, 0.4, REX.claw, 2.0);
    });
    // the tail: six segments swinging, a little up at the tip
    var tx = 0, ty = hip[1] + 2.0, tz = hip[2] - 4.4, ang = 0;
    for (var k = 0; k < 6; k++) {
      ang += Math.sin(time * 1.9 - k * 0.55 + id) * (0.06 + k * 0.035) + (going > 8 ? Math.sin(ph) * 0.03 : 0);
      var len = 3.4 - k * 0.22, w = 4.6 - k * 0.65, h = 4.2 - k * 0.55;
      var nx = tx - Math.sin(ang) * len * 0.5, nz = tz - Math.cos(ang) * len * 0.5;
      ty += -0.25 + k * 0.08;
      F.part('box', nx, ty, nz, w, h, len + 0.3, k % 2 ? REX.back : REX.flank, -0.06 + k * 0.04, ang);
      F.part('box', nx, ty + h / 2, nz, w * 0.6, 0.3, len * 0.6, REX.stripe, -0.06 + k * 0.04, ang);
      tx = nx - Math.sin(ang) * len * 0.5; tz = nz - Math.cos(ang) * len * 0.5;
    }
    // hit: a flash of red over it
    if (n.hp !== undefined) {
      if (n.lastHp !== undefined && n.hp < n.lastHp - 0.001) n.hurtAt = t;
      n.lastHp = n.hp;
      if (n.hurtAt && t - n.hurtAt < 0.15) {
        api.put(r, 'sph', p[0], p[1] + 9, p[2], 0, 0, 0, 12, 16, 16, '#ff4a3a', 0.25, 2, 1);
      }
      if (n.hp < 1) api.hpBar(r, [p[0], p[1] + 18.5, p[2]], n.hp, '#9ad04a');
    }
    return true;
  }

  function stepFx(api, at, going) {
    var parts = api.particles();
    if (parts) {
      for (var i = 0; i < 5; i++) {
        parts.spawn({ p: [at[0] + (Math.random() - 0.5) * 2, at[1] + 0.3, at[2] + (Math.random() - 0.5) * 2],
          v: [(Math.random() - 0.5) * 6, 2 + Math.random() * 3, (Math.random() - 0.5) * 6], life: 0.8, size: 1.4, grow: 1.2,
          gravity: -4, spin: 1, blend: 'normal', shape: 'smoke', colors: ['#a88a60', '#8a7050', '#c8b088'] });
      }
    }
    var me = api.myPos(), d = Math.hypot(me[0] - at[0], me[2] - at[2]);
    if (d < 70) {
      api.playAt('pb_rex_step', at, 0.7);
      if (d < 45) api.shake(0.35 * (1 - d / 45), 0.22);
    }
  }

  EXT.register('rex', {
    text: { warn: 'THE GROUND IS SHAKING', warnSub: 'Something huge is waking up behind the falls...',
            on: 'THE T-REX!', onSub: 'It hunts whoever carries the treasure -- run, toss it, or bring it down',
            off: 'The Rex lumbers back into its lair', colour: '#9ad04a', chip: 'T-REX' },
    npcKinds: { 3: 'trex' },
    startShake: true,
    reset: function () { this.hunted = 0; this.beat = 0; },
    message: function (msg, api) {
      var t = api.now(), npcs = api.npcs(), n = npcs[msg.id];
      if (msg.k === 'tw_rex') {
        if (msg.s === 'out' && !msg.quiet) {
          api.client.audio.play('pb_rex_roar', { volume: 0.9 });
          api.shake(0.7, 1.4);
        } else if (msg.s === 'lock') {
          if (msg.at === api.client.myId) {
            api.banner('THE T-REX HAS YOUR SCENT!', 'Toss it to a crewmate, break its line of sight -- or climb', 'bad', 2600);
            api.flash('rgba(200,40,20,0.35)', 300);
            api.client.audio.play('pb_rex_heart', { volume: 0.8 });
          }
        } else if (msg.s === 'roar') {
          if (n) {
            n.roarUntil = t + 1.4;
            api.playAt('pb_rex_roar', n.p, 1);
            var me = api.myPos(), d = Math.hypot(me[0] - n.p[0], me[2] - n.p[2]);
            if (d < 60) api.shake(0.5 * (1 - d / 60), 0.9);
          }
        } else if (msg.s === 'down') {
          api.toast('The T-Rex is down -- it coughed up its hoard!', 'good');
        } else if (msg.s === 'home') {
          api.toast('The Rex lumbers back into its lair');
        }
      } else if (msg.k === 'tw_bite') {
        api.ring({ at: msg.at, r: msg.r || 5.5, until: t + (msg['in'] || 0.8), kind: 'bite', colour: '#ff5a3a' });
        if (n) api.playAt('pb_rex_growl', n.p, 0.8);
      }
    },
    blast: function (msg, api) {
      if (msg.w !== 'bite') return false;
      var p = msg.p, parts = api.particles();
      api.playAt('pb_rex_chomp', p, 1);
      var me = api.myPos(), d = Math.hypot(me[0] - p[0], me[2] - p[2]);
      if (d < 40) api.shake(0.8 * (1 - d / 40), 0.4);
      if (parts) {
        parts.burst('explosion', [p[0], p[1] + 1, p[2]], { radius: 3 });
        for (var i = 0; i < 18; i++) {
          parts.spawn({ p: [p[0], p[1] + 1, p[2]], v: [(Math.random() - 0.5) * 16, 6 + Math.random() * 10, (Math.random() - 0.5) * 16],
            life: 0.9, size: 0.6, grow: -0.3, gravity: -40, spin: 4, blend: 'normal', shape: 'spark',
            colors: ['#8a6a3a', '#5a8a3a', '#c8b088'] });
        }
      }
      return true;
    },
    drawNpc: function (r, n, id, time, t, api) {
      if (n.kind !== 'trex') return false;
      return drawRex(api, r, n, id, time, t);
    },
    downText: function (msg) {
      if (msg.kind !== 'trex') return null;
      return { title: 'YOU BROUGHT DOWN THE T-REX!', sub: 'It coughed up its hoard -- grab it!', sound: 'pb_rex_roar' };
    },
    draw: function (r, dt, time, api) {
      var tw = (api.ax() || {}).tw || {};
      var target = tw.t || 0;
      if (!target) return;
      var pos = api.playerPos(target);
      if (!pos) return;
      var t = api.now(), pulse = 0.5 + 0.5 * Math.sin(t * 9);
      api.put(r, 'torus', pos[0], pos[1] + 0.3, pos[2], 0, t * 2, 0, 6.5, 0.9, 6.5, '#ff3a2a', 0.5 + 0.4 * pulse, 2, 1);
      if (target === api.client.myId) {
        if (t - (this.beat || 0) > 1.1) {
          this.beat = t;
          api.client.audio.play('pb_rex_heart', { volume: 0.55 });
        }
      } else if (r.queueTag) {
        r.queueTag('pb_rex_hunt', 'HUNTED', '#ff5a3a', 'the T-Rex is on them', [pos[0], pos[1] + 9.5, pos[2]], 1.0);
      }
    },
    prompt: function (api) {
      var tw = (api.ax() || {}).tw || {};
      if (tw.t && tw.t === api.client.myId) return 'THE T-REX IS AFTER YOU -- R tosses it to a crewmate; get up high where it cannot bite';
      return '';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_rex', function (vol) {
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 52, dur: 2.2, gain: 0.16 * vol });
      this.tone({ type: 'square', freq: 90, freqEnd: 40, dur: 2.0, gain: 0.06 * vol });
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 160, dur: 2.4, gain: 0.5 * vol });
      this.later(200, function () { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 180, dur: 1.8, gain: 0.3 * vol }); });
    });
    GA.register('pb_rex_roar', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 60, dur: 1.5, gain: 0.14 * vol });
      this.tone({ type: 'sawtooth', freq: 157, freqEnd: 63, dur: 1.4, gain: 0.08 * vol });
      this.noise({ filter: 'bandpass', freq: 600, freqEnd: 220, dur: 1.5, gain: 0.4 * vol });
    });
    GA.register('pb_rex_growl', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 58, dur: 0.7, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 300, dur: 0.7, gain: 0.3 * vol });
    });
    GA.register('pb_rex_step', function (vol) {
      this.tone({ type: 'sine', freq: 55, freqEnd: 30, dur: 0.35, gain: 0.5 * vol });
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 60, dur: 0.3, gain: 0.35 * vol });
    });
    GA.register('pb_rex_chomp', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, freqEnd: 600, dur: 0.12, gain: 0.5 * vol });
      this.tone({ type: 'square', freq: 220, freqEnd: 80, dur: 0.15, gain: 0.12 * vol });
      this.later(60, function () { this.noise({ filter: 'lowpass', freq: 700, dur: 0.3, gain: 0.4 * vol }); });
    });
    GA.register('pb_rex_heart', function (vol) {
      [0, 180].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: i ? 52 : 60, freqEnd: 38, dur: 0.16, gain: 0.45 * vol }); });
      }, this);
    });
  }

  // ============================================================ the crab tide
  /* Crab Cay: the band of crabs sweeping south.  The server sends where its
     front is (snapshots, tw.z) and how fast it goes; this draws crabs on
     every bit of low ground in the band near the eye -- a red carpet far
     off, bodies nearer, claws and legs close up -- each scuttling on the
     spot, and slows your own body while your feet are down among them. */
  var CRAB = { red: '#d8301e', dark: '#a81e12', claw: '#ff5a2a', leg: '#b8281a' };

  function drawCrab(api, r, x, y, z, yaw, s, time, k, lod) {
    if (lod === 0) {
      api.put(r, 'box', x, y + 0.12, z, 0, yaw, 0, 2.6, 0.24, 2.6, k % 3 ? CRAB.red : CRAB.dark);
      return;
    }
    var c = Math.cos(yaw), sn = Math.sin(yaw);
    function at(dx, dz) { return [x + dx * c + dz * sn, z - dx * sn + dz * c]; }
    api.put(r, 'box', x, y + 0.4 * s, z, 0, yaw, 0, 1.3 * s, 0.55 * s, 1.0 * s, k % 4 ? CRAB.red : CRAB.dark);
    if (lod < 2) return;
    var snap = Math.max(0, Math.sin(time * 6 + k)) * 0.5;
    [-1, 1].forEach(function (e) {
      var q = at(e * 0.75 * s, 0.75 * s);
      api.put(r, 'box', q[0], y + (0.6 + snap * 0.3) * s, q[1], -0.4 - snap, yaw, 0, 0.45 * s, 0.4 * s, 0.6 * s, CRAB.claw);
      for (var l = 0; l < 2; l++) {
        q = at(e * 0.85 * s, (-0.25 + l * 0.4) * s);
        api.put(r, 'box', q[0], y + 0.18 * s, q[1], 0, yaw, e * (0.6 + Math.sin(time * 20 + k + l) * 0.25), 0.7 * s, 0.1 * s, 0.12 * s, CRAB.leg);
      }
    });
    var eye = at(0, 0.45 * s);
    api.put(r, 'box', eye[0], y + 0.8 * s, eye[1], 0, yaw, 0, 0.5 * s, 0.22 * s, 0.12 * s, '#1a1a1a');
  }

  EXT.register('crabs', {
    text: { warn: 'THE GROUND IS CLICKING', warnSub: 'Something red is pouring off the plateau...',
            on: 'THE CRAB TIDE!', onSub: 'Get up off the ground -- they nip, they snatch, and they carry your gold out to sea',
            off: 'The last of the crabs have reached the sea', colour: '#ff5a3a', chip: 'CRAB TIDE' },
    startShake: true,
    map: function () { this.cells = {}; },
    reset: function () { this.band = null; this.lastAx = null; this.click = 0; this.cells = this.cells || {}; },
    message: function (msg, api) {
      if (msg.k !== 'tw_crabs') return;
      var me = api.client.myId;
      if (msg.s === 'go') {
        this.band = { z: msg.z, v: msg.v, d: msg.d, x0: msg.x[0], x1: msg.x[1], top: msg.top, t0: api.now() };
        api.shake(0.3, 1.0);
      } else if (msg.s === 'snatch') {
        var pos = api.playerPos(msg.id);
        if (pos) api.playAt('pb_crab_snatch', pos, 0.9);
        if (msg.id === me) {
          api.banner('THE CRABS TOOK IT!', 'It is riding off on their backs -- grab it before it reaches the sea', 'bad', 2400);
        }
      }
    },
    front: function (api) {
      var b = this.band;
      if (!b) return null;
      var ax = api.ax();
      if (ax && ax !== this.lastAx) {
        this.lastAx = ax;
        if (ax.tw && ax.tw.z !== undefined) { b.z = ax.tw.z; b.t0 = api.now(); }
      }
      return b.z + b.v * (api.now() - b.t0);
    },
    ground: function (api, x, z) {
      var key = Math.round(x / 3.2) + ',' + Math.round(z / 3.2), c = this.cells[key];
      if (c === undefined) {
        var ph = api.physics();
        c = this.cells[key] = ph && ph.rayDistance ? 40 - ph.rayDistance([x, 40, z], [0, -1, 0], 90) : 0;
      }
      return c;
    },
    inBand: function (api, pos) {
      var b = this.band;
      if (!b || !api.twist().on) return false;
      var f = this.front(api);
      return pos[0] >= b.x0 && pos[0] <= b.x1 && pos[2] <= f && pos[2] >= f - b.d && pos[1] <= b.top;
    },
    draw: function (r, dt, time, api) {
      var b = this.band;
      if (!b || !api.twist().on) return;
      var front = this.front(api), back = front - b.d, eye = api.eye(), cell = 3.2, w = api.waterLevel();
      var zs = Math.ceil(back / cell), ze = Math.floor(front / cell);
      var xs = Math.ceil(Math.max(b.x0, eye[0] - 120) / cell), xe = Math.floor(Math.min(b.x1, eye[0] + 120) / cell);
      for (var iz = zs; iz <= ze; iz++) {
        for (var ix = xs; ix <= xe; ix++) {
          var cx = ix * cell + (hash(ix * 7.1 + iz * 3.3) - 0.5) * cell * 0.8;
          var cz = iz * cell + (hash(ix * 1.9 + iz * 5.7) - 0.5) * cell * 0.8;
          var d = Math.hypot(cx - eye[0], cz - eye[2]);
          if (d > 120) continue;
          var gy = this.ground(api, cx, cz);
          if (gy > b.top + 0.05 || gy < w - 0.3) continue;
          var k = ix * 13 + iz * 7;
          var lod = d < 28 ? 2 : (d < 64 ? 1 : 0);
          var yaw = hash(k) * TAU + Math.sin(time * 3 + ix) * 0.3;
          var jx = Math.sin(time * 9 + ix * 1.3) * 0.4, jz = Math.cos(time * 7 + iz * 1.1) * 0.3 + (hash(k + 2) - 0.5);
          drawCrab(api, r, cx + jx, gy, cz + jz, yaw, 1.0, time, k, lod);
          if (lod === 2 && hash(k + 9) < 0.5) drawCrab(api, r, cx - jx + 1.2, gy, cz + jz - 1.0, yaw + 1.7, 0.85, time, k + 1, lod);
        }
      }
      // the front: a froth of crabs climbing over each other, clicking
      var me = api.myPos(), gap = Math.abs(me[2] - front);
      if (gap < 50 && me[0] >= b.x0 - 10 && me[0] <= b.x1 + 10) {
        var t = api.now();
        if (t - (this.click || 0) > 0.35) {
          this.click = t;
          api.client.audio.play('pb_crab_click', { volume: Math.max(0.1, 1 - gap / 50) * 0.7 });
        }
      }
    },
    moveScale: function (api) {
      return this.inBand(api, api.myPos()) ? 0.55 : 1;
    },
    prompt: function (api) {
      if (this.inBand(api, api.myPos())) return 'THE CRABS ARE NIPPING -- get up off the ground (a rock, a porch, a boardwalk)';
      return '';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_crabs', function (vol) {
      for (var i = 0; i < 26; i++) {
        (function (k) {
          this.later(k * 55 + (k * 37) % 30, function () {
            this.noise({ filter: 'bandpass', freq: 2200 + (k % 5) * 400, dur: 0.03, gain: (0.05 + k * 0.006) * vol });
          });
        }).call(this, i);
      }
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 1800, dur: 1.8, gain: 0.18 * vol });
    });
    GA.register('pb_crab_click', function (vol) {
      for (var i = 0; i < 7; i++) {
        this.later(i * 45 + (i * 29) % 20, function () {
          this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 3200, dur: 0.025, gain: 0.08 * vol });
        });
      }
    });
    GA.register('pb_crab_snatch', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, dur: 0.06, gain: 0.25 * vol });
      this.later(80, function () { this.tone({ type: 'square', freq: 520, freqEnd: 300, dur: 0.18, gain: 0.06 * vol }); });
    });
  }

  // ============================================================== the monkeys
  /* Monkey King's Temple: the troop are creatures of the snapshots (code
     4).  Each is a little brown monkey -- tan face and belly, a long tail
     curling -- scampering on all fours, or upright with what it stole held
     over its head (tw.mk: who holds what), the idol still shining. */
  var MKINDS = ['pouch', 'bar', 'gem', 'chest', 'idol'];

  function drawMonkey(api, r, n, id, time, t, held) {
    var fade = n.state === 'gone' ? Math.max(0, 1 - (t - (n.goneAt = n.goneAt || t)) / 0.5) : 1;
    if (fade <= 0) return;
    var p = n.p, yaw = n.yaw || 0;
    var last = n.mLast || p.slice(), dt = Math.max(1e-3, t - (n.mT || t - 0.016));
    var sp = Math.hypot(p[0] - last[0], p[2] - last[2]) / dt;
    n.mLast = p.slice(); n.mT = t;
    n.mSpeed = (n.mSpeed || 0) + (Math.min(30, sp) - (n.mSpeed || 0)) * Math.min(1, dt * 8);
    n.gait = (n.gait || 0) + dt * (4 + n.mSpeed * 0.7);
    var run = Math.min(1, n.mSpeed / 10), g = n.gait;
    var F = framer(api, r, p[0], p[1], p[2], yaw, fade);
    var fur = '#7a5a3a', dark = '#5a3e26', tan = '#d8b888';
    var upright = !!held;
    var bound = run * Math.abs(Math.sin(g)) * 0.6;
    if (upright) {
      // on its hind legs, the loot held up over its head
      F.part('box', -0.35, 0.7 + bound, 0, 0.45, 1.4, 0.5, dark, Math.sin(g) * 0.7 * run);
      F.part('box', 0.35, 0.7 + bound, 0, 0.45, 1.4, 0.5, dark, -Math.sin(g) * 0.7 * run);
      F.part('box', 0, 2.0 + bound, 0, 1.2, 1.4, 0.9, fur);
      F.part('box', 0, 1.9 + bound, 0.46, 0.8, 1.0, 0.06, tan);
      F.part('box', -0.75, 3.0 + bound, 0, 0.35, 1.4, 0.35, fur, 0, 0, 0.3);
      F.part('box', 0.75, 3.0 + bound, 0, 0.35, 1.4, 0.35, fur, 0, 0, -0.3);
      var hq = F.at(0, 3.0 + bound, 0.1);
      F.part('box', 0, 3.1 + bound, 0.1, 0.9, 0.9, 0.85, fur);
      F.part('box', 0, 3.0 + bound, 0.56, 0.6, 0.5, 0.1, tan);
      api.drawLoot(r, MKINDS[held] || 'pouch', hq[0], hq[1] + 1.2, hq[2], time * 2, held >= 3 ? 0.7 : 0.6, id, time);
      if (held === 4) api.put(r, 'cyl', p[0], p[1] + 46, p[2], 0, 0, 0, 2.2, 80, 2.2, '#ffcf30', 0.2, 2, 1);
    } else {
      // on all fours, bounding
      F.part('box', 0, 1.3 + bound, 0, 1.0, 0.9, 1.7, fur, -0.15 + Math.sin(g) * 0.1 * run);
      F.part('box', 0, 1.05 + bound, 0.1, 0.7, 0.3, 1.2, tan);
      [[-0.4, 0.6], [0.4, 0.6], [-0.4, -0.6], [0.4, -0.6]].forEach(function (l, k) {
        var sw = Math.sin(g + (k < 2 ? 0 : Math.PI) + (k % 2) * 0.4) * 0.9 * run;
        F.part('box', l[0], 0.55 + bound * 0.5, l[1], 0.32, 1.1, 0.32, dark, sw);
      });
      F.part('box', 0, 1.8 + bound, 1.0, 0.85, 0.85, 0.8, fur);
      F.part('box', 0, 1.7 + bound, 1.42, 0.55, 0.45, 0.1, tan);
      F.part('box', -0.5, 1.95 + bound, 1.0, 0.2, 0.35, 0.3, tan);
      F.part('box', 0.5, 1.95 + bound, 1.0, 0.2, 0.35, 0.3, tan);
      F.part('box', -0.18, 1.95 + bound, 1.43, 0.12, 0.12, 0.05, '#1a1a1a');
      F.part('box', 0.18, 1.95 + bound, 1.43, 0.12, 0.12, 0.05, '#1a1a1a');
    }
    // the tail, curling
    var tx = 0, ty = upright ? 1.4 : 1.5, tz = upright ? -0.5 : -0.9;
    for (var k = 0; k < 5; k++) {
      var curl = Math.sin(time * 3 + id + k * 0.6) * 0.25;
      ty += 0.32 + k * 0.05;
      tz -= 0.3 - k * 0.07;
      tx += curl * 0.3;
      F.part('box', tx, ty, tz, 0.2, 0.42, 0.2, fur, 0.6 - k * 0.3);
    }
  }

  EXT.register('monkeys', {
    text: { warn: 'THE MONKEYS ARE CHATTERING', warnSub: 'Something is stirring in the temple...',
            on: 'THE MONKEYS!', onSub: 'They snatch your treasure and run it up to their hiding places -- hit one and it drops it',
            off: 'The troop scampers back into the temple', colour: '#e8b830', chip: 'MONKEYS' },
    npcKinds: { 4: 'monkey' },
    message: function (msg, api) {
      if (msg.k !== 'tw_monkeys') return;
      var me = api.client.myId, n = api.npcs()[msg.id];
      if (msg.s === 'out') {
        if (!msg.quiet) { api.client.audio.play('pb_monkey_chatter', { volume: 0.9 }); api.shake(0.2, 0.6); }
      } else if (msg.s === 'grab') {
        if (n) api.playAt('pb_monkey_screech', n.p, 1);
        if (msg.by === me) {
          api.banner('A MONKEY SNATCHED IT!', 'Hit it -- anything will do -- and it drops it', 'bad', 2400);
        }
      } else if (msg.s === 'hoard') {
        var what = { pouch: 'a pouch of doubloons', bar: 'a gold bar', gem: 'a jewel', chest: 'a chest', idol: 'THE IDOL' }[msg.kind] || 'treasure';
        api.toast('A monkey stashed ' + what + (msg.name ? ' -- ' + api.esc(msg.name) : ''));
      } else if (msg.s === 'hit') {
        if (n) api.playAt('pb_monkey_yelp', n.p, 0.9);
        if (msg.by === me && msg.had) api.banner('IT DROPPED IT!', 'Catch it before somebody else does', 'good', 1800);
      } else if (msg.s === 'home') {
        api.toast('The troop scampers back into the temple');
      }
    },
    drawNpc: function (r, n, id, time, t, api) {
      if (n.kind !== 'monkey') return false;
      var held = null, mk = ((api.ax() || {}).tw || {}).mk || [];
      for (var i = 0; i < mk.length; i++) if (mk[i][0] === id) held = mk[i][1];
      drawMonkey(api, r, n, id, time, t, held);
      return true;
    }
  });

  if (GA && GA.register) {
    var ooh = function (vol, at, f) {
      this.later(at, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 1.5, dur: 0.12, gain: 0.07 * vol }); });
    };
    GA.register('pb_twist_monkeys', function (vol) {
      for (var i = 0; i < 14; i++) ooh.call(this, vol, i * 95 + (i * 31) % 40, 520 + (i % 4) * 120);
      this.noise({ filter: 'bandpass', freq: 1400, dur: 1.4, gain: 0.08 * vol });
    });
    GA.register('pb_monkey_chatter', function (vol) {
      for (var i = 0; i < 8; i++) ooh.call(this, vol, i * 90, 600 + (i % 3) * 160);
    });
    GA.register('pb_monkey_screech', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 1900, dur: 0.25, gain: 0.05 * vol });
      this.later(200, function () { this.tone({ type: 'sawtooth', freq: 1600, freqEnd: 1100, dur: 0.2, gain: 0.04 * vol }); });
    });
    GA.register('pb_monkey_yelp', function (vol) {
      this.tone({ type: 'square', freq: 900, freqEnd: 1500, dur: 0.12, gain: 0.05 * vol });
    });
  }

  // =============================================================== the sirens
  /* Siren's Reef: the sirens are creatures of the snapshots (code 5), and
     the island draws each one on her rock (sirenreef.js, rig
     'sirenreef_siren') from what this hands it in ``PBSirens``: siren id ->
     {p, state, since, yaw}.  This draws the song itself: notes streaming
     from each singing siren to whoever she has a hold on (tw.ch: [who,
     charm in twentieths, which siren, the drag's direction]) -- and what
     the charm does to your own body: the drag (through the physics, so it
     never walks you through rock), heavy feet when she has you all the way,
     and a rose haze closing in at the edges of your sight. */
  var SIRENS = global.PBSirens = global.PBSirens || {};
  var SONG = ['#ff8ad8', '#c88aff', '#ffd27a', '#8ae8ff'];

  function songOf(api, id) {
    var ch = ((api.ax() || {}).tw || {}).ch || [];
    for (var i = 0; i < ch.length; i++) if (ch[i][0] === id) return ch[i];
    return null;
  }

  function sirenDrag(c) {
    if (c >= 0.99) return 15;
    if (c <= 0.3) return 0;
    return 9 * Math.pow((c - 0.3) / 0.7, 1.3);
  }

  var haze = null;
  function hazeNode() {
    if (haze || !global.document || !global.document.body) return haze;
    haze = global.document.createElement('div');
    haze.style.cssText = 'position:fixed;left:0;top:0;right:0;bottom:0;pointer-events:none;z-index:4;opacity:0;' +
      'transition:opacity 0.25s linear;background:radial-gradient(ellipse at center, rgba(255,160,220,0) 38%, ' +
      'rgba(255,120,200,0.35) 70%, rgba(150,60,170,0.75) 100%);';
    global.document.body.appendChild(haze);
    return haze;
  }
  function setHaze(k) {
    var node = k > 0.01 ? hazeNode() : haze;
    if (node) node.style.opacity = String(Math.max(0, Math.min(1, k)).toFixed(3));
  }

  /* A note of the song: a head, a stem and (for some) a flag. */
  function note(api, r, x, y, z, s, colour, a, k) {
    api.put(r, 'sph', x, y, z, 0, 0, 0.4, 0.62 * s, 0.46 * s, 0.4 * s, colour, a, 2, 1);
    api.put(r, 'box', x + 0.28 * s, y + 0.75 * s, z, 0, 0, 0, 0.1 * s, 1.5 * s, 0.1 * s, colour, a, 2, 1);
    if (k % 2) api.put(r, 'box', x + 0.5 * s, y + 1.3 * s, z, 0, 0, -0.6, 0.12 * s, 0.6 * s, 0.1 * s, colour, a, 2, 1);
  }

  EXT.register('sirens', {
    text: { warn: 'A SONG ON THE WIND', warnSub: 'The sirens are stirring on their rocks...',
            on: 'THE SIRENS ARE SINGING!', onSub: 'Put rock between you and them -- or strike them silent',
            off: 'The sirens fall silent', colour: '#ff8ad8', chip: 'SIRENS' },
    npcKinds: { 5: 'siren' },
    reset: function () {
      Object.keys(SIRENS).forEach(function (k) { delete SIRENS[k]; });
      this.sungAt = 0;
      this.mine = 0;
      setHaze(0);
    },
    message: function (msg, api) {
      if (msg.k !== 'tw_sirens') return;
      var me = api.client.myId, n = api.npcs()[msg.id];
      var parts = api.particles();
      if (msg.s === 'sing') {
        if (!msg.quiet) api.client.audio.play('pb_siren_song', { volume: 0.8 });
      } else if (msg.s === 'spell') {
        if (msg.who === me) {
          api.banner('SHE HAS YOU!', 'You are walking to her -- strike her silent, or get rock between you', 'bad', 2600);
          api.flash('rgba(255,120,210,0.35)', 400);
        } else if (api.teamOf(msg.who) === api.myTeam()) {
          api.toast(api.esc(api.nameOf(msg.who)) + ' is walking into the sea -- strike the siren!', 'bad');
        }
      } else if (msg.s === 'free') {
        if (msg.who === me) api.toast('The spell breaks', 'good');
      } else if (msg.s === 'take') {
        if (n) {
          api.playAt('pb_siren_take', n.p, 1);
          if (parts) parts.burst('dust', [n.p[0], api.waterLevel() + 0.2, n.p[2]], { radius: 4 });
        }
        if (msg.who !== me) api.toast(api.esc(api.nameOf(msg.who)) + ' was taken under by the sirens');
      } else if (msg.s === 'dive') {
        if (n) {
          api.playAt('pb_siren_shriek', n.p, 1);
          if (parts) {
            parts.burst('dust', [n.p[0], api.waterLevel() + 0.3, n.p[2]], { radius: 3 });
            for (var i = 0; i < 16; i++) {
              parts.spawn({ p: [n.p[0], api.waterLevel() + 0.4, n.p[2]], v: [(Math.random() - 0.5) * 10, 6 + Math.random() * 9, (Math.random() - 0.5) * 10],
                life: 0.9, size: 0.7, grow: -0.4, gravity: -30, blend: 'normal', shape: 'spark',
                colors: ['#ffffff', '#cfefff', '#9ad8e8'] });
            }
          }
        }
        if (msg.by === me) {
          api.banner('SHE DIVES!', msg.pearl ? '...and throws up a pearl -- grab it' : 'Silent, for a while', 'good', 2000);
        }
      } else if (msg.s === 'flinch') {
        // struck, not yet silenced: her song falters, she shrieks
        if (n) api.playAt('pb_siren_shriek', n.p, 0.35);
        if (SIRENS[msg.id]) SIRENS[msg.id].flinch = global.Rigs && global.Rigs.clock ? global.Rigs.clock() : Date.now() / 1000;
        if (msg.by === me && msg.left !== undefined && msg.left < 0.5) api.toast('She is faltering -- hit her again!', 'good');
      } else if (msg.s === 'up') {
        if (n) api.playAt('pb_siren_surface', n.p, 0.8);
      } else if (msg.s === 'end') {
        setHaze(0);
      }
    },
    drawNpc: function (r, n, id, time, t, api) {
      if (n.kind !== 'siren') return false;
      // the island draws her: hand it what it needs
      var s = SIRENS[id] || (SIRENS[id] = { since: t });
      if (s.state !== n.state) { s.state = n.state; s.since = t; }
      s.p = n.p; s.yaw = n.yaw; s.seen = t;
      return true;
    },
    draw: function (r, dt, time, api) {
      var tw = api.twist(), on = tw && tw.on && tw.kind === 'sirens';
      var t = api.now(), npcs = api.npcs();
      Object.keys(SIRENS).forEach(function (k) { if (t - (SIRENS[k].seen || 0) > 2) delete SIRENS[k]; });
      var ch = ((api.ax() || {}).tw || {}).ch || [];
      // the song: notes streaming from her to everybody she has a hold on
      ch.forEach(function (e, i) {
        var n = npcs[e[2]], pos = api.playerPos(e[0]);
        if (!n || !pos) return;
        var c = e[1] / 20, a = 0.25 + 0.6 * c;
        var sx = n.p[0], sy = n.p[1] + 4.6, sz = n.p[2];
        var dx = pos[0] - sx, dy = pos[1] + 4.5 - sy, dz = pos[2] - sz, dl = Math.hypot(dx, dz) || 1;
        var count = Math.min(14, 3 + Math.floor(dl / 7));
        for (var k = 0; k < count; k++) {
          var u = (k / count + t * 0.25 + i * 0.13) % 1;
          var wob = Math.sin(u * 12 + t * 3 + k) * 1.2;
          note(api, r, sx + dx * u - dz / dl * wob, sy + dy * u + Math.sin(u * Math.PI) * 4 + Math.cos(t * 4 + k) * 0.4,
               sz + dz * u + dx / dl * wob, 0.8 + 0.5 * c, SONG[(k + i) % SONG.length], a * Math.sin(u * Math.PI), k);
        }
        if (e[1] >= 20) {
          // all the way charmed: a rose ring at their feet, and the tag
          api.put(r, 'torus', pos[0], pos[1] + 0.3, pos[2], 0, t * 2, 0, 5.5, 0.8, 5.5, '#ff8ad8', 0.45 + 0.3 * Math.sin(t * 6), 2, 1);
          if (e[0] !== api.client.myId && r.queueTag) {
            r.queueTag('pb_siren_' + e[0], 'CHARMED', '#ff8ad8', 'walking to the siren', [pos[0], pos[1] + 9.5, pos[2]], 1.0);
          }
        }
      });
      // a burst of song from each singing siren now and then
      if (on && t - (this.sungAt || 0) > 3.2) {
        this.sungAt = t;
        var me = api.myPos(), best = null, bd = 1e9;
        Object.keys(SIRENS).forEach(function (k) {
          var s = SIRENS[k];
          if (s.state !== 'sing' || !s.p) return;
          var d = Math.hypot(s.p[0] - me[0], s.p[2] - me[2]);
          if (d < bd) { bd = d; best = s; }
        });
        if (best && bd < 140) api.playAt('pb_siren_song', best.p, 0.7);
      }
      // your own charm: the haze at the edges of your sight
      var mine = songOf(api, api.client.myId);
      var target = mine && api.inPlay() ? mine[1] / 20 : 0;
      this.mine = (this.mine || 0) + (target - (this.mine || 0)) * Math.min(1, dt * 4);
      setHaze(this.mine > 0.15 ? Math.pow(this.mine, 1.4) * (0.75 + 0.25 * Math.sin(t * 3)) : 0);
    },
    afterStep: function (local, result, dt, api) {
      var mine = songOf(api, api.client.myId);
      if (!mine) return;
      var speed = sirenDrag(mine[1] / 20);
      if (speed <= 0) return;
      var vx = mine[3] * speed, vz = mine[4] * speed;
      var ph = api.physics();
      if (ph && ph.moveOnce) {
        ph.moveOnce({ pos: local.pos, vel: [vx, 0, vz], size: local.size }, dt);
      } else {
        local.pos[0] += vx * dt;
        local.pos[2] += vz * dt;
      }
    },
    moveScale: function (api) {
      var mine = songOf(api, api.client.myId);
      return mine && mine[1] >= 20 ? 0.3 : 1;
    },
    prompt: function (api) {
      var mine = songOf(api, api.client.myId);
      if (!mine) return '';
      if (mine[1] >= 20) return 'SHE HAS YOU -- strike her silent, or get rock between you and her';
      if (mine[1] >= 6) return 'THE SIREN\'S SONG IS PULLING YOU -- get out of her line, or strike her silent';
      return '';
    }
  });

  if (GA && GA.register) {
    // a wordless song: a slow line of pure tones with a tremble in them
    var hum = function (vol, at, f, dur) {
      this.later(at, function () {
        this.tone({ type: 'sine', freq: f, freqEnd: f * 1.01, dur: dur, gain: 0.07 * vol });
        this.tone({ type: 'triangle', freq: f * 2, freqEnd: f * 2.02, dur: dur * 0.8, gain: 0.02 * vol });
      });
    };
    GA.register('pb_twist_sirens', function (vol) {
      [523, 587, 659, 784, 659, 587, 523, 440].forEach(function (f, i) { hum.call(this, vol, i * 260, f, 0.5); }, this);
      this.noise({ filter: 'lowpass', freq: 700, dur: 2.4, gain: 0.06 * vol });
    });
    GA.register('pb_siren_song', function (vol) {
      var line = [[659, 0.5], [784, 0.4], [880, 0.7], [784, 0.4], [659, 0.9]];
      var at = 0;
      line.forEach(function (n) { hum.call(this, vol, at, n[0], n[1] + 0.2); at += n[1] * 1000; }, this);
    });
    GA.register('pb_siren_shriek', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1400, freqEnd: 2400, dur: 0.35, gain: 0.05 * vol });
      this.later(120, function () { this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 600, dur: 0.6, gain: 0.25 * vol }); });
      this.later(300, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.8, gain: 0.3 * vol }); });
    });
    GA.register('pb_siren_surface', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1200, freqEnd: 300, dur: 0.7, gain: 0.2 * vol });
      hum.call(this, vol * 0.7, 300, 659, 0.6);
    });
    GA.register('pb_siren_take', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 120, dur: 1.4, gain: 0.4 * vol });
      hum.call(this, vol, 200, 440, 0.8);
      hum.call(this, vol, 700, 392, 1.0);
    });
  }

  // ============================================================= the typhoon
  /* Typhoon Stilts: the wind's quarter and strength ride the snapshots
     (tw: {wa: where it blows towards, ph: lull / warn / gust / eye, k: the
     gust's strength}); this shoves your own body when you stand in the open
     (nothing solid close upwind -- the same test the rules make), shows
     where the wind is coming from on a gauge at the top of the screen,
     drives rain and leaves past you in the gusts, and hands the island's
     palms and washing the wind (``PBWind``) to bend and flog with. */
  var WIND = global.PBWind = global.PBWind || { a: 0.6, k: 0, ph: 'calm' };
  var LEE = 9.0, PUSH = 25.0;

  function windNow(api) {
    var tw = ((api.ax() || {}).tw) || null;
    var on = api.twist() && api.twist().on && api.twist().kind === 'typhoon';
    if (!on || !tw || tw.wa === undefined) return null;
    return tw;
  }
  function compass(a) {
    // the quarter the wind comes FROM (north is -z)
    var sx = -Math.sin(a), sz = -Math.cos(a);
    var names = ['NORTH', 'NORTH-EAST', 'EAST', 'SOUTH-EAST', 'SOUTH', 'SOUTH-WEST', 'WEST', 'NORTH-WEST'];
    var ang = Math.atan2(sx, -sz);
    var k = Math.round(((ang + TAU) % TAU) / (TAU / 8)) % 8;
    return names[k];
  }
  function exposed(api, pos, a) {
    var ph = api.physics();
    if (!ph || !ph.rayDistance) return true;
    var d = ph.rayDistance([pos[0], pos[1] + 2.6, pos[2]], [-Math.sin(a), 0, -Math.cos(a)], LEE);
    return d >= LEE - 0.05;
  }

  var gauge = null;
  function gaugeNode() {
    if (gauge || !global.document || !global.document.body) return gauge;
    gauge = global.document.createElement('div');
    gauge.style.cssText = 'position:fixed;left:50%;top:86px;width:64px;height:64px;margin-left:-32px;pointer-events:none;' +
      'z-index:5;opacity:0;transition:opacity 0.3s;border-radius:50%;background:rgba(20,30,28,0.55);' +
      'border:2px solid rgba(200,230,220,0.7);font:bold 34px sans-serif;color:#dff4ec;text-align:center;line-height:60px;';
    gauge.textContent = '➤';
    global.document.body.appendChild(gauge);
    return gauge;
  }
  function setGauge(show, angle, hot) {
    var node = show ? gaugeNode() : gauge;
    if (!node) return;
    node.style.opacity = show ? '1' : '0';
    if (show) {
      node.style.transform = 'rotate(' + (angle - Math.PI / 2).toFixed(3) + 'rad)';
      node.style.color = hot ? '#ffb07a' : '#dff4ec';
      node.style.borderColor = hot ? 'rgba(255,150,90,0.9)' : 'rgba(200,230,220,0.7)';
    }
  }

  EXT.register('typhoon', {
    text: { warn: 'THE GLASS IS FALLING', warnSub: 'A typhoon is coming in over the village...',
            on: 'TYPHOON!', onSub: 'Gusts shove everybody in the open -- get in the lee of something solid',
            off: 'The typhoon blows itself out', colour: '#7ad8c0', chip: 'TYPHOON' },
    startShake: true,
    reset: function () { WIND.k = 0; WIND.ph = 'calm'; setGauge(false); this.streaks = null; },
    message: function (msg, api) {
      if (msg.k !== 'tw_typhoon') return;
      var me = api.client.myId;
      if (msg.a !== undefined) WIND.a = msg.a;
      if (msg.s === 'on') {
        if (!msg.quiet) api.client.audio.play('pb_typhoon_gust', { volume: 0.8 });
      } else if (msg.s === 'warn') {
        api.client.audio.play('pb_typhoon_warn', { volume: 0.7 });
      } else if (msg.s === 'gust') {
        api.client.audio.play('pb_typhoon_gust', { volume: 1.0 });
        api.shake(0.25, msg.d || 2.6);
      } else if (msg.s === 'tear') {
        if (msg.who === me) {
          api.banner('THE WIND TORE IT OUT OF YOUR HANDS!', 'After it -- before somebody else gets there', 'bad', 2400);
        } else if (msg.kind === 'idol') {
          api.toast('The wind tore the idol out of ' + api.esc(api.nameOf(msg.who)) + "'s hands!");
        }
        api.client.audio.play('pb_typhoon_tear', { volume: 0.8 });
      } else if (msg.s === 'eye') {
        api.banner('THE EYE OF THE STORM', 'A moment of calm -- the wind comes back from the ' + compass(msg.a).toLowerCase(), 'info', 2600);
      } else if (msg.s === 'off') {
        setGauge(false);
      }
    },
    draw: function (r, dt, time, api) {
      var tw = windNow(api);
      if (!tw) { WIND.k = 0; WIND.ph = 'calm'; setGauge(false); return; }
      WIND.a = tw.wa; WIND.k = tw.k || 0; WIND.ph = tw.ph;
      // the gauge: where the wind blows, as you are looking
      var yaw = api.client.local.yaw || 0;
      var fx = Math.sin(yaw), fz = Math.cos(yaw), rx = -Math.cos(yaw), rz = Math.sin(yaw);
      var wx = Math.sin(tw.wa), wz = Math.cos(tw.wa);
      setGauge(true, Math.atan2(wx * rx + wz * rz, wx * fx + wz * fz), tw.ph === 'warn' || tw.ph === 'gust');
      // rain and torn leaves driven past you in a gust
      if (tw.ph !== 'gust' || WIND.k < 0.05) return;
      var eye = api.eye(), t = api.now();
      for (var i = 0; i < 40; i++) {
        var h1 = hash(i * 3.1), h2 = hash(i * 7.7), h3 = hash(i * 1.3);
        var u = ((t * (1.4 + h3) + h1) % 1) - 0.5;
        var side = (h2 - 0.5) * 30;
        var x = eye[0] + wx * u * 50 + wz * side, z = eye[2] + wz * u * 50 - wx * side;
        var y = eye[1] - 2 + h3 * 9 - u * 3;
        var leaf = i % 5 === 0;
        api.put(r, 'box', x, y, z, leaf ? t * 6 + i : 0.25, tw.wa, leaf ? t * 4 : 0,
                leaf ? 0.6 : 0.06, leaf ? 0.08 : 0.06, leaf ? 0.4 : 3.4 * WIND.k,
                leaf ? '#5a8a3a' : '#c8d8d4', leaf ? 0.9 : 0.35 * WIND.k, 0, 0);
      }
    },
    afterStep: function (local, result, dt, api) {
      var tw = windNow(api);
      if (!tw || tw.ph !== 'gust' || !(tw.k > 0.02)) return;
      if (!exposed(api, local.pos, tw.wa)) return;
      var heavy = api.carrying() === 'chest' || api.carrying() === 'idol';
      var push = PUSH * tw.k * (heavy ? 1.15 : 1);
      var vx = Math.sin(tw.wa) * push, vz = Math.cos(tw.wa) * push;
      var ph = api.physics();
      if (ph && ph.moveOnce) ph.moveOnce({ pos: local.pos, vel: [vx, 0, vz], size: local.size }, dt);
      else { local.pos[0] += vx * dt; local.pos[2] += vz * dt; }
    },
    prompt: function (api) {
      var tw = windNow(api);
      if (!tw) return '';
      if (tw.ph === 'warn') return 'A GUST FROM THE ' + compass(tw.wa) + ' -- get in the lee of something solid!';
      if (tw.ph === 'gust' && exposed(api, api.myPos(), tw.wa)) return 'HOLD ON -- the wind has you';
      return '';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_typhoon', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 1400, dur: 2.8, gain: 0.45 * vol });
      this.tone({ type: 'sine', freq: 180, freqEnd: 420, dur: 2.6, gain: 0.05 * vol });
    });
    GA.register('pb_typhoon_warn', function (vol) {
      this.tone({ type: 'sine', freq: 520, freqEnd: 980, dur: 1.2, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 1800, dur: 1.3, gain: 0.18 * vol });
    });
    GA.register('pb_typhoon_gust', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 400, dur: 2.8, gain: 0.55 * vol });
      this.noise({ filter: 'bandpass', freq: 600, freqEnd: 300, dur: 2.4, gain: 0.25 * vol });
    });
    GA.register('pb_typhoon_tear', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, dur: 0.25, gain: 0.3 * vol });
      this.later(80, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.7, gain: 0.3 * vol }); });
    });
  }

  // ============================================================= the meteors
  /* Starfall Key: each shooting star comes as a 'tw_meteor' (where from,
     where to, how long): a ring where it will strike and the star itself
     streaking down out of the radiant, brightening, its tail behind it;
     the strike is a blast of the world's ('meteor'): a flash, sparks of
     blue and gold, a thump you feel.  The star-gold it leaves is treasure
     like any other -- tw.hot says how long each piece stays hot: it glows
     white-gold, then orange, then dull red, smoking, and is gone. */
  var streaks = [];

  EXT.register('meteors', {
    text: { warn: 'THE SKY IS FALLING', warnSub: 'Shooting stars over the crater...',
            on: 'METEOR SHOWER!', onSub: 'Dodge the rings -- grab the star-gold while it is still hot',
            off: 'The shower passes', colour: '#9ad8ff', chip: 'METEORS' },
    startShake: true,
    reset: function () { streaks = []; },
    message: function (msg, api) {
      var t = api.now();
      if (msg.k === 'tw_meteor' && msg.s === 'fall') {
        api.ring({ at: msg.at, r: msg.r || 6, until: t + (msg['in'] || 1.8), kind: 'meteor', colour: '#9ad8ff' });
        streaks.push({ a: msg.a, b: msg.at, t0: t, dur: msg['in'] || 1.8 });
        var me = api.myPos();
        if (Math.hypot(me[0] - msg.at[0], me[2] - msg.at[2]) < 40) api.playAt('pb_meteor_whistle', msg.at, 0.8);
      } else if (msg.k === 'tw_meteors') {
        if (msg.s === 'on' && !msg.quiet) api.client.audio.play('pb_meteor_whistle', { volume: 0.7 });
        if (msg.s === 'cool' && msg.p) {
          var parts = api.particles();
          if (parts) parts.burst('dust', [msg.p[0], msg.p[1] + 0.4, msg.p[2]], { radius: 1.4 });
        }
        if (msg.s === 'hiss' && msg.p) api.playAt('pb_meteor_hiss', msg.p, 0.8);
      }
    },
    blast: function (msg, api) {
      if (msg.w !== 'meteor') return false;
      var p = msg.p, parts = api.particles();
      api.playAt('pb_meteor_boom', p, 1);
      var me = api.myPos(), d = Math.hypot(me[0] - p[0], me[2] - p[2]);
      if (d < 50) api.shake(0.9 * (1 - d / 50), 0.45);
      if (d < 14) api.flash('rgba(200,230,255,0.35)', 220);
      if (parts) {
        parts.burst('explosion', [p[0], p[1] + 1, p[2]], { radius: 3.5 });
        for (var i = 0; i < 24; i++) {
          parts.spawn({ p: [p[0], p[1] + 1, p[2]], v: [(Math.random() - 0.5) * 22, 8 + Math.random() * 14, (Math.random() - 0.5) * 22],
            life: 1.1, size: 0.7, grow: -0.4, gravity: -34, spin: 5, blend: 'add', shape: 'spark',
            colors: ['#ffffff', '#9ad8ff', '#ffd27a', '#c8a0ff'] });
        }
      }
      return true;
    },
    draw: function (r, dt, time, api) {
      var t = api.now();
      // the stars on their way down: a head and a tail, brightening
      streaks = streaks.filter(function (s) { return t - s.t0 < s.dur + 0.1; });
      streaks.forEach(function (s, i) {
        var u = clamp((t - s.t0) / s.dur, 0, 1), k = u * u;
        var hx = lerp(s.a[0], s.b[0], k), hy = lerp(s.a[1], s.b[1], k), hz = lerp(s.a[2], s.b[2], k);
        var dx = s.b[0] - s.a[0], dy = s.b[1] - s.a[1], dz = s.b[2] - s.a[2], L = Math.hypot(dx, dy, dz) || 1;
        api.put(r, 'sph', hx, hy, hz, 0, 0, 0, 2.2 + u * 1.6, 2.2 + u * 1.6, 2.2 + u * 1.6, '#ffffff', 0.95, 2, 1);
        api.put(r, 'sph', hx, hy, hz, 0, 0, 0, 4.4 + u * 3, 4.4 + u * 3, 4.4 + u * 3, '#9ad8ff', 0.35, 2, 1);
        for (var j = 1; j < 9; j++) {
          var back = j * (2.6 + u * 3);
          var tx = hx - dx / L * back, ty = hy - dy / L * back, tz = hz - dz / L * back;
          var sz = (2.0 - j * 0.18) * (0.7 + u * 0.5);
          api.put(r, 'box', tx, ty, tz, 0, 0, 0, sz, sz, sz, j < 3 ? '#e8f4ff' : (j < 6 ? '#9ad8ff' : '#c8a0ff'),
                  0.7 * (1 - j / 9), 2, 1);
        }
      });
      // star-gold, hot: a glow on it and steam off it, dimming as it cools
      var tw = (api.ax() || {}).tw || {}, hot = tw.hot || [], items = api.items();
      hot.forEach(function (h) {
        var it = items[h[0]];
        if (!it) return;
        var left = h[1], f = clamp(left / 15, 0, 1);
        var col = f > 0.6 ? '#fff2c0' : (f > 0.3 ? '#ffa040' : '#c8402a');
        var pulse = 0.6 + 0.4 * Math.sin(t * (4 + (1 - f) * 8) + h[0]);
        api.put(r, 'cyl', it.p[0], it.p[1] + 0.06, it.p[2], 0, 0, 0, 4.4, 0.06, 4.4, col, 0.35 * pulse + 0.15, 2, 1);
        for (var s = 0; s < 3; s++) {
          var u = ((t * 0.6 + s / 3 + h[0] * 0.1) % 1);
          api.put(r, 'sph', it.p[0] + Math.sin(s * 2 + t) * 0.4, it.p[1] + 1 + u * 4, it.p[2] + Math.cos(s * 2 + t) * 0.4,
                  0, 0, 0, 0.8 + u * 1.6, 0.8 + u * 1.6, 0.8 + u * 1.6, '#d8d8d0', 0.35 * (1 - u) * (1.2 - f), 0, 0);
        }
        if (left < 3 && r.queueTag) r.queueTag('pb_star_' + h[0], 'COOLING', '#ffa040', 'grab it!', [it.p[0], it.p[1] + 3.2, it.p[2]], 0.8);
      });
    },
    prompt: function (api) {
      var tw = (api.ax() || {}).tw || {}, hot = tw.hot || [];
      if (!hot.length || api.carrying()) return '';
      return 'STAR-GOLD IS COOLING -- grab it before it turns to rock';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_meteors', function (vol) {
      this.tone({ type: 'sine', freq: 1800, freqEnd: 300, dur: 1.6, gain: 0.06 * vol });
      this.later(600, function () { this.tone({ type: 'sine', freq: 2200, freqEnd: 400, dur: 1.4, gain: 0.05 * vol }); });
      this.later(1200, function () { this.noise({ filter: 'lowpass', freq: 500, freqEnd: 80, dur: 1.2, gain: 0.4 * vol }); });
    });
    GA.register('pb_meteor_whistle', function (vol) {
      this.tone({ type: 'sine', freq: 2400, freqEnd: 500, dur: 1.6, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 900, dur: 1.6, gain: 0.08 * vol });
    });
    GA.register('pb_meteor_boom', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 60, dur: 1.2, gain: 0.7 * vol });
      this.tone({ type: 'sine', freq: 90, freqEnd: 40, dur: 0.8, gain: 0.18 * vol });
    });
    GA.register('pb_meteor_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 2000, freqEnd: 4000, dur: 1.2, gain: 0.25 * vol });
    });
  }

  // ========================================================= the waterspouts
  /* Waterspout Shoals: where each spout is rides the snapshots (tw.sp:
     [id, x, z, vx, vz, age]; tw.r how far it reaches, tw.pr how far it
     drags, tw.pull how hard).  Each is a funnel of spinning spray from the
     sea up into a dark wall of cloud: narrow and white at its foot inside a
     skirt of spray, broadening and greying as it rises, bending and swaying
     with its top trailing, wreckage going round in it; the sea rings out
     round its foot.  It reaches down out of the cloud as it forms and lifts
     away when it breaks.  Its drag on your own body is done here (the rules
     do the same for the bots); being caught is the world's knock.  Where
     they are is handed on to the island's rigs (PBSpouts). */
  var SPOUTS = global.PBSpouts = global.PBSpouts || { list: [], on: false };
  var spoutSeen = {};
  var SPOUT_GROW = 2.0, SPOUT_H = 66;

  function spoutPull(s, pos, tw) {
    var dx = s.x - pos[0], dz = s.z - pos[2], d = Math.hypot(dx, dz);
    var R = tw.r || 7.5, PR = tw.pr || 18, P = tw.pull || 11;
    if (d > PR || d < 0.5) return null;
    var k = clamp((PR - d) / (PR - R), 0, 1), ux = dx / d, uz = dz / d;
    return [(ux * 0.8 - uz * 0.6) * P * k, (uz * 0.8 + ux * 0.6) * P * k, d];
  }

  function spoutSheltered(api, s, pos) {
    var ph = api.physics(), dx = pos[0] - s.x, dz = pos[2] - s.z, d = Math.hypot(dx, dz);
    if (!ph || !ph.rayDistance || d < 1.5) return false;
    var hit = ph.rayDistance([s.x, pos[1] + 2.6, s.z], [dx / d, 0, dz / d], d);
    return hit < d - 1.2;
  }

  /* One funnel: rings of spray going round, each ring a little wider and
     greyer than the one under it, the whole column bent by the wind and
     trailing behind the way it goes. */
  function drawSpout(r, api, s, t, w, grow, fade) {
    var H = SPOUT_H, top = w + H;
    var leanX = -s.vx * 0.9, leanZ = -s.vz * 0.9;
    function axis(u) {
      var sway = Math.sin(t * 0.5 + s.id * 1.7 + u * 2.2) * u * 5.5, sway2 = Math.cos(t * 0.37 + s.id + u * 1.6) * u * 4;
      return [s.x + leanX * u + sway, s.z + leanZ * u + sway2];
    }
    var RINGS = 18;
    for (var i = 0; i < RINGS; i++) {
      var u = i / (RINGS - 1);
      if (u < 1 - grow) continue;                              // not reached down this far yet
      var y = w + u * H, c = axis(u);
      var rad = 0.9 + Math.pow(u, 2.1) * 12 + Math.sin(t * 3 + i) * 0.2;
      var segs = u < 0.4 ? 6 : 8;
      var spin = t * (7 - u * 4) + i * 0.5 + s.id;
      var col = u < 0.18 ? '#f6fafc' : (u < 0.5 ? '#dfe7ec' : (u < 0.8 ? '#b8c4cc' : '#98a4ae'));
      var band = u < 0.18 ? '#e2eef4' : (u < 0.5 ? '#c4d0d8' : (u < 0.8 ? '#a0acb6' : '#848e98'));
      var a = (u < 0.18 ? 0.72 : (u < 0.5 ? 0.52 : 0.38)) * fade;
      for (var k = 0; k < segs; k++) {
        var ang = spin + k * TAU / segs;
        api.put(r, 'box', c[0] + Math.cos(ang) * rad, y, c[1] + Math.sin(ang) * rad, 0, -ang, 0,
                0.5 + u * 1.0, H / RINGS * 1.25, TAU * rad / segs * 1.12, k % 3 === 0 ? band : col, a, 0, 0);
      }
      // the darker core of it
      api.put(r, 'cyl', c[0], y, c[1], 0, spin, 0, rad * 0.8, H / RINGS * 1.2, rad * 0.8, '#aab6be', 0.18 * fade, 0, 0);
    }
    // the wall cloud it hangs from, lowering out of the storm, turning slowly
    var tc = axis(1);
    api.put(r, 'cone', tc[0], top + 1.5, tc[1], Math.PI, t * 0.3, 0, 34, 9, 34, '#5e6872', 0.78 * fade, 0, 0);
    api.put(r, 'sph', tc[0], top + 6.5, tc[1], 0, t * 0.2, 0, 80, 9, 80, '#6e7882', 0.55 * fade, 0, 0);
    api.put(r, 'sph', tc[0] + 6, top + 8, tc[1] - 4, 0, t * 0.1, 0, 120, 10, 110, '#7a848e', 0.35 * fade, 0, 0);
    if (grow < 0.98) return;
    // the skirt of spray where it meets the sea
    var foot = axis(0);
    for (var j = 0; j < 10; j++) {
      var b = j * TAU / 10 + t * 2.6, rr = 4.6 + Math.sin(t * 2 + j) * 0.9;
      var bil = 0.5 + 0.5 * Math.sin(t * 5 + j * 1.3);
      api.put(r, 'sph', foot[0] + Math.cos(b) * rr, w + 1.0 + bil * 2.4, foot[1] + Math.sin(b) * rr, 0, 0, 0,
              3.6, 2.6 + bil * 1.6, 3.6, '#f8fbfc', 0.5 * fade, 0, 0);
    }
    for (var m = 0; m < 8; m++) {
      var mb = m * TAU / 8 - t * 0.8;
      api.put(r, 'sph', foot[0] + Math.cos(mb) * 9.5, w + 0.5, foot[1] + Math.sin(mb) * 9.5, 0, 0, 0,
              7, 1.4, 7, '#eef6f8', 0.22 * fade, 0, 0);
    }
    // the sea ringing out round its foot
    for (var g = 0; g < 3; g++) {
      var gu = (t * 0.7 + g / 3) % 1, R = 6 + gu * 16;
      api.put(r, 'torus', foot[0], w + 0.12, foot[1], 0, 0, 0, R, 0.5, R, '#ffffff', 0.4 * (1 - gu) * fade, 0, 0);
    }
    // wreckage going round in it: a plank, a barrel, a crate, a fish, weed
    var junk = [['box', 2.6, 0.3, 0.6, '#8a6a44'], ['cyl', 1.0, 1.4, 1.0, '#6a4a2e'], ['box', 1.2, 1.2, 1.2, '#a07a52'],
                ['box', 0.9, 0.35, 0.25, '#c8d8e0'], ['box', 0.5, 1.6, 0.2, '#4a7a3a']];
    junk.forEach(function (jk, d) {
      var cu = 0.08 + d * 0.1 + Math.sin(t * 1.3 + d) * 0.03, cc = axis(cu);
      var ca = d * TAU / 5 + t * (2.6 - d * 0.2) + s.id, cr = 1.8 + Math.pow(cu, 1.7) * 10.5 + 1.5;
      api.put(r, jk[0], cc[0] + Math.cos(ca) * cr, w + cu * H, cc[1] + Math.sin(ca) * cr, t * 4 + d, ca, t * 3 + d,
              jk[1], jk[2], jk[3], jk[4], fade, 0, 0);
    });
  }

  EXT.register('spouts', {
    text: { warn: 'THE SKY IS BOILING', warnSub: 'Funnels are reaching down out of the thunderheads...',
            on: 'WATERSPOUTS!', onSub: 'They drag you in and fling you -- and your gold. A cannonball breaks one',
            off: 'The waterspouts lift away', colour: '#8ad0e8', chip: 'WATERSPOUTS' },
    startShake: true,
    reset: function () { spoutSeen = {}; SPOUTS.list = []; SPOUTS.on = false; this.roarAt = 0; },
    message: function (msg, api) {
      if (msg.k !== 'tw_spouts') return;
      var me = api.client.myId, t = api.now(), parts;
      if (msg.s === 'off') {
        Object.keys(spoutSeen).forEach(function (id) { if (!spoutSeen[id].gone) spoutSeen[id].gone = t; });
      } else if (msg.s === 'fling') {
        if (msg.who === me) {
          api.banner('THE WATERSPOUT HAS YOU!', 'Up you go -- and whatever you were carrying', 'bad', 1800);
          api.shake(0.7, 0.8);
        }
        if (msg.p) api.playAt('pb_spout_fling', msg.p, 1);
      } else if (msg.s === 'dredge') {
        var sd = spoutSeen[msg.id];
        if (sd) api.playAt('pb_spout_dredge', [sd.x, api.waterLevel(), sd.z], 0.8);
      } else if (msg.s === 'down') {
        api.toast('Another waterspout is reaching down out of the clouds!');
      } else if (msg.s === 'break') {
        var sb = spoutSeen[msg.id];
        if (sb) sb.gone = t;
        parts = api.particles();
        if (parts && msg.p) {
          for (var i = 0; i < 36; i++) {
            parts.spawn({ p: [msg.p[0] + (Math.random() - 0.5) * 6, api.waterLevel() + 2 + Math.random() * 30, msg.p[2] + (Math.random() - 0.5) * 6],
              v: [(Math.random() - 0.5) * 24, -6 - Math.random() * 12, (Math.random() - 0.5) * 24],
              life: 1.6, size: 1.2, grow: 0.8, gravity: -24, blend: 'normal', shape: 'spark', colors: ['#ffffff', '#d8ecf2', '#a8c8d4'] });
          }
        }
        if (msg.by === me) api.banner('YOU BROKE A WATERSPOUT!', 'Right through the middle of it -- a feat', 'good', 2200);
        else api.toast('A cannonball broke a waterspout!');
        if (msg.p) api.playAt('pb_spout_break', msg.p, 1);
      }
    },
    draw: function (r, dt, time, api) {
      var tw = (api.ax() || {}).tw || {}, sp = tw.sp || [];
      var t = api.now(), w = api.waterLevel(), me = api.myPos(), nearest = 1e9, live = {};
      sp.forEach(function (s) {
        var e = spoutSeen[s[0]];
        if (!e) e = spoutSeen[s[0]] = { id: s[0], x: s[1], z: s[2], vx: s[3], vz: s[4], born: t - (s[5] || 0) };
        if (e.gone) return;                                     // broken: it is lifting away
        e.vx = s[3]; e.vz = s[4];
        e.x += e.vx * dt; e.z += e.vz * dt;
        var k = Math.min(1, dt * 3);
        e.x += (s[1] - e.x) * k; e.z += (s[2] - e.z) * k;
        live[s[0]] = true;
      });
      var list = [];
      Object.keys(spoutSeen).forEach(function (id) {
        var e = spoutSeen[id];
        if (!live[id] && !e.gone) e.gone = t;
        var fade = e.gone ? 1 - (t - e.gone) / 1.6 : 1;
        if (fade <= 0) { delete spoutSeen[id]; return; }
        var grow = e.gone ? fade : clamp((t - e.born) / SPOUT_GROW, 0, 1);
        drawSpout(r, api, e, t, w, grow, clamp(fade, 0, 1));
        if (!e.gone) {
          list.push({ id: e.id, x: e.x, z: e.z, age: t - e.born });
          nearest = Math.min(nearest, Math.hypot(me[0] - e.x, me[2] - e.z));
        }
      });
      SPOUTS.list = list;
      SPOUTS.on = list.length > 0;
      // the sky closing in over the shoals while they are down
      if (list.length) api.put(r, 'sph', me[0], w + 96, me[2], 0, 0, 0, 900, 14, 900, '#56606a', 0.2, 0, 0);
      if (nearest < 80 && t - (this.roarAt || 0) > 2.0) {
        this.roarAt = t;
        api.client.audio.play('pb_spout_roar', { volume: 0.9 * (1 - nearest / 80) });
      }
    },
    afterStep: function (local, result, dt, api) {
      if (!api.inPlay() || !SPOUTS.list.length) return;
      var tw = (api.ax() || {}).tw || {};
      if (local.pos[1] > api.waterLevel() + 26) return;
      var vx = 0, vz = 0;
      SPOUTS.list.forEach(function (s) {
        if (s.age < SPOUT_GROW) return;
        var pull = spoutPull(s, local.pos, tw);
        if (!pull || spoutSheltered(api, s, local.pos)) return;
        vx += pull[0]; vz += pull[1];
      });
      if (!vx && !vz) return;
      var ph = api.physics();
      if (ph && ph.moveOnce) ph.moveOnce({ pos: local.pos, vel: [vx, 0, vz], size: local.size }, dt);
      else { local.pos[0] += vx * dt; local.pos[2] += vz * dt; }
    },
    prompt: function (api) {
      var tw = (api.ax() || {}).tw || {}, me = api.myPos(), PR = tw.pr || 18, best = 1e9;
      SPOUTS.list.forEach(function (s) { best = Math.min(best, Math.hypot(me[0] - s.x, me[2] - s.z)); });
      if (best < PR) return 'THE WATERSPOUT IS DRAGGING YOU IN -- run out of its pull!';
      if (best < PR + 14) return 'A WATERSPOUT IS COMING -- get out of its way!';
      if (SPOUTS.list.length && api.carrying()) return 'Keep your treasure clear of the waterspouts -- or break one with a cannonball';
      return '';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_spouts', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 2.0, gain: 0.5 * vol });
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 900, dur: 2.6, gain: 0.3 * vol });
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 95, dur: 2.4, gain: 0.04 * vol });
    });
    GA.register('pb_spout_roar', function (vol) {
      this.noise({ filter: 'bandpass', freq: 380, freqEnd: 520, dur: 2.2, gain: 0.32 * vol });
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 120, dur: 2.2, gain: 0.2 * vol });
    });
    GA.register('pb_spout_fling', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2200, dur: 0.6, gain: 0.35 * vol });
      this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.5, gain: 0.05 * vol });
    });
    GA.register('pb_spout_dredge', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 0.9, gain: 0.35 * vol });
    });
    GA.register('pb_spout_break', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 180, dur: 1.8, gain: 0.55 * vol });
      this.later(500, function () { this.noise({ filter: 'highpass', freq: 1200, freqEnd: 400, dur: 1.4, gain: 0.25 * vol }); });
    });
  }

  // ============================================================= the launch
  /* Shipwright's Slip: launch day.  The hull's own parts ride the island's
     extra (hull_parts), so the moment the switchable solid goes ('go') the
     hull is drawn going down the slip from them -- slowly, then faster,
     smoke coming off the greased ways -- and at 'splash' she plunges into the
     basin, bobs up and floats, and the wave runs out from where she went in.
     While the shipwrights knock out the shores ('knock') the yard rings with
     their mallets.  PBLaunch hands the state on to the island's rigs (the
     crowd, the bottles, the ship's cat), which ride along with her. */
  var LAUNCH = global.PBLaunch = global.PBLaunch || {};
  var launchSlip = null, launchParts = null, launchWave = null, knockAt = 0;

  function launchReset() {
    LAUNCH.st = 'ready'; LAUNCH.t0 = 0; LAUNCH.splash = 0; LAUNCH.slide = 4.6; LAUNCH.towed = 0;
    LAUNCH.hull = null;
    launchSlip = null; launchParts = null; launchWave = null;
  }
  launchReset();

  function launchConf(api) {
    if (launchSlip) return launchSlip;
    var ex = api.ex() || {}, c = api.centre() || [0, 0, 0], sl = ex.slip || {};
    launchSlip = { x: c[0] + (sl.x || 0), stern: c[2] + (sl.stern || -92), bow: c[2] + (sl.bow || -46), run: sl.run || 54,
                   slope: sl.slope || 0.14, foot: c[2] + (sl.foot || 8), half: sl.half || 7.2, top: sl.top || 12,
                   height: sl.height || 17, keel: sl.keel || 12.3 };
    launchParts = (ex.hull_parts || []).map(function (e) {
      var o = e[8] || {};
      return { t: e[0], p: [e[1] + c[0], e[2], e[3] + c[2]], s: [e[4], e[5], e[6]], c: e[7], r: o.r || null,
               m: o.m === 'metal' ? 1 : (o.m === 'neon' ? 2 : (o.m === 'glass' ? 3 : 0)), a: o.a === undefined ? 1 : o.a };
    });
    return launchSlip;
  }

  /* Where she is: an offset from where she stood on the ways, and how far
     she is pitched (bow down +) about her middle. */
  function launchPose(api, t) {
    var sl = launchConf(api), w = api.waterLevel();
    if (LAUNCH.st === 'sliding') {
      var k = clamp((t - LAUNCH.t0) / (LAUNCH.slide || 4.6), 0, 1), s = sl.run * k * k;
      return { dx: 0, dy: -sl.slope * s, dz: s, pitch: 0, fade: 1 };
    }
    if (LAUNCH.st === 'afloat' || LAUNCH.towed) {
      var since = t - LAUNCH.splash, end = -sl.slope * sl.run;
      var floatY = (w - 3.4) - sl.keel;
      var p = clamp(since / 1.8, 0, 1), e = p * p * (3 - 2 * p);
      var dz = sl.run + 20 * e + Math.max(0, since - 1.8) * 0.7;
      var dip = Math.sin(Math.min(1, since / 1.8) * Math.PI) * 3.2;
      var dy = lerp(end, floatY, e) - dip + Math.sin(since * 1.3) * 0.3 * e;
      var pitch = Math.sin(Math.min(1, since / 1.8) * Math.PI) * 0.1 + Math.sin(since * 0.9) * 0.012 * e;
      var fade = LAUNCH.towed ? clamp(1 - (t - LAUNCH.towed) / 30, 0, 1) : 1;
      if (LAUNCH.towed) dz += (t - LAUNCH.towed) * 1.4;
      return { dx: 0, dy: dy, dz: dz, pitch: pitch, fade: fade };
    }
    return null;
  }

  function drawHull(r, api, pose) {
    var sl = launchSlip, mid = (sl.stern + sl.bow) / 2;
    launchParts.forEach(function (q) {
      var z = q.p[2] + pose.dz;
      var y = q.p[1] + pose.dy - (q.p[2] - mid) * pose.pitch;
      var rr = q.r || [0, 0, 0];
      api.put(r, q.t, q.p[0] + pose.dx, y, z, rr[0] + pose.pitch, rr[1], rr[2], q.s[0], q.s[1], q.s[2], q.c,
              q.a * pose.fade, q.m, q.m === 2 ? 1 : 0);
    });
    LAUNCH.hull = { dy: pose.dy, dz: pose.dz, pitch: pose.pitch, fade: pose.fade, mid: mid };
  }

  function inWays(api, pos) {
    var sl = launchConf(api);
    if (Math.abs(pos[0] - sl.x) > sl.half + 1) return false;
    if (pos[2] < sl.stern - 2 || pos[2] > sl.foot + 2) return false;
    return pos[1] < sl.top - sl.slope * (pos[2] - sl.stern) + sl.height;
  }

  EXT.register('launch', {
    text: { warn: 'LAUNCH DAY!', warnSub: 'The shipwrights are knocking out the shores -- clear the ways!',
            on: 'SHE\'S AWAY!', onSub: 'The hull is coming down the slip -- and the wave after her',
            off: 'Afloat! The next hull goes onto the ways', colour: '#e0b040', chip: 'LAUNCH' },
    startShake: true,
    map: function (api) { launchReset(); launchConf(api); },
    reset: function () { var keep = launchSlip; launchReset(); launchSlip = keep; },
    message: function (msg, api) {
      if (msg.k !== 'tw_launch') return;
      var t = api.now(), me = api.client.myId, parts;
      launchConf(api);
      if (msg.s === 'knock') {
        LAUNCH.st = 'knocking';
      } else if (msg.s === 'go') {
        LAUNCH.st = 'sliding'; LAUNCH.t0 = t; LAUNCH.slide = msg.t || 4.6; LAUNCH.towed = 0;
        var sl = launchSlip;
        api.playAt('pb_launch_rumble', [sl.x, sl.top, (sl.stern + sl.bow) / 2], 1);
        api.playAt('pb_launch_cheer', [sl.x, sl.top, sl.bow], 0.8);
      } else if (msg.s === 'splash') {
        LAUNCH.st = 'afloat'; LAUNCH.splash = t;
        launchWave = { at: msg.p, v: msg.v || 19, reach: msg.reach || 84, t0: t };
        api.playAt('pb_launch_splash', msg.p, 1);
        var mine = api.myPos(), d = Math.hypot(mine[0] - msg.p[0], mine[2] - msg.p[2]);
        if (d < 90) api.shake(0.9 * (1 - d / 90), 0.8);
        parts = api.particles();
        if (parts) {
          for (var i = 0; i < 60; i++) {
            var a = Math.random() * TAU, sp = 6 + Math.random() * 16;
            parts.spawn({ p: [msg.p[0] + Math.cos(a) * 6, msg.p[1] + 1, msg.p[2] + Math.sin(a) * 8 + 6],
              v: [Math.cos(a) * sp, 14 + Math.random() * 18, Math.sin(a) * sp], life: 1.8, size: 1.4, grow: 1.0,
              gravity: -30, blend: 'normal', shape: 'spark', colors: ['#ffffff', '#e8f6fa', '#bfe0ea'] });
          }
        }
      } else if (msg.s === 'ready') {
        LAUNCH.st = 'ready'; LAUNCH.towed = t;
        api.toast('The next hull is on the ways');
      } else if (msg.s === 'late') {
        LAUNCH.st = msg.st === 'sliding' ? 'afloat' : msg.st; LAUNCH.splash = t - 10;
      } else if (msg.s === 'crush') {
        if (msg.who === me) { api.banner('THE HULL HIT YOU!', 'Never stand on the ways at a launch', 'bad', 1800); api.shake(1, 0.8); }
        if (msg.p) api.playAt('pb_launch_crash', msg.p, 1);
      } else if (msg.s === 'wave') {
        if (msg.who === me) api.banner('THE LAUNCH WAVE!', 'Swept off your feet', 'bad', 1500);
      }
    },
    draw: function (r, dt, time, api) {
      if (!launchConf(api) || !launchParts || !launchParts.length) return;
      var t = api.now(), sl = launchSlip;
      var pose = launchPose(api, t);
      if (pose && pose.fade > 0.01) drawHull(r, api, pose);
      else LAUNCH.hull = null;
      // smoke off the greased ways under her as she goes
      if (LAUNCH.st === 'sliding') {
        var parts = api.particles(), k = clamp((t - LAUNCH.t0) / (LAUNCH.slide || 4.6), 0, 1);
        if (parts && Math.random() < 0.6) {
          var z = sl.stern + pose.dz + Math.random() * (sl.bow - sl.stern);
          var y = sl.top - sl.slope * (z - sl.stern) + 0.4;
          parts.spawn({ p: [sl.x + (Math.random() < 0.5 ? -3.1 : 3.1), y, z], v: [(Math.random() - 0.5) * 3, 3 + k * 4, 0],
            life: 1.6, size: 1.2, grow: 1.4, gravity: 2, blend: 'normal', shape: 'puff', colors: ['#e8e4dc', '#c8c4bc'] });
        }
      }
      // the shipwrights' mallets while they knock out the shores
      if (LAUNCH.st === 'knocking' && t - knockAt > 0.45) {
        knockAt = t;
        api.playAt('pb_launch_knock', [sl.x + (Math.random() < 0.5 ? -8 : 8), sl.top - 2, sl.stern + Math.random() * 40], 0.8);
      }
      // the wave running out from where she went in
      if (launchWave) {
        var R = (t - launchWave.t0) * launchWave.v;
        if (R > launchWave.reach) launchWave = null;
        else {
          var w = api.waterLevel(), f = 1 - R / launchWave.reach;
          api.put(r, 'torus', launchWave.at[0], w + 0.5 + f * 0.8, launchWave.at[2], 0, 0, 0, R * 2, 1.4 + f * 1.6, R * 2,
                  '#ffffff', 0.55 * f + 0.15, 0, 0);
          api.put(r, 'torus', launchWave.at[0], w + 0.2, launchWave.at[2], 0, 0, 0, R * 2 + 6, 0.8, R * 2 + 6, '#cfeef6',
                  0.35 * f, 0, 0);
        }
      }
    },
    prompt: function (api) {
      if (!launchConf(api)) return '';
      var me = api.myPos(), st = LAUNCH.st;
      if ((st === 'knocking' || st === 'sliding') && inWays(api, me)) return 'GET OFF THE WAYS -- SHE\'S COMING DOWN!';
      if (launchWave && me[1] < api.waterLevel() + 3.6) {
        var d = Math.hypot(me[0] - launchWave.at[0], me[2] - launchWave.at[2]);
        if (d < launchWave.reach) return 'THE LAUNCH WAVE IS COMING -- get up high!';
      }
      if (st === 'knocking') return 'The hull is about to go -- keep off the slip!';
      return '';
    }
  });

  if (GA && GA.register) {
    GA.register('pb_twist_launch', function (vol) {
      // a fanfare: three brass notes and a drum roll under them
      [[0, 392], [220, 523], [440, 659]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[1], dur: 0.32, gain: 0.05 * vol }); });
      }, this);
      this.later(700, function () { this.tone({ type: 'sawtooth', freq: 784, freqEnd: 784, dur: 0.8, gain: 0.05 * vol }); });
      this.noise({ filter: 'bandpass', freq: 220, freqEnd: 260, dur: 1.4, gain: 0.25 * vol });
    });
    GA.register('pb_launch_knock', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.08, gain: 0.4 * vol });
      this.tone({ type: 'triangle', freq: 180, freqEnd: 120, dur: 0.1, gain: 0.08 * vol });
    });
    GA.register('pb_launch_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 180, freqEnd: 320, dur: 4.6, gain: 0.5 * vol });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1400, dur: 4.6, gain: 0.12 * vol });
    });
    GA.register('pb_launch_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 120, dur: 2.4, gain: 0.7 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 35, dur: 1.2, gain: 0.2 * vol });
    });
    GA.register('pb_launch_cheer', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 380, function () { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 1500, dur: 0.6, gain: 0.18 * vol }); });
      }
    });
    GA.register('pb_launch_crash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 100, dur: 0.6, gain: 0.6 * vol });
    });
  }

  void TAU; void hash; void clamp; void lerp;
})(window);
