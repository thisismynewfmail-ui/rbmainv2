/* POCKET WORLDS -- the shell every world runs in.

   It owns the canvas, the clock, the thumbs, the HUD and the band; shows the
   title (the chosen map playing itself behind it), the map picker, the
   score boards and the results; starts, pauses, restarts and ends runs; and
   keeps the server told, so scores, stars, badges, saves and a family's
   play-time rules work the way they do everywhere else on the platform.
   When the network drops the game does not: a finished run waits in the
   phone and is sent with the next one.

   A world is PK.game(id, def):

     PK.game('my_world', {
       howto: [{g: 'swipe-up', text: 'Swipe up to jump'}, ...],
       menu: [{id, label, icon, open: function (app) {...}}],   // extra title buttons
       orientation: 'portrait' | 'any',
       create: function (ctx) {
         return {
           update: function (dt) {},      // dt is at most 1/60; slow motion is already in it
           draw: function (g) {},         // push this frame's moving things
           auto: function (dt) {},        // play yourself, through ctx.input.fake (or directly)
           start: function () {},         // optional: the player's run begins (not the demo's)
           resize: function () {}, pause: function () {}, resume: function () {}, dispose: function () {},
           photo: function () {}          // optional: set up the map's portrait (see tools/pocket/studio.js)
         };
       }
     });

   ctx is the run's whole world:
     ctx.g ctx.fx ctx.cam ctx.input ctx.ui ctx.sound ctx.tw (tweens)
     ctx.map (the PK.map entry + the server's facts: name, stars...), ctx.mapId
     ctx.rng (this run's dice), ctx.seed, ctx.daily (today's, the same for everyone)
     ctx.hero(o) a Puppet of the player, ctx.pet() their pet or null,
     ctx.cast [{name, avatar, friend}] other players' looks, ctx.actor(i, o)
     ctx.save (an object kept per world, on the account), ctx.keep() to store it
     ctx.demo (nobody is playing), ctx.calm (less motion), ctx.time (seconds in)
     ctx.score, ctx.add(points, at, {label, color}), ctx.setScore(n)
     ctx.stat(name, n) counts towards badges ('max' as third for a record)
     ctx.golden(pos, o) the map's hidden Golden Nooger; ctx.secret() finds it
     ctx.slow(k, sec) ctx.freeze(sec) time itself
     ctx.trace a short string to keep with a best run; ctx.ghosts others' traces
     ctx.opts what this run was started with: ctx.again({scene: 2}) or
       app.start(mapId, {opts: {...}}) from a menu; {} on an ordinary go

   HOW A RUN ENDS.  ctx.finish({score, won, title, lines, delay, hold, actions, lift})
   books the score that moment -- call it as soon as the score is settled, before
   any ceremony, and send every ctx.stat before it -- and the game goes on being
   updated and drawn until the player leaves, so the ending can be a scene:
     delay    seconds until the results card (0.9).  Past 1.2 the shell puts an
              Again button under the thumb straight away: nobody has to watch
     hold     a function: the card waits while it says true (a thumb is still
              spinning the thing it made), twenty seconds at most
     lines    up to four [label, value]
     actions  up to two more buttons: [{icon, label, run: function () {}}]
     lift     the card stands on the lower half (on its side, the right) and the
              picture slides up into what is left; 0 if the game would rather not
   ctx.results() brings the card at once, ctx.again(opts) starts over.  The
   part of the screen the card leaves free still sends its touches to ctx.input.
   ctx.card(false) puts the card out of the way so that something in the ending
   can be played with, ctx.card(true) brings it back as it was; ctx.ui.show(true)
   if the HUD is wanted meanwhile.  A Golden Nooger found after the finish counts. */
(function (global) {
  'use strict';
  var PK = global.PK;
  var el = PK.el, esc = PK.esc, icon = PK.icon;
  var LS = 'pocket.';

  function store(k, v) {
    try {
      if (v === undefined) return JSON.parse(localStorage.getItem(LS + k) || 'null');
      localStorage.setItem(LS + k, JSON.stringify(v));
    } catch (e) { /* private mode: it just will not remember */ }
    return null;
  }

  // ================================================================ network
  function Net(BH) { this.BH = BH; this.off = !!BH.offline; }
  Net.prototype.call = function (path, body, method) {
    if (this.off) return Promise.resolve({ ok: false, offline: true });
    var o = { method: method || 'POST', credentials: 'same-origin',
              headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-CSRF-Token': this.BH.csrf || '' } };
    if (o.method === 'POST') o.body = JSON.stringify(body || {});
    return fetch(path, o).then(function (r) {
      return r.json().then(function (j) { j.status = r.status; return j; }, function () { return { ok: false, status: r.status }; });
    }, function () { return { ok: false, offline: true }; });
  };

  // ============================================================ a single run
  function Run(app, mapId, o) {
    this.app = app; this.demo = !!o.demo; this.mapId = mapId; this.time = 0; this.over = false;
    this.freezeT = 0; this.slowK = 1; this.slowT = 0; this.scale = 1;
    this.stats = []; this.secretFound = false;
    var def = app.def, meta = app.metaOf(mapId), base = PK.mapOf(app.world.id, mapId) || {}, self = this;
    var map = {};
    for (var k in meta) map[k] = meta[k];
    for (k in base) map[k] = base[k];
    if (meta.stars) map.stars = meta.stars;
    var seed = o.seed === undefined ? Math.floor(Math.random() * 4294967295) : o.seed;
    var c = this.ctx = {
      app: app, g: app.g, fx: app.fx, cam: app.g.cam, input: app.input, ui: app.ui, sound: this.demo ? hush(PK.sound) : PK.sound, tw: new PK.Tweens(),
      map: map, mapId: mapId, world: app.world, seed: seed, daily: o.daily === undefined ? PK.hash(app.world.id + mapId + app.today()) : o.daily,
      rng: PK.rng(seed), demo: this.demo, opts: o.opts || {}, calm: PK.device.calm(), save: app.save, time: 0, score: 0, trace: '', ghosts: o.ghosts || [],
      cast: app.cast, progress: app.progressOf(mapId),
      hero: function (q) { return new PK.Puppet(app.BH.avatar, q); },
      pet: function () { return app.BH.avatar && app.BH.avatar.pet ? new PK.PetActor(app.BH.avatar.pet) : null; },
      actor: function (i, q) { var m = app.cast.length ? app.cast[i % app.cast.length] : null; return new PK.Puppet(m ? m.avatar : PK.standIn(i + 1), q); },
      keep: function () { app.saveSoon(); },
      setScore: function (n) { if (self.over) return; c.score = Math.max(0, Math.round(n)); if (!self.demo) app.ui.score(c.score); },
      add: function (n, at, q) {
        n = Math.round(n);
        if (!self.over) c.score = Math.max(0, c.score + n);   // once a run is over its score has been told
        if (self.demo) return;
        app.ui.score(c.score);
        if (at) app.ui.pop((q && q.label ? q.label + ' ' : '') + (n > 0 ? '+' : '') + PK.comma(n), at, q);
      },
      stat: function (name, n, mode) { if (!self.demo) self.stats.push([name, n === undefined ? 1 : n, mode || 'add']); },
      slow: function (k2, sec) { self.slowK = k2; self.slowT = sec; self.slowD = sec; },
      freeze: function (sec) { if (!c.calm) self.freezeT = Math.max(self.freezeT, sec); },
      golden: function (pos, q) { return new Golden(c, pos, q); },
      secret: function (at) { self.secret(at); },
      finish: function (r) { self.finish(r || {}); },
      results: function () { self.rush = true; self.endT = 0; },
      card: function (on) { if (!self.demo && app.run === self) app.card(on !== false); },
      again: function (opts) { if (!self.demo) app.start(self.mapId, { opts: opts }); }
    };
    this.inst = def.create(c);
  }
  Run.prototype.step = function (dt) {
    var c = this.ctx, app = this.app;
    if (this.freezeT > 0) { this.freezeT -= dt; return 0; }
    var k = 1;
    if (this.slowT > 0) {
      this.slowT -= dt;
      // in at once, out over the last third
      k = this.slowT > this.slowD * 0.33 ? this.slowK : PK.lerp(1, this.slowK, PK.clamp01(this.slowT / Math.max(0.001, this.slowD * 0.33)));
    }
    var left = Math.min(dt, 1 / 20) * k, n = Math.max(1, Math.ceil(left * 60 - 0.02)), h = left / n;
    for (var i = 0; i < n; i++) {
      this.time += h; c.time = this.time;
      if ((this.demo || app.autoplay) && this.inst.auto && !this.over) this.inst.auto(h);
      c.tw.update(h);
      this.inst.update(h);
    }
    return left;
  };
  Run.prototype.secret = function (at) {
    if (this.secretFound || this.demo) return;
    this.secretFound = true;
    var app = this.app, first = !app.progressOf(this.mapId).secret;
    PK.sound.play('secret');
    PK.device.buzz([20, 60, 20, 60, 40]);
    if (at) { app.fx.stars(at, '#ffd95e', 26, 1.4); app.fx.confetti(at, 24, 0.9, ['#ffd95e', '#fff3b0', '#ffb347']); }
    app.ui.call(first ? 'GOLDEN NOOGER!' : 'Found again!', { color: '#ffd95e', icon: 'noog', big: first, sub: first ? 'This map\u2019s secret is yours' : '' });
    if (first) app.progressOf(this.mapId).secret = 1;
    if (this.over) app.sendSecret(this);
  };
  Run.prototype.finish = function (r) {
    if (this.over) return;
    this.over = true;
    this.result = r;
    var app = this.app;
    if (r.score !== undefined) { this.ctx.score = Math.max(0, Math.round(r.score)); if (!this.demo) app.ui.score(this.ctx.score); }
    if (this.demo) { this.ctx.tw.after(r.delay === undefined ? 1.4 : Math.min(r.delay, 6), function () { app.nextDemo(); }); return; }
    this.endT = r.delay === undefined ? 0.9 : r.delay;
    app.send(this);
    if (this.endT > 1.2) app.early();
  };
  /* the wait between the finish and its card, on the clock on the wall */
  Run.prototype.ending = function (dt) {
    this.endT -= dt;
    var hold = this.result.hold;
    if (this.endT > 0 || (hold && !this.rush && this.endT > -20 && hold())) return;
    this.app.results(this);
  };
  Run.prototype.dispose = function () {
    try { if (this.inst.dispose) this.inst.dispose(); } catch (e) { console.error(e); }
    this.ctx.tw.clear();
    this.app.fx.clear();
    this.app.g.reset();
    this.app.input.reset();
  };

  // ======================================================= the golden nooger
  /* One little golden figure hidden in every map of every world. */
  var GOLD = [
    { t: 'rbox', p: [0, 1.02, 0], s: [0.62, 0.5, 0.5], c: '#ffcf3a', m: 'metal' }, { t: 'box', p: [-0.14, 1.05, 0.26], s: [0.08, 0.13, 0.03], c: '#5a3a00' },
    { t: 'box', p: [0.14, 1.05, 0.26], s: [0.08, 0.13, 0.03], c: '#5a3a00' }, { t: 'box', p: [0, 0.89, 0.26], s: [0.26, 0.04, 0.03], c: '#5a3a00' },
    { t: 'rbox', p: [0, 0.56, 0], s: [0.6, 0.48, 0.34], c: '#f5b81e', m: 'metal' }, { t: 'rbox', p: [-0.4, 0.6, 0], s: [0.2, 0.46, 0.26], c: '#ffcf3a', m: 'metal', r: [0, 0, -0.5] },
    { t: 'rbox', p: [0.4, 0.6, 0], s: [0.2, 0.46, 0.26], c: '#ffcf3a', m: 'metal', r: [0, 0, 0.5] }, { t: 'rbox', p: [-0.16, 0.16, 0], s: [0.26, 0.34, 0.3], c: '#e0a010', m: 'metal' },
    { t: 'rbox', p: [0.16, 0.16, 0], s: [0.26, 0.34, 0.3], c: '#e0a010', m: 'metal' }
  ];
  PK.GOLD_PARTS = GOLD;
  function Golden(ctx, pos, o) {
    o = o || {};
    this.ctx = ctx; this.pos = pos; this.k = o.scale || 1; this.found = false; this.pf = ctx.g.prefab(GOLD); this.t = Math.random() * 9;
    this.reach = o.reach || 2.4; this.quiet = !!o.quiet;
  }
  Golden.prototype.draw = function (g, dt) {
    if (this.found) return;
    this.t += dt || 1 / 60;
    var y = this.pos[1] + Math.sin(this.t * 2.4) * 0.12 * this.k;
    g.stamp(this.pf, this.pos[0], y, this.pos[2], { yaw: this.t * 1.7, s: this.k, glow: 0.25 });
    if (!this.quiet && Math.random() < 0.08 && this.ctx.fx) {
      this.ctx.fx.spawn({ p: [this.pos[0] + (Math.random() - 0.5) * this.k, y + Math.random() * this.k, this.pos[2] + (Math.random() - 0.5) * this.k], v: [0, 0.5, 0],
                          life: 0.7, size: 0.16 * this.k, grow: -0.1, gravity: 0, blend: 'add', shape: 'star', colors: ['#ffffff', '#ffd95e'] });
    }
  };
  /* true (once) when p comes within reach */
  Golden.prototype.touch = function (p, reach) {
    if (this.found || PK.v3.dist(p, [this.pos[0], this.pos[1] + 0.6 * this.k, this.pos[2]]) > (reach || this.reach)) return false;
    this.take();
    return true;
  };
  Golden.prototype.take = function () { if (this.found) return; this.found = true; this.ctx.secret(this.pos); };

  // ================================================================= the app
  function App(root, BH) {
    this.root = root; this.BH = BH; this.world = BH.world; this.def = PK.GAMES[BH.world.id];
    this.net = new Net(BH);
    this.progress = BH.progress || { maps: {} };
    if (!this.progress.maps) this.progress.maps = {};
    this.save = BH.save || {};
    this.skew = BH.now ? Date.now() / 1000 - BH.now : 0;
    var who = BH.user ? BH.user.id : 0, kept;
    this.keys = { queue: 'queue.' + who, save: 'save.' + who + '.' + BH.world.id };
    // a save this phone never managed to send, unless another device has saved since
    kept = this.net.off ? null : store(this.keys.save);
    if (kept && kept.save && !(BH.saved > kept.at)) { this.save = kept.save; this.saveDirty = true; }
    this.cast = BH.cast || [];
    this.live = BH.live || null;
    this.phase = 'boot'; this.paused = false; this.autoplay = false; this.last = 0;
    this.tw = new PK.Tweens();                  // the shell's own: slow motion does not touch it
    var saved = store('settings') || {};
    this.set = { music: saved.music === undefined ? 0.7 : saved.music, sfx: saved.sfx === undefined ? 0.9 : saved.sfx, haptics: saved.haptics !== false, quality: saved.quality || 'auto' };
    PK.device.muteHaptics = !this.set.haptics;
  }

  App.prototype.today = function () { var d = new Date(); return d.getUTCFullYear() + '-' + (d.getUTCMonth() + 1) + '-' + d.getUTCDate(); };
  App.prototype.metaOf = function (id) {
    var l = this.world.maps || [];
    for (var i = 0; i < l.length; i++) if (l[i].id === id) return l[i];
    return l[0] || { id: id, name: id };
  };
  App.prototype.progressOf = function (id) { return this.progress.maps[id] || (this.progress.maps[id] = { best: 0, stars: 0, plays: 0, secret: 0 }); };
  App.prototype.starTotal = function () { var n = 0; for (var k in this.progress.maps) n += this.progress.maps[k].stars || 0; return n; };

  App.prototype.boot = function () {
    var self = this, r = this.root;
    r.innerHTML = '';
    this.canvas = el('canvas', 'pk-view');
    this.canvas.setAttribute('aria-label', this.world.name);
    r.appendChild(this.canvas);
    var q = this.set.quality;
    if (q === 'auto') q = store('quality') || ((navigator.deviceMemory || 4) >= 4 ? 'high' : 'medium');
    this.g = new PK.Gfx(this.canvas, { quality: q, keep: !!this.BH.test });
    if (this.g.failed || !this.def) {
      r.appendChild(el('div', 'pk-fail', '<h1>' + esc(this.world.name) + '</h1><p>' + (this.def ? 'This phone could not start the 3D view. Closing other apps or updating the browser usually helps.'
        : 'This world did not load. Check your connection and try again.') + '</p><a class="pk-go" href="/worlds">Back to the worlds</a>'));
      this.phase = 'failed';
      return this;
    }
    this.fx = new PK.FX(this.g);
    if (q === 'low') this.fx.k = 0.7; else if (q === 'tiny') this.fx.k = 0.5;
    this.ui = new PK.UI(r, this.g);
    this.input = new PK.Touch(this.canvas);
    PK.sound = PK.sound || (PK.Sound ? new PK.Sound() : silence());
    PK.sound.setMusic(this.set.music); PK.sound.setSfx(this.set.sfx);
    this.wipe = el('div', 'pk-wipe');
    for (var i = 0; i < 60; i++) { var b = el('i'); b.style.setProperty('--d', ((i % 6) + Math.floor(i / 6)) * 14 + 'ms'); this.wipe.appendChild(b); }
    r.appendChild(this.wipe);
    this.screen = el('div', 'pk-screen');
    r.appendChild(this.screen);
    r.style.setProperty('--w1', (this.world.colors || [])[0] || '#5b8cff');
    r.style.setProperty('--w2', (this.world.colors || [])[1] || '#8b6cff');
    r.style.setProperty('--w3', (this.world.colors || [])[2] || '#ffc845');

    this.ui.n.pause.addEventListener('click', function () { self.pause(); });
    global.addEventListener('resize', function () { self.resize(); });
    if (global.visualViewport) visualViewport.addEventListener('resize', function () { self.resize(); });
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) {
        if (self.phase === 'play' && !self.paused) self.pause();
        PK.sound.suspend();
        if (self.saveDirty && !self.net.off) { self.saveLater(); self.saveNow(); }     // it may never come back
      }
      else { self.last = 0; PK.sound.resume(); }
    });
    // sound may only start inside a touch
    ['pointerdown', 'touchend', 'keydown'].forEach(function (n) { global.addEventListener(n, function () { PK.sound.unlock(); }, { passive: true }); });
    global.addEventListener('keydown', function (e) {
      if (e.code === 'Escape' || e.code === 'KeyP') {
        if (self.ui.openSheets && self.ui.openSheets.length) self.ui.openSheets[self.ui.openSheets.length - 1].close();
        else if (self.phase === 'play') { if (self.paused) self.resume(); else self.pause(); }
      } else if (e.code === 'Enter' && self.run && self.run.over && !self.run.demo && !self.cardAway) self.again();
    });
    // nothing in here scrolls but the sheets: focus must not slide the stage
    r.addEventListener('scroll', function () { r.scrollTop = 0; r.scrollLeft = 0; });
    this.canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); self.lost(); });
    this.resize();
    if (this.set.quality === 'auto') this.watch = { t: 0, n: 0, bad: 0 };

    var first = this.BH.map && this.metaOf(this.BH.map).id === this.BH.map ? this.BH.map : (this.live && this.live.map) || (this.world.maps[0] || {}).id;
    this.flushQueue();
    this.title(first, true);
    this.beatT = 0;
    if (!this.BH.test) requestAnimationFrame(function tick(now) { requestAnimationFrame(tick); self.frame(now); });
    return this;
  };

  App.prototype.resize = function () {
    this.ui.resize();
    this.g.resize(this.root.clientWidth, this.root.clientHeight);
    if (this.run && this.run.inst.resize) this.run.inst.resize();
    var turned = this.def.orientation === 'portrait' && this.root.clientWidth > this.root.clientHeight && this.root.clientHeight < 480;
    this.root.classList.toggle('turn-me', turned);
    if (turned && this.phase === 'play' && !this.paused) this.pause();
  };
  App.prototype.lost = function () {
    if (this.phase === 'failed') return;
    this.phase = 'failed';
    this.root.appendChild(el('div', 'pk-fail', '<h1>Just a moment</h1><p>The phone needed its graphics back for something else.</p><button class="pk-go" onclick="location.reload()">Carry on</button>'));
  };

  // --------------------------------------------------------------- the clock
  App.prototype.frame = function (now) {
    var dt = this.last ? (now - this.last) / 1000 : 1 / 60;
    this.last = now;
    if (dt > 0.25) dt = 1 / 60;                 // the phone was elsewhere
    if (document.hidden || this.phase === 'failed') return;
    this.step(dt);
    this.draw(dt);
    this.judge(dt);
  };
  App.prototype.step = function (dt) {
    this.ui.newFrame();
    this.input.update(dt);
    var held = this.paused || (this.ui.choosing && this.phase === 'play');
    var moved = 0;
    if (this.run && !held) {
      try { moved = this.run.step(dt); }
      catch (e) { this.crash(e); }
    }
    if (!this.paused) { this.ui.update(dt); this.fx.update(moved); this.tw.update(dt); }
    if (this.run && this.run.over && !this.run.demo && !this.run.shown && !held) this.run.ending(dt);
    this.beat(dt);
    if (this.liveNode) this.tickLive(dt);
  };
  App.prototype.draw = function (dt) {
    var g = this.g;
    g.beginFrame(this.paused ? 0 : dt);
    if (this.run) { try { this.run.inst.draw(g); } catch (e) { this.crash(e); } }
    this.fx.solids(g);
    g.render();
  };
  App.prototype.crash = function (e) {
    console.error(e);
    if (this.BH.test) throw e;
    if (this.crashed) return;
    this.crashed = true;
    this.phase = 'failed';
    this.root.appendChild(el('div', 'pk-fail', '<h1>Oops!</h1><p>Something fell over. Your stars are safe.</p><button class="pk-go" onclick="location.reload()">Try again</button>'));
  };
  /* Too slow for too long?  Fewer pixels, then no shadows -- the play stays
     as it is.  Only ever down, and remembered for next time. */
  App.prototype.judge = function (dt) {
    var w = this.watch;
    if (!w || this.phase !== 'play' || this.paused) return;
    w.t += dt; w.n++;
    if (w.t < 1.6) return;
    var ms = w.t / w.n * 1000;
    w.t = 0; w.n = 0;
    w.bad = ms > 23.5 ? w.bad + 1 : 0;
    if (w.bad >= 2) {
      w.bad = 0;
      var i = PK.Gfx.LEVELS.indexOf(this.g.quality);
      if (i > 0) {
        this.g.setQuality(PK.Gfx.LEVELS[i - 1]);
        this.fx.k = [0.5, 0.7, 1, 1][i - 1];
        this.g.resize(this.root.clientWidth, this.root.clientHeight);
        store('quality', this.g.quality);
      }
    }
  };

  // --------------------------------------------------------------- the runs
  /* ``wait`` (optional) is handed the rest to do once the screen is covered,
     and calls it when it is ready */
  App.prototype.cover = function (then, wait) {
    var w = this.wipe, self = this;
    if (this.covering) return;
    if (this.BH.test || PK.device.calm()) { if (wait) wait(then); else then(); return; }
    this.covering = true;
    w.className = 'pk-wipe in';
    setTimeout(function () { if (wait) wait(behind); else behind(); }, 330);
    function behind() {
      then();
      // two frames for the new place to be drawn before it is shown
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        w.className = 'pk-wipe out';
        self.covering = false;
        setTimeout(function () { if (!self.covering) w.className = 'pk-wipe'; }, 460);
      }); });
    }
  };
  App.prototype.clear = function () {
    this.ui.closeSheets();
    if (this.run) { this.run.dispose(); this.run = null; }
    this.tw.clear();
    this.paused = false; this.cardAway = false;
    this.root.classList.remove('is-paused');
    this.screen.innerHTML = ''; this.screen.className = 'pk-screen'; this.liveNode = null;
  };
  /* the map playing itself, behind the title */
  App.prototype.nextDemo = function () {
    if (this.phase !== 'title') return;
    var self = this;
    this.cover(function () { if (self.phase !== 'title') return; if (self.run) self.run.dispose(); self.run = new Run(self, self.mapId, { demo: true }); });
  };

  App.prototype.start = function (mapId, o) {
    var self = this, info = this.net.off ? {} : null, waiting = null, go;
    o = o || {};
    if (this.blocked) { this.sorry(this.blocked); return; }
    if (this.covering) return;
    mapId = mapId || this.mapId;
    this.fullscreen();
    PK.sound.unlock();
    go = this.goes = (this.goes || 0) + 1;
    function answered(r) { if (!info) { info = r; if (waiting) waiting(); } }
    if (!info) {
      // the round trip hides under the wipe, and a slow one never holds the start up
      var t = setTimeout(function () { answered({}); }, 1300);
      this.net.call('/api/pocket/start', { world: this.world.id, map: mapId }).then(function (r) {
        clearTimeout(t);
        if (r.live) self.live = r.live;
        if (r.status === 401) { location.href = '/login?next=/' + self.world.id; return; }
        if (r.status === 403) { if (info) self.sorry(r.error); else answered({ sorry: r.error || '' }); return; }
        if (info) { if (r.run && go === self.goes) self.token = r.run; return; }   // late: only the token matters now
        answered(r.ok ? r : {});
      });
    }
    this.cover(function () {
      if (info.sorry !== undefined) { self.sorry(info.sorry); return; }
      self.clear();
      self.mapId = mapId; self.phase = 'play'; PK.device.idle = false; self.token = info.run || '';
      if (info.cast) self.cast = info.cast;
      self.root.setAttribute('data-phase', 'play');
      var meta = self.metaOf(mapId);
      self.ui.reset(meta.stars);
      self.ui.show(true);
      self.run = new Run(self, mapId, { seed: o.seed !== undefined ? o.seed : info.seed, daily: info.daily, ghosts: info.ghosts, opts: o.opts });
      self.music(self.run.ctx.map, 1);
      self.ui.banner(meta.name, meta.twist);
      if (self.run.inst.start) self.run.inst.start();
      self.wake();
    }, function (then) { if (info) then(); else waiting = then; });
  };
  App.prototype.music = function (map, k) {
    if (map.music) PK.sound.music(map.music, { fade: 0.8 });
    PK.sound.intensity(k === undefined ? 1 : k);
    PK.sound.lowpass(0);
  };
  App.prototype.again = function () { this.start(this.mapId); };

  App.prototype.pause = function () {
    if (this.phase !== 'play' || this.paused || (this.run && this.run.over)) return;
    var self = this;
    this.paused = true;
    this.input.letGo();
    if (this.run.inst.pause) this.run.inst.pause();
    PK.sound.lowpass(0.8); PK.sound.play('ui');
    this.root.classList.add('is-paused');
    var meta = this.metaOf(this.mapId), p = this.progressOf(this.mapId);
    var s = this.screen;
    s.className = 'pk-screen pause';
    s.innerHTML = '<div class="pk-pause" data-ui role="dialog" aria-label="Paused"><p class="eyebrow">' + esc(this.world.name) + '</p><h2>' + esc(meta.name) + '</h2>' + starRow(p.stars) +
      '<button class="pk-go" data-a="resume">' + icon('play') + 'Resume</button>' +
      '<div class="two"><button class="pk-alt" data-a="again">' + icon('again') + 'Restart</button><button class="pk-alt" data-a="how">' + icon('help') + 'How to</button></div>' +
      this.toggles() + '<button class="pk-alt quiet" data-a="title">' + icon('back') + 'Leave this map</button></div>';
    this.wire(s);
    void self;
  };
  App.prototype.resume = function () {
    if (!this.paused) return;
    this.paused = false;
    this.last = 0;
    this.screen.innerHTML = ''; this.screen.className = 'pk-screen';
    this.root.classList.remove('is-paused');
    PK.sound.lowpass(0);
    if (this.run && this.run.inst.resume) this.run.inst.resume();
  };

  function starRow(n, cls) {
    var h = '<div class="pk-stars ' + (cls || '') + '" aria-label="' + (n || 0) + ' of 3 stars">';
    for (var i = 0; i < 3; i++) h += '<b class="' + (i < n ? 'on' : '') + '">' + icon('star') + '</b>';
    return h + '</div>';
  }
  App.prototype.toggles = function () {
    var s = this.set;
    function t(a, on, i, label) { return '<button class="pk-tog' + (on ? ' on' : '') + '" data-a="' + a + '" aria-pressed="' + !!on + '">' + icon(i) + '<span>' + label + '</span></button>'; }
    return '<div class="pk-togs">' + t('music', s.music > 0, 'music', 'Music') + t('sfx', s.sfx > 0, s.sfx > 0 ? 'sound' : 'mute', 'Sound') +
      (navigator.vibrate ? t('haptics', s.haptics, 'buzz', 'Buzz') : '') + t('quality', s.quality === 'auto' || s.quality === 'high', 'eye', s.quality === 'auto' ? 'Auto' : s.quality === 'high' ? 'Best' : 'Light') + '</div>';
  };
  App.prototype.wire = function (node) {
    var self = this;
    node.querySelectorAll('[data-a]').forEach(function (b) {
      b.addEventListener('click', function () { self.act(b.getAttribute('data-a'), b); });
    });
  };
  App.prototype.act = function (a, b) {
    var s = this.set, self = this;
    // a thumb still drumming on the game as the card comes up has not chosen anything yet
    if (this.phase === 'over' && a !== 'again' && performance.now() - this.cardAt < 420) return;
    if (a !== 'resume') PK.sound.play('ui');
    PK.device.buzz(6);
    if (a === 'resume') this.resume();
    else if (a === 'again') this.again();
    else if (a === 'play') this.start(this.mapId);
    else if (a === 'title') this.cover(function () { self.title(self.mapId); });
    else if (a === 'exit') { if (document.fullscreenElement) document.exitFullscreen().catch(function () {}); location.href = this.BH.back || '/worlds'; }
    else if (a === 'maps') this.mapSheet();
    else if (a === 'scores') this.scoreSheet();
    else if (a === 'how') this.howSheet();
    else if (a === 'settings') this.settingsSheet();
    else if (a === 'next') this.start(this.nextMap());
    else if (a === 'prevmap' || a === 'nextmap') this.flick(a === 'nextmap' ? 1 : -1);
    else if (a === 'music') { s.music = s.music > 0 ? 0 : 0.7; PK.sound.setMusic(s.music); }
    else if (a === 'sfx') { s.sfx = s.sfx > 0 ? 0 : 0.9; PK.sound.setSfx(s.sfx); }
    else if (a === 'haptics') { s.haptics = !s.haptics; PK.device.muteHaptics = !s.haptics; PK.device.buzz(20); }
    else if (a === 'quality') {
      s.quality = s.quality === 'auto' ? 'high' : s.quality === 'high' ? 'low' : 'auto';
      this.watch = s.quality === 'auto' ? { t: 0, n: 0, bad: 0 } : null;
      this.g.setQuality(s.quality === 'auto' ? 'high' : s.quality); this.g.resize(this.root.clientWidth, this.root.clientHeight);
    }
    if (/^(music|sfx|haptics|quality)$/.test(a)) {
      store('settings', s);
      var box = b.closest('.pk-togs'), fresh = el('div', '', this.toggles()).firstChild;
      box.replaceWith(fresh);
      this.wire(fresh);
    }
  };

  // --------------------------------------------------------------- the title
  App.prototype.title = function (mapId, quick) {
    var self = this;
    this.clear();
    this.phase = 'title'; this.mapId = mapId; PK.device.idle = true;
    this.root.setAttribute('data-phase', 'title');
    this.ui.reset(); this.ui.show(false);
    this.run = new Run(this, mapId, { demo: true });
    this.music(this.run.ctx.map, 0.35);
    var s = this.screen;
    s.className = 'pk-screen title' + (quick ? ' first' : '');
    var menu = (this.def.menu || []).map(function (m, i) { return '<button class="pk-tool" data-m="' + i + '">' + icon(m.icon) + '<span>' + esc(m.label) + '</span></button>'; }).join('');
    s.innerHTML = '<div class="pk-logo"><button class="pk-round out" data-a="exit" aria-label="Leave">' + icon('back') + '</button><h1>' + word(this.world.name) + '</h1><p>' + esc(this.world.tagline) + '</p></div>' +
      '<div class="pk-foot" data-ui><div class="pk-mapcard" data-n="card"></div>' +
      '<button class="pk-go big" data-a="play">' + icon('play') + '<span>Play</span></button>' +
      '<nav class="pk-tools"><button class="pk-tool" data-a="maps">' + icon('maps') + '<span>Maps</span></button><button class="pk-tool" data-a="scores">' + icon('trophy') + '<span>Scores</span></button>' + menu +
      '<button class="pk-tool" data-a="how">' + icon('help') + '<span>How to</span></button><button class="pk-tool" data-a="settings">' + icon('gear') + '<span>Settings</span></button></nav></div>';
    this.wire(s);
    s.querySelectorAll('[data-m]').forEach(function (b) {
      b.addEventListener('click', function () { PK.sound.play('ui'); self.def.menu[+b.getAttribute('data-m')].open(self); });
    });
    this.card();
    // a tap anywhere on the picture plays too, and a sideways flick changes the map
    this.input.on('tap', function (f) { if (self.phase === 'title' && !/^auto/.test(f.id)) self.start(self.mapId); });
    this.input.on('swipe', function (d, f) { if (self.phase === 'title' && !/^auto/.test(f.id) && (d === 'left' || d === 'right')) self.flick(d === 'left' ? 1 : -1); });
  };
  /* the world's name in fat plastic letters, a line per word when it is long */
  function word(name) {
    return name.split(' ').map(function (w, k) {
      return '<span class="w">' + w.split('').map(function (c, i) { return '<b style="--i:' + (k * 4 + i) + '">' + esc(c) + '</b>'; }).join('') + '</span>';
    }).join(' ');
  }
  App.prototype.card = function () {
    var m = this.metaOf(this.mapId), p = this.progressOf(this.mapId), box = this.screen.querySelector('[data-n="card"]');
    if (!box) return;
    var i = this.world.maps.indexOf(m), n = this.world.maps.length, live = this.live && this.live.map === m.id;
    box.innerHTML = '<button class="arr" data-a="prevmap" aria-label="Previous map">' + icon('back') + '</button><div class="in"><div class="pic"' + (m.img ? ' style="background-image:url(\'' + esc(m.img) + '\')"' : '') + '>' +
      (live ? '<span class="live">' + icon('live') + 'Live <i data-n="live"></i></span>' : '<span class="num">' + (i + 1) + ' / ' + n + '</span>') +
      (p.secret ? '<span class="gold" title="Golden Nooger found">' + icon('noog') + '</span>' : '') + '</div>' +
      '<div class="txt"><h2>' + esc(m.name) + '</h2><p>' + esc(m.twist || m.blurb || '') + '</p><div class="row">' + starRow(p.stars) + '<span class="best">' + (p.best ? 'Best <b>' + PK.comma(p.best) + '</b>' : 'Not played yet') + '</span></div></div></div>' +
      '<button class="arr" data-a="nextmap" aria-label="Next map">' + icon('next') + '</button>';
    this.liveNode = box.querySelector('[data-n="live"]');
    this.wire(box);
    this.tickLive(0);
  };
  App.prototype.tickLive = function () {
    if (!this.liveNode || !this.live) return;
    var left = this.live.ends - Date.now() / 1000 + (this.live.skew || 0), t = left > 0 ? PK.clock(left) : '';
    if (this.liveNode.textContent !== t) this.liveNode.textContent = t;
    if (left < -1) { this.liveNode = null; this.live = null; }
  };
  App.prototype.flick = function (by) {
    var l = this.world.maps, i = PK.mod(l.indexOf(this.metaOf(this.mapId)) + by, l.length), self = this;
    if (this.covering) return;
    PK.sound.play('swipe');
    this.cover(function () {
      if (self.run) self.run.dispose();
      self.title(l[i].id, true);
    });
  };
  /* what to play next: the first map without its three stars after this one */
  App.prototype.nextMap = function () {
    var l = this.world.maps, at = l.indexOf(this.metaOf(this.mapId));
    for (var i = 1; i < l.length; i++) { var m = l[(at + i) % l.length]; if ((this.progressOf(m.id).stars || 0) < 3) return m.id; }
    return l[(at + 1) % l.length].id;
  };

  // -------------------------------------------------------------- the sheets
  App.prototype.mapSheet = function () {
    var self = this, total = this.starTotal(), n = this.world.maps.length, gold = 0;
    this.world.maps.forEach(function (m) { if (self.progressOf(m.id).secret) gold++; });
    var h = '<div class="pk-maps">';
    this.world.maps.forEach(function (m, i) {
      var p = self.progressOf(m.id), live = self.live && self.live.map === m.id;
      h += '<button class="pk-map' + (m.id === self.mapId ? ' on' : '') + (live ? ' live' : '') + '" data-map="' + esc(m.id) + '" style="--i:' + (i % 8) + '"><span class="pic"' + (m.img ? ' style="background-image:url(\'' + esc(m.img) + '\')"' : '') + '>' +
        (live ? '<em>' + icon('live') + 'Live</em>' : (!p.plays ? '<em class="new">New</em>' : '')) + (p.secret ? '<span class="gold">' + icon('noog') + '</span>' : '') + '</span><b>' + esc(m.name) + '</b>' + starRow(p.stars, 'sm') +
        '<small>' + (p.best ? PK.comma(p.best) : '\u2013') + '</small></button>';
    });
    h += '</div>';
    var s = this.ui.sheet({ title: 'Maps', html: h, cls: 'tall', head: '<span class="pk-tally">' + icon('star') + total + '/' + n * 3 + '</span><span class="pk-tally gold">' + icon('noog') + gold + '/' + n + '</span>' });
    s.body.querySelectorAll('[data-map]').forEach(function (b) {
      b.addEventListener('click', function () {
        PK.sound.play('ok');
        var id = b.getAttribute('data-map');
        s.close(true);
        if (self.phase === 'title' && id !== self.mapId) self.cover(function () { self.title(id, true); });
        else self.start(id);
      });
    });
    var on = s.body.querySelector('.pk-map.on');
    if (on) s.body.scrollTop = on.offsetTop - s.body.clientHeight / 2 + on.offsetHeight / 2;
  };
  App.prototype.howSheet = function () {
    var h = '<div class="pk-how">';
    (this.def.howto || []).forEach(function (st) {
      h += '<div class="step"><div class="demo"><div class="pk-coach still g-' + st.g + '"><div class="path"></div><div class="hand">' + HAND + '</div></div></div><p>' + esc(st.text) + (st.sub ? '<small>' + esc(st.sub) + '</small>' : '') + '</p></div>';
    });
    var m = this.metaOf(this.mapId);
    h += '</div>' + (m.twist ? '<div class="pk-twist"><b>' + esc(m.name) + '</b><p>' + esc(m.twist) + '</p></div>' : '') + '<div class="pk-twist gold"><b>' + icon('noog') + 'Golden Noogers</b><p>One is hidden in every map. Look where nobody looks.</p></div>';
    this.ui.sheet({ title: 'How to play', html: h });
  };
  var HAND = (function () { return '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M24 58c-7-5-13-14-15.500-20.500-1-2.700.4-4.900 2.600-5.300 2.200-.4 4 .8 5.500 3L20 40V12.500C20 9.500 22 8 24.200 8s4.200 1.500 4.200 4.500V28c.3-2.400 2-3.700 4.200-3.700s4 1.500 4.100 4c.5-2 2.100-3.200 4.200-3.200 2.300 0 4 1.600 4 4.200.7-1.500 2-2.300 3.700-2.300 2.300 0 3.900 1.700 3.900 4.300V42c0 7-2.500 12-6.500 16z" fill="#fff" stroke="#1b2440" stroke-width="3" stroke-linejoin="round"/></svg>'; })();
  App.prototype.settingsSheet = function () {
    var s = this.ui.sheet({ title: 'Settings', html: this.toggles() + '<p class="pk-note">Scores, stars and secrets are kept on your account, so they follow you to any phone or tablet you sign in on.</p>' });
    this.wire(s.body);
  };
  App.prototype.scoreSheet = function () {
    var self = this, scope = 'friends', m = this.metaOf(this.mapId);
    var s = this.ui.sheet({ title: m.name, cls: 'tall', html: '<div class="pk-tabs" role="tablist"><button class="on" data-s="friends">' + icon('friends') + 'Friends</button><button data-s="today">' + icon('clock') + 'Today</button><button data-s="all">' + icon('globe') + 'Everyone</button></div><div class="pk-board"></div>' });
    var board = s.body.querySelector('.pk-board');
    function load() {
      board.innerHTML = '<p class="pk-wait"><i></i><i></i><i></i></p>';
      self.net.call('/api/pocket/scores?world=' + self.world.id + '&map=' + self.mapId + '&scope=' + scope, null, 'GET').then(function (r) {
        if (!r.ok) { board.innerHTML = '<p class="pk-note">The boards are out of reach right now. Your best here is <b>' + PK.comma(self.progressOf(self.mapId).best) + '</b>.</p>'; return; }
        if (!r.rows.length) { board.innerHTML = '<p class="pk-note">' + (scope === 'friends' ? 'None of your friends has a score here yet. Set one for them to chase!' : 'Nobody has a score here yet. Be the first!') + '</p>'; return; }
        board.innerHTML = r.rows.map(function (q, i) {
          return '<div class="line' + (q.me ? ' me' : '') + '" style="--i:' + Math.min(i, 12) + '"><i class="p p' + q.place + '">' + (q.place === 1 ? icon('crown') : q.place) + '</i><b>' + esc(q.name) + '</b>' + starRow(q.stars, 'sm') + '<span>' + PK.comma(q.score) + '</span></div>';
        }).join('') + (r.me && !r.rows.some(function (q) { return q.me; }) ? '<div class="line me far"><i class="p">' + r.me.place + '</i><b>' + esc(r.me.name) + '</b>' + starRow(r.me.stars, 'sm') + '<span>' + PK.comma(r.me.score) + '</span></div>' : '');
      });
    }
    s.body.querySelectorAll('[data-s]').forEach(function (b) {
      b.addEventListener('click', function () {
        PK.sound.play('ui');
        scope = b.getAttribute('data-s');
        s.body.querySelectorAll('[data-s]').forEach(function (x) { x.classList.toggle('on', x === b); });
        load();
      });
    });
    load();
  };

  // ------------------------------------------------------------- the results
  /* while the ending plays: Again, already under the thumb */
  App.prototype.early = function () {
    var s = this.screen;
    s.className = 'pk-screen early';
    s.innerHTML = '<div class="pk-early" data-ui><button class="pk-go" data-a="again">' + icon('again') + 'Again</button></div>';
    this.wire(s);
  };
  App.prototype.results = function (run) {
    if (run !== this.run || run.shown) return;
    run.shown = true;
    var r = run.result, c = run.ctx, meta = this.metaOf(run.mapId), self = this, score = c.score;
    var was = run.was, stars = starsFor(score, meta.stars), best = score > was.best;
    this.phase = 'over'; this.cardAt = performance.now();
    this.root.setAttribute('data-phase', 'over');
    this.ui.show(false);
    PK.sound.intensity(0.35);
    var next = meta.stars && stars < 3 ? meta.stars[stars] - score : 0;
    var s = this.screen, more = (r.actions || []).slice(0, 2);
    s.className = 'pk-screen over';
    s.innerHTML = '<div class="pk-over" data-ui role="dialog" aria-label="Results"><p class="eyebrow">' + esc(meta.name) + '</p><h2>' + esc(r.title || (stars === 3 ? 'Brilliant!' : stars === 2 ? 'Great run!' : stars === 1 ? 'Nice one!' : 'So close!')) + '</h2>' +
      '<div class="pk-tot"><div class="pk-bigstars"><b>' + icon('star') + '</b><b>' + icon('star') + '</b><b>' + icon('star') + '</b></div>' +
      '<div class="pk-final"><span data-n="num">0</span>' + (best && score > 0 ? '<em class="rec">New best!</em>' : (was.best ? '<small>Best ' + PK.comma(was.best) + '</small>' : '')) + '</div></div>' +
      (next > 0 ? '<p class="pk-goal">' + icon('star') + '<span><b>' + PK.comma(next) + '</b> more for ' + ['your first star', 'two stars', 'all three stars'][stars] + '</span></p>' : '') +
      (r.lines && r.lines.length ? '<dl class="pk-facts">' + r.lines.slice(0, 4).map(function (l, i) { return '<div style="--i:' + i + '"><dt>' + esc(l[0]) + '</dt><dd>' + esc(l[1]) + '</dd></div>'; }).join('') + '</dl>' : '') +
      '<div class="pk-rank" data-n="rank" hidden></div><div class="pk-earned" data-n="earned"></div>' +
      '<div class="pk-dock"><div class="acts"><button class="pk-go" data-a="again">' + icon('again') + 'Again</button><button class="pk-alt" data-a="next"><span>Next map</span>' + icon('next') + '</button></div>' +
      '<nav class="pk-tools">' + more.map(function (m, i) { return '<button class="pk-tool more" data-x="' + i + '">' + icon(m.icon || 'spark') + '<span>' + esc(m.label) + '</span></button>'; }).join('') +
      '<button class="pk-tool" data-a="maps">' + icon('maps') + '<span>Maps</span></button><button class="pk-tool" data-a="scores">' + icon('trophy') + '<span>Scores</span></button><button class="pk-tool" data-a="title">' + icon('home') + '<span>Title</span></button></nav></div></div>';
    this.wire(s);
    s.querySelectorAll('[data-x]').forEach(function (b) {
      b.addEventListener('click', function () { if (performance.now() - self.cardAt > 420) { PK.sound.play('ui'); more[+b.getAttribute('data-x')].run(); } });
    });
    var nodes = s.querySelectorAll('.pk-bigstars b'), num = s.querySelector('[data-n="num"]'), tw = this.tw;
    // the picture slides into what the card leaves free
    this.lift(r.lift === undefined ? 1 : r.lift);
    // the stars land one by one; the buttons are live from the first frame
    function star(i) { nodes[i].classList.add('on'); PK.sound.play('star', { step: i + 1 }); PK.device.buzz(20 + i * 12); }
    for (var i = 0; i < stars; i++) tw.after(0.35 + i * 0.34, star.bind(null, i));
    tw.run(0.35 + stars * 0.3, function (k2) { num.textContent = PK.comma(score * k2); }, 'outCubic', null, 0.2);
    tw.after(0.5 + stars * 0.34, function () {
      if (best && score > 0) { PK.sound.play('record'); self.root.classList.add('is-record'); setTimeout(function () { self.root.classList.remove('is-record'); }, 1600); }
      else PK.sound.stinger(stars ? 'win' : 'lose');
      self.showReply(run);
    });
    this.showReply(run);
  };
  App.prototype.lift = function (k) {
    var card = this.screen.firstChild, W = this.root.clientWidth, H = this.root.clientHeight, cam = this.g.cam;
    var to = this.root.classList.contains('is-wide') ? [-k * PK.clamp01(card.offsetWidth / W), 0] : [0, k * PK.clamp01(card.offsetHeight / H) * 0.94], from = cam.lift.slice();
    this.tw.run(0.55, function (q) { cam.lift[0] = PK.lerp(from[0], to[0], q); cam.lift[1] = PK.lerp(from[1], to[1], q); }, 'inOutCubic');
  };
  /* the results card out of the way (something in the ending is being played
     with), and back as it was */
  App.prototype.card = function (on) {
    if (this.phase !== 'over' || !this.run || !this.run.shown || on === !this.cardAway) return;
    this.cardAway = !on;
    this.cardAt = performance.now();
    this.screen.classList.toggle('away', !on);
    var r = this.run.result;
    this.lift(on ? (r.lift === undefined ? 1 : r.lift) : 0);
    if (on) this.ui.show(false);
  };
  function starsFor(score, goals) {
    var n = 0;
    (goals || []).forEach(function (g) { if (score >= g) n++; });
    return n;
  }
  PK.starsFor = starsFor;

  App.prototype.showReply = function (run) {
    var a = run.reply, s = this.screen;
    if (!a || !run.shown || run !== this.run) return;
    var box = s.querySelector('[data-n="rank"]'), f = a.rank && a.rank.friends, w = a.rank && a.rank.world, t = '';
    if (f && f.of > 1) {
      t = icon('friends') + '<span><b>#' + f.place + '</b> of ' + f.of + ' friends' + (f.next ? ' \u2013 ' + PK.comma(f.next.score - Math.max(run.ctx.score, f.mine || 0)) + ' to pass <b>' + esc(f.next.name) + '</b>' : ' \u2013 top of the board!') + '</span>';
    } else if (w && w.of > 1) t = icon('globe') + '<span><b>#' + PK.comma(w.place) + '</b> of ' + PK.comma(w.of) + ' on this map</span>';
    if (box && t && box.hidden) { box.innerHTML = t; box.hidden = false; }
    var e = s.querySelector('[data-n="earned"]');
    if (e && !e.children.length) {
      (a.badges || []).forEach(function (b, i) {
        var d = el('div', 'pk-badge', '<span class="med" style="--c:' + esc(b.color || '#ffc845') + '">' + icon('trophy') + '</span><span><b>' + esc(b.title) + '</b><small>' + esc(b.body || '') + '</small></span>');
        d.style.setProperty('--i', i);
        e.appendChild(d);
      });
      if ((a.badges || []).length) PK.sound.play('reveal');
    }
  };

  // ------------------------------------------------------------- the server
  /* A finished run: booked on this phone at once, and told to the server. */
  App.prototype.send = function (run) {
    var p = this.progressOf(run.mapId), c = run.ctx, meta = this.metaOf(run.mapId), self = this;
    run.was = { best: p.best || 0, stars: p.stars || 0 };
    var stars = starsFor(c.score, meta.stars);
    p.plays = (p.plays || 0) + 1;
    p.best = Math.max(p.best || 0, c.score);
    p.stars = Math.max(p.stars || 0, stars);
    if (run.secretFound) p.secret = 1;
    var body = { world: this.world.id, map: run.mapId, run: this.token, score: c.score, won: run.result.won === undefined ? stars > 0 : !!run.result.won, seconds: Math.round(run.time),
                 stats: run.stats, secret: !!run.secretFound, trace: String(c.trace || '').slice(0, 6000), save: this.saveDirty ? this.save : undefined };
    run.sent = body;
    if (this.net.off) return;
    this.saveDirty = false;
    this.net.call('/api/pocket/finish', body).then(function (r) {
      if (r.ok) {
        if (body.save) store(self.keys.save, null);
        run.reply = r;
        if (r.progress) { p.best = Math.max(p.best, r.progress.best || 0); p.stars = Math.max(p.stars, r.progress.stars || 0); }
        self.showReply(run);
      } else if (r.offline || r.status >= 500) {
        var q = store(self.keys.queue) || [];
        if (body.save) { delete body.save; self.saveLater(); }
        q.push(body);
        store(self.keys.queue, q.slice(-12));
      }
    });
  };
  /* The map's Golden Nooger turned up while the ending was playing, after the
     score had gone: the same run is handed in once more with it on.  The
     server books nothing twice, whichever of the two gets there first. */
  App.prototype.sendSecret = function (run) {
    var b = run.sent, q;
    if (!b || this.net.off) return;
    b.secret = true;                            // (if the first is still waiting in the queue, that is this one)
    q = store(this.keys.queue) || [];
    if (q.some(function (x) { return x.run && x.run === b.run; })) {
      q.forEach(function (x) { if (x.run === b.run) x.secret = true; });
      store(this.keys.queue, q);
      return;
    }
    var again = {}, self = this;
    for (var k in b) if (k !== 'save') again[k] = b[k];
    this.net.call('/api/pocket/finish', again).then(function (r) {
      if (r.ok || (!r.offline && r.status < 500)) return;
      var l = store(self.keys.queue) || [];
      l.push(again);
      store(self.keys.queue, l.slice(-12));
    });
  };
  /* the server is out of reach: the save waits in the phone, with its time on it */
  App.prototype.saveLater = function () {
    this.saveDirty = true;
    store(this.keys.save, { at: Math.floor(Date.now() / 1000 - this.skew), save: this.save });
  };
  App.prototype.flushQueue = function () {
    if (this.net.off) return;
    if (this.saveDirty) this.saveSoon();
    var q = store(this.keys.queue);
    if (!q || !q.length) return;
    var self = this;
    store(this.keys.queue, []);
    q.forEach(function (b) { b.late = true; self.net.call('/api/pocket/finish', b); });
  };
  App.prototype.saveSoon = function () {
    var self = this;
    this.saveDirty = true;
    if (this.saveT || this.net.off) return;
    this.saveT = setTimeout(function () { self.saveT = 0; self.saveNow(); }, 2500);
  };
  App.prototype.saveNow = function () {
    if (!this.saveDirty || this.net.off) return;
    this.saveDirty = false;
    var self = this;
    this.net.call('/api/pocket/save', { world: this.world.id, save: this.save }).then(function (r) { if (r.ok) store(self.keys.save, null); else if (r.offline || r.status >= 500) self.saveLater(); });
  };
  /* "still here": presence, play time and a family's rules */
  App.prototype.beat = function (dt) {
    if (this.net.off || this.phase === 'boot') return;
    this.beatT -= dt;
    if (this.beatT > 0) return;
    this.beatT = 8;
    var self = this;
    this.net.call('/api/pocket/beat', { world: this.world.id, map: this.mapId, state: this.phase === 'play' && !this.paused ? 'playing' : 'menu' }).then(function (r) {
      if (!r.ok) { if (r.status === 401) location.href = '/login?next=/' + self.world.id; return; }
      if (r.now) { self.skew = Date.now() / 1000 - r.now; if (r.live) { self.live = r.live; self.live.skew = self.skew; } }
      (r.notices || []).forEach(function (t) { self.ui.toast(t, { icon: 'clock', hold: 5 }); self.ui.show(self.phase === 'play' || true); });
      if (r.kick) self.sorry(r.kick);
    });
  };
  /* the friendly end: play time is up, quiet hours, a paused account */
  App.prototype.sorry = function (text) {
    this.blocked = text || 'That is all for now.';
    this.clear();
    this.phase = 'blocked';
    this.root.setAttribute('data-phase', 'blocked');
    PK.sound.music(null, { fade: 1 });
    this.saveNow();
    var s = this.screen;
    s.className = 'pk-screen over blocked';
    s.innerHTML = '<div class="pk-over" data-ui role="alertdialog"><div class="pk-moon">' + icon('clock') + '</div><h2>Time for a break</h2><p class="pk-note">' + esc(this.blocked) + '</p><p class="pk-note">Your scores and stars are saved.</p><button class="pk-go" data-a="exit">' + icon('home') + 'Back to ' + esc(this.BH.site || 'NoogBlock') + '</button></div>';
    this.wire(s);
  };

  // ----------------------------------------------------------- phone manners
  App.prototype.fullscreen = function () {
    var d = document.documentElement;
    if (this.BH.test || this.triedFull || !global.matchMedia('(pointer: coarse)').matches || !d.requestFullscreen || /iPhone|iPad|iPod/.test(navigator.userAgent)) return;
    this.triedFull = true;
    var def = this.def;
    try {
      d.requestFullscreen({ navigationUI: 'hide' }).then(function () {
        if (def.orientation === 'portrait' && screen.orientation && screen.orientation.lock) screen.orientation.lock('portrait').catch(function () {});
      }, function () {});
    } catch (e) { /* not here */ }
  };
  App.prototype.wake = function () {
    var self = this;
    if (this.wakeLock || !navigator.wakeLock || this.BH.test) return;
    navigator.wakeLock.request('screen').then(function (l) { self.wakeLock = l; l.addEventListener('release', function () { self.wakeLock = null; }); }, function () {});
  };

  // --------------------------------------------------------------- the tests
  /* Drive a world without a clock:  app.test.run(map, {seconds, auto, seed})
     steps the game as fast as it will go and says how it went. */
  Object.defineProperty(App.prototype, 'test', { get: function () {
    var app = this;
    return {
      play: function (map, o) {
        o = o || {};
        app.clear();
        app.mapId = map; app.phase = 'play';
        app.root.setAttribute('data-phase', 'play');
        app.ui.reset(app.metaOf(map).stars); app.ui.show(true);
        app.autoplay = o.auto !== false;
        app.run = new Run(app, map, { seed: o.seed === undefined ? 7 : o.seed, daily: o.daily || 7, opts: o.opts, ghosts: o.ghosts });
        if (app.run.inst.start) app.run.inst.start();
        return app.run;
      },
      step: function (sec, dt) { dt = dt || 1 / 60; for (var t = 0; t < sec; t += dt) { app.step(dt); if (app.run && app.run.over && !app.run.linger) { app.run.linger = 1; } } return app.run ? app.run.ctx.score : 0; },
      draw: function () { app.draw(1 / 60); return app.g.stats; },
      run: function (map, o) {
        o = o || {};
        var run = this.play(map, o), dt = o.dt || 1 / 60, max = o.seconds || 120, t0 = performance.now(), slowest = 0;
        while (run.time < max && !run.over) {
          var a = performance.now();
          app.step(dt);
          slowest = Math.max(slowest, performance.now() - a);
          if (o.each) o.each(run);
        }
        return { map: map, score: run.ctx.score, stars: starsFor(run.ctx.score, app.metaOf(map).stars), over: run.over, won: run.result && run.result.won, seconds: +run.time.toFixed(1),
                 secret: run.secretFound, cpu: +((performance.now() - t0) / Math.max(1, run.time * 60)).toFixed(3), slowest: +slowest.toFixed(1), lines: run.result && run.result.lines };
      }
    };
  } });

  /* the demo behind the title keeps the band and loses the noises */
  function hush(sound) {
    var q = Object.create(sound), z = function () {};
    q.play = q.stinger = q.duck = q.music = q.intensity = q.lowpass = z;
    q.loop = function () { return { set: z, stop: z }; };
    return q;
  }

  /* no sound module (or no Web Audio): everything quietly answers */
  function silence() {
    var z = function () {}, t0 = performance.now();
    return { unlock: z, play: z, loop: function () { return { set: z, stop: z }; }, register: z, music: z, intensity: z, duck: z, stinger: z, lowpass: z, setMusic: z, setSfx: z, suspend: z, resume: z,
             onBeat: function () { return z; }, onBar: function () { return z; }, songTime: function () { return (performance.now() - t0) / 1000; }, latency: 0, bpm: 120, beatLength: 0.5,
             get beat() { return (performance.now() - t0) / 500; } };
  }

  PK.App = App;
  PK.Run = Run;
})(typeof window !== 'undefined' ? window : globalThis);
