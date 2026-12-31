/* The Game View client: input, prediction, rendering and message handling. */
(function (global) {
  'use strict';

  var M = GLX.mat;
  var SEND_RATE = 1 / 20;

  function Client() {
    this.world = BH.world;
    this.avatar = BH.avatar;
    this.settings = Settings;
    this.canvas = document.getElementById('view');
    this.renderer = new Renderer(this.canvas, { antialias: true });
    if (this.renderer.failed) {
      document.getElementById('load-msg').innerHTML =
        'This browser could not start WebGL, so the game view cannot run.<br>' +
        '<a href="/worlds" style="color:#ffd95e">Back to the world browser</a>';
      return;
    }
    this.particles = new Particles(this.renderer.gl);
    this.audio = new GameAudio();
    this.audio.setVolume(Settings.volume);
    this.hud = new HUD(this);
    this.net = new Net(this.world.id, BH.instance);
    this.players = {};
    this.projectiles = {};
    // statuses, cooldowns, summons, turrets, strikes (game/gear.js)
    this.gear = global.Gear ? new Gear(this) : null;
    // everybody's pets, run on this client (static/js/game/pets.js)
    this.pets = global.PetWorld ? new PetWorld(this) : null;
    this.tracers = [];
    this.state = {};
    this.local = {
      pos: [0, 20, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, grounded: false,
      health: 100, alive: true, anim: 'idle'
    };
    this.myId = 0;
    this.myTeam = '';
    this.myPlot = null;
    this.coins = 0;
    this.slot = 0;
    /* Hands empty with a slot still chosen.  Keeping the slot is what lets
       the ammo count and the reload survive putting something away. */
    this.stowed = false;
    this.ammo = [0, 0, 0, 0, 0];
    this.reserve = [0, 0, 0, 0, 0];
    this.reloadUntil = 0;
    this.nextFire = 0;
    this.firing = false;
    this.thirdPerson = false;
    this.scoped = false;
    this.mouseGrabbed = false;
    this.paused = false;
    // Pointer-lock bookkeeping.  Esc is handled by the browser before the
    // page ever sees the key, so the lock going away *is* the Esc press --
    // see bindInput.
    this.releasedAt = 0;        // when we let the lock go on purpose
    this.escapedAt = 0;         // when a lock loss was read as an Esc press
    this.unlockTimer = 0;
    this.refocusTimer = 0;      // the second look, after a blur that was not one
    this.wantLock = false;      // we are trying to get the mouse back
    this.lockTries = 0;
    this.lockTimer = 0;
    this.kicked = false;
    this.keys = {};
    this.time = 0;
    this.accumulator = 0;
    this.sendTimer = 0;
    this.recoil = 0;
    this.bob = 0;
    this.respawnAt = 0;
    this.deadBy = '';
    this.extras = null;
    // Last Light's zombies, spectating and survival HUD (game/survival.js)
    this.survival = (this.world.mode === 'survival' && global.Survival)
      ? new global.Survival(this) : null;
    // an event world's areas, rounds, spectating and HUD (game/arena.js)
    this.arena = (this.world.engine === 'arena' && global.Arena)
      ? new global.Arena(this) : null;
    // a world's own client half when it is not an event world (Blackout
    // Relay's map rotation: static/js/worlds/blackout_relay.js), registered
    // as WorldPlugins[worldId] = function (client) { return { ...hooks } }
    // with any of: bind(net), onMap(map, first), draw(renderer, dt, time),
    // afterStep(local, dt) (the last word on where the body is, once it has
    // been walked) and jolt() (a shake of the view, as an event world's)
    var plugin = global.WorldPlugins && global.WorldPlugins[this.world.id];
    this.plugin = plugin ? (plugin(this) || null) : null;
    this.fps = 60;
    this.lastFrame = performance.now();
    this.applySettings();
    this.bindInput();
    this.bindNet();
    this.hud.setLoading(15, 'Requesting a slot on the game host...');
    var self = this;
    this.net.connect().then(function () {
      self.hud.setLoading(45, 'Connected -- waiting for the world...');
    }).catch(function (err) {
      document.getElementById('load-msg').innerHTML =
        (err && err.message ? err.message : 'Could not connect.') +
        '<br><a href="/worlds" style="color:#ffd95e">Back to the world browser</a>';
    });
    this.loop = this.loop.bind(this);
    requestAnimationFrame(this.loop);
  }

  // -------------------------------------------------------------- settings
  Client.prototype.applySettings = function () {
    this.renderer.renderScale = Settings.renderScale;
    this.renderer.far = Settings.viewDistance;
    this.renderer.resize();
    if (this.particles) this.particles.enabled = Settings.particles;
    if (this.audio) this.audio.setVolume(Settings.volume);
  };

  // ----------------------------------------------------------------- input
  Client.prototype.bindInput = function () {
    var self = this;
    var canvas = this.canvas;

    canvas.addEventListener('click', function () {
      if (self.paused || self.hud.chatOpen) return;
      // Fullscreen needs a user gesture, so it is requested on the same click
      // that grabs the mouse rather than on load.
      self.enterFullscreen();
      self.grabMouse();
      self.audio.resume();
    });

    /* Losing the pointer lock is not the same thing as wanting the game
       paused.  Alt-tabbing, hitting the Windows key or clicking another
       monitor releases the mouse cleanly and the round keeps running; only
       Esc opens the pause menu.  The overlay below tells the player how to
       get the mouse back.

       The catch is that the browser owns Esc while the pointer is locked: it
       swallows the keydown and releases the lock itself, which is why Esc
       used to need pressing twice -- the first press only freed the mouse.
       So an unlock we did not ask for, while the window still has focus, IS
       the Esc press, and it pauses.  A tab-away releases the lock too, but
       the window has lost focus by then, which is how the two are told
       apart. */
    document.addEventListener('pointerlockchange', function () {
      var locked = document.pointerLockElement === canvas;
      self.syncCursor();
      self.mouseGrabbed = locked;
      if (locked) {
        self.wantLock = false;
        self.lockTries = 0;
        clearTimeout(self.lockTimer);
        self.hud.showFocusHint(false);
        return;
      }
      self.firing = false;
      self.keys = {};
      if (performance.now() - self.releasedAt < 400) return;   // we did it
      /* Whether this was Esc or a tab-away is decided a beat later rather
         than right now: the blur and the pointerlockchange arrive in either
         order depending on the browser, so reading the focus flag on this
         very tick gets it wrong about half the time.  Once it has settled,
         still focused means Esc and focus gone means the window went away
         and the round carries on.

         What this used to ALSO require was that no blur had landed in the
         previous 600ms -- and that is the bug that made the first Esc do
         nothing.  Leaving fullscreen and a pointer lock together is itself
         a blur in Chrome, so the one gesture this is trying to recognise
         was the one guaranteed to fail the test.  The player got the "click
         to take the mouse back" hint instead of a pause menu, and pressing
         Esc again -- which now reaches the page, because the lock has gone
         -- was what finally opened it.

         Whether the window has focus NOW is the honest question, and the
         delay is there to make it answerable.  How long ago some blur
         happened is not: a blur the browser fired on its way out of
         fullscreen says nothing about where the player is. */
      clearTimeout(self.unlockTimer);
      self.unlockTimer = setTimeout(function () {
        if (self.paused || self.hud.chatOpen) return;
        if (document.pointerLockElement === canvas) return;
        if (self.hasWindowFocus()) {
          self.escapedAt = performance.now();
          self.setPaused(true);
          return;
        }
        /* Focus really is elsewhere, so this reads as a tab-away.  Look
           once more a moment later anyway: a fullscreen exit can leave the
           window briefly unfocused before handing focus straight back, and
           the cost of being wrong here is a player staring at a game that
           will not pause.  Nobody alt-tabs away and back inside half a
           second, so a window this short cannot mistake one for the other. */
        self.hud.showFocusHint(true);
        clearTimeout(self.refocusTimer);
        self.refocusTimer = setTimeout(function () {
          if (self.paused || self.hud.chatOpen) return;
          if (document.pointerLockElement === canvas) return;
          if (!self.hasWindowFocus()) return;
          self.hud.showFocusHint(false);
          self.escapedAt = performance.now();
          self.setPaused(true);
        }, 400);
      }, 180);
    });

    /* The browser refuses a fresh lock for about a second after the user
       pressed Esc, so a Resume that asks once lands on that cooldown and
       leaves the player staring at a free cursor.  Keep asking, backing off,
       and fall back to the "click to take the mouse back" hint. */
    /* Esc in the Game View leaves fullscreen as well as the pointer lock,
       and nothing here was listening for that.  The cursor state depends on
       whether the mouse is ours, so it is re-asserted whenever the browser
       changes the window out from under us -- including the case where it
       drops fullscreen without dropping the lock. */
    ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (name) {
      document.addEventListener(name, function () { self.syncCursor(); });
    });

    document.addEventListener('pointerlockerror', function () {
      // The lock was refused, so the mouse is the player's -- show it.
      self.syncCursor();
      if (!self.wantLock || self.paused || self.hud.chatOpen) return;
      if (self.lockTries >= 7) {
        self.wantLock = false;
        self.hud.showFocusHint(true);
        return;
      }
      var wait = 160 + self.lockTries * 180;
      self.lockTries += 1;
      clearTimeout(self.lockTimer);
      self.lockTimer = setTimeout(function () { self.grabMouse(true); }, wait);
    });

    document.addEventListener('mousemove', function (event) {
      if (document.pointerLockElement !== canvas) return;
      // Raw device deltas: movementX/Y before any browser smoothing, so the
      // aim tracks the hand 1:1.
      var raw = Settings.rawMouse !== false;
      var dx = raw && event.movementX !== undefined
        ? (event.mozMovementX !== undefined ? event.mozMovementX : event.movementX)
        : event.movementX;
      var dy = raw && event.movementY !== undefined
        ? (event.mozMovementY !== undefined ? event.mozMovementY : event.movementY)
        : event.movementY;
      var sens = Settings.sensitivity * 0.006 * self.aimScale();
      self.local.yaw -= (dx || 0) * sens;
      var pitchDelta = (dy || 0) * sens * (Settings.invertY ? -1 : 1);
      self.local.pitch = Math.max(-1.5, Math.min(1.5, self.local.pitch - pitchDelta));
    });

    document.addEventListener('mousedown', function (event) {
      if (self.paused || self.hud.chatOpen) return;
      if (document.pointerLockElement !== canvas) return;
      if (self.survival && self.survival.isWatching()) {
        // the dead (and the bunker's watchers) switch who they follow
        self.survival.cycle(event.button === 2 ? -1 : 1);
        return;
      }
      if (self.arena && self.arena.isWatching()) {
        self.arena.cycle(event.button === 2 ? -1 : 1);
        return;
      }
      if (event.button === 0) { self.firing = true; self.tryFire(); }
      // Right click is the secondary action: scope or use the held item if it
      // has one, otherwise it does exactly what E does.
      if (event.button === 2) { event.preventDefault(); self.secondary(true); }
    });
    document.addEventListener('mouseup', function (event) {
      if (event.button === 0) self.firing = false;
      if (event.button === 2) self.secondary(false);
    });
    canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });

    document.addEventListener('keydown', function (event) {
      if (self.hud.captureBind && self.hud.awaitingBind) {
        event.preventDefault();
        self.hud.captureBind(event.code);
        return;
      }
      // While the chat box is open every game binding is ignored so the
      // player can type freely.
      if (self.hud.chatOpen) {
        if (event.code === 'Escape') { self.hud.closeChat(); event.preventDefault(); }
        else if (event.code === 'Enter') { self.sendChat(); event.preventDefault(); }
        return;
      }
      var action = Settings.actionFor(event.code);
      if (event.code === 'Escape') {
        event.preventDefault();
        // The lock release for this very press already opened the menu (some
        // browsers deliver the keydown as well).  Toggling again here is what
        // used to slam the menu straight back shut.
        if (performance.now() - self.escapedAt < 500) return;
        self.setPaused(!self.paused);
        return;
      }
      if (self.paused) return;
      if (self.tools && event.code === 'Backquote') {
        event.preventDefault();
        if (!event.repeat) self.net.send({ t: 'admin', op: 'kit' });
        return;
      }
      if (action === 'scoreboard') { event.preventDefault(); self.hud.toggleScoreboard(true); return; }
      if (action === 'chat') { event.preventDefault(); self.hud.openChat(false); return; }
      if (action === 'teamchat') { event.preventDefault(); self.hud.openChat(true); return; }
      if (action === 'camera') { event.preventDefault(); self.toggleCamera(); return; }
      if (action === 'reload') {
        if (self.arena && self.arena.reloadDown()) return;
        self.net.send({ t: 'reload' });
        return;
      }
      if (action === 'interact') {
        if (self.survival) { self.survival.useDown(event.repeat); return; }
        if (self.arena) { self.arena.useDown(event.repeat); return; }
        self.interact();
        return;
      }
      if (self.survival && event.code === 'KeyF' && !event.repeat &&
          self.survival.inLobby() && self.local.alive) {
        self.survival.lobbyWatch = !self.survival.lobbyWatch;
        return;
      }
      if (action && action.indexOf('slot') === 0) {
        self.selectSlot(parseInt(action.slice(4), 10) - 1);
        return;
      }
      if (action) { self.keys[action] = true; event.preventDefault(); }
      if (event.code === 'Enter' && !self.local.alive) self.net.send({ t: 'respawn' });
    });

    document.addEventListener('keyup', function (event) {
      var action = Settings.actionFor(event.code);
      if (action === 'scoreboard') { self.hud.toggleScoreboard(false); return; }
      if (action === 'interact' && self.survival) { self.survival.useUp(); return; }
      if (action === 'interact' && self.arena) { self.arena.useUp(); return; }
      if (action) self.keys[action] = false;
    });

    // Tabbing away releases the keys so the character does not run on, but
    // the match keeps going and the game stays unpaused.  Nothing is stamped
    // here any more: a blur is a moment, and what the pause decision needs is
    // whether the window has focus once things have settled, which
    // hasWindowFocus asks directly.
    window.addEventListener('blur', function () {
      self.keys = {};
      self.firing = false;
    });
    window.addEventListener('focus', function () {
      if (!self.paused && !self.hud.chatOpen) self.hud.showFocusHint(!self.mouseGrabbed);
    });
    window.addEventListener('resize', function () { self.renderer.resize(); });

    var chatInput = document.getElementById('chat-input');
    if (chatInput) {
      chatInput.addEventListener('keydown', function (event) {
        event.stopPropagation();
        if (event.code === 'Enter') { self.sendChat(); event.preventDefault(); }
        if (event.code === 'Escape') { self.hud.closeChat(); event.preventDefault(); }
      });
    }
  };

  Client.prototype.sendChat = function () {
    var input = document.getElementById('chat-input');
    var text = (input.value || '').trim();
    if (text) this.net.send({ t: 'chat', m: text, team: this.hud.chatTeam });
    input.value = '';
    this.hud.closeChat();          // which takes the mouse back for us
  };

  /* Whether the arrow is on screen.

     #view hides the cursor so it is out of the way while you are playing,
     and .freelook puts it back.  That class used to be set in one place --
     the pointerlockchange handler -- which is only half the story: opening
     the menu with Esc before the mouse was ever captured, or a Resume whose
     lock request is refused, both change whether the cursor is wanted
     without any lock transition to hang the change on, and left the player
     hunting for an invisible pointer.  So the class is derived from the
     state it actually depends on, and every transition just calls this. */
  /* Is the player still looking at this window?  Asked after a settling
     delay, this is what separates Esc from an alt-tab. */
  Client.prototype.hasWindowFocus = function () {
    if (document.visibilityState === 'hidden') return false;
    return document.hasFocus ? document.hasFocus() : true;
  };

  Client.prototype.syncCursor = function () {
    if (!this.canvas) return;
    var captured = document.pointerLockElement === this.canvas;
    var wanted = captured && !this.paused && !(this.hud && this.hud.chatOpen);
    var wasFree = this.canvas.classList.contains('freelook');
    this.canvas.classList.toggle('freelook', !wanted);
    // Handing the mouse back is the moment the arrow has to reappear, and
    // the moment a browser is least likely to draw it. Ask twice.
    if (!wanted && !wasFree) this.refreshCursor();
  };

  /* Make the browser look at the cursor again.

     Chrome hides the pointer for the duration of a pointer lock, and Esc in
     the Game View drops the lock and fullscreen together.  Coming out of
     that it can leave the arrow undrawn until the mouse next moves: the page
     is already saying `cursor: default` and being believed, so there is
     nothing for it to re-resolve and no reason for it to repaint.

     Giving it a genuinely different value for one frame is that reason.  It
     has to differ from the value being settled on -- re-setting the same one
     computes identically and changes nothing -- so this goes through
     `pointer`, which is what the menu's own buttons use and is invisible at
     one frame, and then hands control back to the stylesheet.

     Applied to the canvas and to the menu, because either can be the thing
     under the pointer depending on whether the pause menu is up. */
  Client.prototype.refreshCursor = function () {
    var targets = [this.canvas];
    ['pause', 'settings', 'helpbox'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) targets.push(el);
    });
    targets.forEach(function (el) { if (el) el.style.cursor = 'pointer'; });
    var settle = function () {
      targets.forEach(function (el) { if (el) el.style.cursor = ''; });
    };
    if (window.requestAnimationFrame) {
      requestAnimationFrame(function () { requestAnimationFrame(settle); });
    } else {
      setTimeout(settle, 32);
    }
  };

  Client.prototype.grabMouse = function (retrying) {
    if (document.pointerLockElement === this.canvas) return;
    if (this.paused || this.hud.chatOpen) return;
    if (!retrying) { this.lockTries = 0; clearTimeout(this.lockTimer); }
    this.wantLock = true;
    var canvas = this.canvas;
    var request;
    try {
      request = canvas.requestPointerLock({ unadjustedMovement: true });
    } catch (e) {
      request = null;
    }
    // unadjustedMovement is only supported on some platforms; the promise
    // form rejects there, so fall back to a plain lock.  A plain lock that
    // fails too raises pointerlockerror, which schedules the retry.
    if (request && typeof request.catch === 'function') {
      request.catch(function () {
        try { canvas.requestPointerLock(); } catch (e) {}
      });
    }
    this.syncCursor();
  };

  Client.prototype.releaseMouse = function () {
    this.wantLock = false;
    clearTimeout(this.lockTimer);
    if (document.pointerLockElement) {
      // remembered so pointerlockchange knows this unlock was ours and not
      // the player reaching for Esc
      this.releasedAt = performance.now();
      document.exitPointerLock();
    }
    this.syncCursor();
  };

  Client.prototype.setPaused = function (value) {
    value = !!value;
    if (this.paused === value) return;
    this.paused = value;
    this.hud.show('pause', value);
    // Before anything else: a menu you cannot point at is not a menu.
    this.syncCursor();
    if (!value) {
      this.hud.show('settings', false);
      this.hud.show('helpbox', false);
      // the menu is gone, so the hint should be too until we know the lock
      // request has actually failed
      this.hud.showFocusHint(false);
      this.returnToFullscreen();
      if (!this.hud.chatOpen) this.grabMouse();
    } else {
      this.releaseMouse();
      this.hud.showFocusHint(false);
      /* Again, now that the menu is actually on screen.  Esc arrives as a
         lock release first and the menu only opens a beat later, once a
         tab-away has been ruled out -- so the refresh that went with the
         release landed while the overlay was still display:none, on an
         element that was about to stop being the one under the pointer. */
      this.refreshCursor();
      this.leaveFullscreenForMenu();
      if (this.scoped) { this.scoped = false; this.hud.setScope(false); }
      // so Enter/Space work straight away and the cursor has an obvious home
      var resume = document.getElementById('btn-resume');
      if (resume) setTimeout(function () { try { resume.focus(); } catch (e) {} }, 20);
    }
  };

  /* Drop out of fullscreen for the pause menu, and go back on resume.

     Releasing the pointer lock while STAYING in fullscreen is the state the
     first Esc lands in, and it is the state where the arrow does not come
     back: the lock stops hiding it, nothing in the page is asking for it to
     be hidden, and the browser still does not paint one until the mouse is
     moved to wake it.  Leaving fullscreen rebuilds the window and the cursor
     comes back with it.

     This is also why only the FIRST Esc showed it.  Fullscreen is requested
     on the click that grabs the mouse and never again -- Resume only grabs
     -- so once that first pause had dropped it, every later pause was
     already windowed and behaved.  Now the two are kept in step in both
     directions instead.

     Only fullscreen this took itself is given back, so a player who put the
     whole browser in fullscreen before pressing Play keeps it. */
  Client.prototype.leaveFullscreenForMenu = function () {
    this.fullscreenForMenu = false;
    if (this.wasFullscreen) return;          // theirs, not ours to close
    if (!document.fullscreenElement) return;
    var exit = document.exitFullscreen || document.webkitExitFullscreen ||
               document.msExitFullscreen;
    if (!exit) return;
    this.fullscreenForMenu = true;
    try {
      var result = exit.call(document);
      if (result && typeof result.catch === 'function') result.catch(function () {});
    } catch (e) { this.fullscreenForMenu = false; }
  };

  Client.prototype.returnToFullscreen = function () {
    if (!this.fullscreenForMenu) return;
    this.fullscreenForMenu = false;
    // Resume is a click or a keypress, so there is a gesture behind this and
    // the request is allowed; if the browser refuses anyway the game simply
    // carries on windowed, which is a good deal better than no cursor.
    this.enterFullscreen();
  };

  Client.prototype.toggleCamera = function () {
    this.thirdPerson = !this.thirdPerson;
    // the scope is a first person sight; it has no meaning over the shoulder
    if (this.scoped) { this.scoped = false; this.hud.setScope(false); }
    var badge = document.getElementById('view-badge');
    if (badge) badge.textContent = this.thirdPerson ? '3rd person' : '1st person';
    this.hud.toast(this.thirdPerson ? 'Third person' : 'First person');
  };

  /* Right mouse: a scope or an activatable held item takes priority, and
     anything else falls through to the same thing E does. */
  Client.prototype.secondary = function (down) {
    var stats = this.weaponStats();
    if (stats && stats.scope) {
      this.scoped = !!down;
      this.hud.setScope(this.scoped, stats.scope);
      return;
    }
    if (stats && stats.kind === 'support') {
      if (down) this.tryFire();
      return;
    }
    if (down && this.arena) { this.arena.useDown(false); return; }
    if (!down && this.arena) { this.arena.useUp(); return; }
    if (down) this.interact();
  };

  /* Zoom narrows the field of view, so the same hand movement has to turn the
     view by less or aiming through a scope becomes unusable. */
  Client.prototype.aimScale = function () {
    if (!this.scoped) return 1;
    var stats = this.weaponStats();
    var zoom = (stats && stats.scope) || 1;
    return 1 / Math.max(1, zoom);
  };

  Client.prototype.currentFov = function () {
    if (!this.scoped) return Settings.fov;
    var stats = this.weaponStats();
    var zoom = (stats && stats.scope) || 1;
    return Math.max(12, Settings.fov / Math.max(1, zoom));
  };

  /* The Game View asks for real fullscreen on the way in and gives it back on
     the way out, so quitting leaves the browser exactly as it was found. */
  Client.prototype.enterFullscreen = function () {
    if (this.wasFullscreen === undefined) {
      this.wasFullscreen = !!document.fullscreenElement;
    }
    if (document.fullscreenElement) return;
    var root = document.documentElement;
    var request = root.requestFullscreen || root.webkitRequestFullscreen ||
                  root.msRequestFullscreen;
    if (!request) return;
    try {
      var result = request.call(root, { navigationUI: 'hide' });
      if (result && typeof result.catch === 'function') result.catch(function () {});
    } catch (e) { /* a user gesture is required; the click handler retries */ }
  };

  Client.prototype.restoreFullscreen = function () {
    // Only undo what we did: a player who was already in F11 stays in it.
    if (this.wasFullscreen) return;
    if (!document.fullscreenElement) return;
    var exit = document.exitFullscreen || document.webkitExitFullscreen ||
               document.msExitFullscreen;
    if (!exit) return;
    try {
      var result = exit.call(document);
      if (result && typeof result.catch === 'function') result.catch(function () {});
    } catch (e) {}
  };

  /* The hotbar keys draw an item, and draw it away again.

     Pressing the key for the slot already in hand stows it, so 1 1 leaves
     you empty-handed and 1 2 swaps weapons -- one key per slot doing both
     jobs, which is what the number row is for.  The slot stays selected
     while stowed, so taking it back out is the same key again and the
     magazine is where you left it. */
  Client.prototype.selectSlot = function (index) {
    if (index < 0 || index > 4) return;
    if (!this.avatar.hotbar[index]) return;
    var stow = (index === this.slot && !this.stowed);
    if (this.scoped) { this.scoped = false; this.hud.setScope(false); }
    this.slot = index;
    this.stowed = stow;
    // the server holds fire for a quarter of a second after anything is
    // drawn or put away; a press inside that would be turned down there
    // (a little over, for the wire's jitter)
    this.nextFire = Math.max(this.nextFire || 0, performance.now() / 1000 + 0.3);
    this.hud.setSlot(stow ? -1 : index);
    this.net.send({ t: 'slot', i: stow ? -1 : index });
    this.updateAmmoHud();
    this.audio.play('ui', { volume: 0.4 });
  };

  Client.prototype.interact = function () {
    if (this.extras) this.extras.interact();
  };

  /* Quit returns to whatever page the player launched from -- usually the
     world they were just looking at -- and hands the browser's fullscreen
     state back the way it was found. */
  Client.prototype.quit = function () {
    this.net.close();
    this.restoreFullscreen();
    var target = '/profile/' + encodeURIComponent(BH.user.name);
    try {
      var stored = sessionStorage.getItem('blockhaven.returnTo');
      if (stored && stored.charAt(0) === '/' && stored.charAt(1) !== '/') {
        target = stored;
      } else if (document.referrer) {
        var ref = new URL(document.referrer);
        if (ref.origin === location.origin && ref.pathname !== location.pathname) {
          target = ref.pathname + ref.search;
        }
      }
    } catch (e) { /* fall back to the profile */ }
    // give the browser a moment to leave fullscreen before navigating
    setTimeout(function () { window.location.href = target; }, 60);
  };

  // ------------------------------------------------------------------- net
  Client.prototype.bindNet = function () {
    var self = this;
    var net = this.net;

    net.on('welcome', function (msg) { self.onWelcome(msg); });
    if (this.gear) this.gear.bind(net);
    net.on('join', function (msg) {
      self.addPlayer(msg.player);
      self.hud.toast(msg.player.name + ' joined');
    });
    net.on('leave', function (msg) {
      var player = self.players[msg.id];
      if (player) {
        self.renderer.dropTag('p' + msg.id);
        self.particles.clearEmitter('hat' + msg.id);
        delete self.players[msg.id];
      }
    });
    net.on('snap', function (msg) { self.onSnapshot(msg); });
    net.on('state', function (msg) { self.onState(msg.s); });
    net.on('chat', function (msg) {
      self.hud.addChat(msg);
      if (msg.kind !== 'system') self.audio.play('chat', { volume: 0.3 });
      if (self.pets && msg.kind !== 'system') self.pets.notify('chat', msg);
    });
    net.on('kill', function (msg) { self.onKill(msg); });
    if (this.survival) this.survival.bind(net);
    if (this.arena) this.arena.bind(net);
    if (this.plugin && this.plugin.bind) this.plugin.bind(net);
    net.on('dmg', function (msg) { self.onDamage(msg); });
    net.on('dealt', function (msg) {
      self.hud.hitmarker();
      self.audio.play('hit', { volume: 0.5 });
    });
    net.on('hit', function () { self.hud.hitmarker(); });
    net.on('heal', function (msg) {
      self.local.health = msg.hp;
      self.hud.setHealth(msg.hp);
      self.particles.burst('heal', [self.local.pos[0], self.local.pos[1] + 3, self.local.pos[2]]);
      self.audio.play('heal', { volume: 0.5 });
    });
    net.on('died', function (msg) {
      self.local.alive = false;
      if (self.scoped) { self.scoped = false; self.hud.setScope(false); }
      self.respawnAt = performance.now() / 1000 + Math.max(0, msg.in);
      self.deadBy = msg.by;
      self.audio.play('die');
      self.hud.setHealth(0);
    });
    net.on('spawn', function (msg) {
      self.local.pos = msg.p.slice();
      self.local.vel = [0, 0, 0];
      self.local.yaw = msg.yaw;
      self.local.pitch = 0;
      self.local.alive = true;
      self.local.health = msg.hp;
      self.hud.setHealth(msg.hp);
      self.hud.setRespawn(null);
      self.respawnAt = 0;
      // A new life starts with the weapon back in hand; the server has
      // already cleared its own copy of this and told everyone else.
      if (self.stowed) {
        self.stowed = false;
        self.hud.setSlot(self.slot);
        self.updateAmmoHud();
      }
    });
    net.on('you', function (msg) {
      if (msg.slot !== undefined) {
        self.slot = msg.slot;
        self.hud.setSlot(msg.slot);
      }
      // The server has the last word on whether the hands are empty, so a
      // refused stow (or one from another tab) puts the HUD back in step.
      if (msg.stowed !== undefined) {
        self.stowed = !!msg.stowed;
        self.hud.setSlot(self.stowed ? -1 : self.slot);
      }
      if (msg.ammo !== undefined) self.ammo[msg.slot !== undefined ? msg.slot : self.slot] = msg.ammo;
      if (msg.reserve !== undefined) self.reserve[msg.slot !== undefined ? msg.slot : self.slot] = msg.reserve;
      self.updateAmmoHud();
    });
    net.on('reloading', function (msg) {
      self.reloadUntil = performance.now() / 1000 + msg.time;
      self.audio.play('reload', { volume: 0.6 });
      self.updateAmmoHud();
    });
    net.on('correct', function (msg) {
      self.local.pos = msg.p.slice();
      self.local.vel = [0, 0, 0];
    });
    net.on('akit', function (msg) { self.onAdminKit(msg); });
    net.on('hotbar', function (msg) { self.onHotbar(msg); });
    net.on('knock', function (msg) {
      self.local.vel[0] += msg.v[0];
      self.local.vel[1] += msg.v[1];
      self.local.vel[2] += msg.v[2];
    });
    net.on('team', function (msg) {
      self.myTeam = msg.team;
      self.hud.setTeam(msg.team);
      if (msg.plot !== undefined) self.myPlot = msg.plot;
      self.hud.toast('You are on ' + msg.team.toUpperCase());
    });
    net.on('teams', function (msg) {
      Object.keys(msg.map || {}).forEach(function (id) {
        var player = self.players[id];
        if (player) player.team = msg.map[id];
        if (parseInt(id, 10) === self.myId) {
          self.myTeam = msg.map[id];
          self.hud.setTeam(self.myTeam);
        }
      });
    });
    net.on('slot', function (msg) {
      var player = self.players[msg.id];
      if (player) player.slot = msg.i;
    });
    net.on('fx', function (msg) { self.onEffect(msg); });
    net.on('proj', function (msg) {
      self.projectiles[msg.id] = { p: msg.p.slice(), v: msg.v.slice(), k: msg.k || 'rocket',
                                   born: performance.now(), w: msg.w || '', o: msg.o };
      // the server flies it from the shooter's eye; it is seen to leave
      // their muzzle and slide onto that path over its first moments
      var mz = msg.o !== undefined ? self.muzzleFor(msg.o, null) : null;
      if (mz) self.projectiles[msg.id].off = [mz[0] - msg.p[0], mz[1] - msg.p[1], mz[2] - msg.p[2]];
      var thrown = msg.w && (msg.k !== 'rocket');
      self.audio.play(msg.k === 'pumpkin' || thrown ? 'swing' : 'rocket', { volume: self.volumeAt(msg.p) });
    });
    // the Hollow Harvester's banked souls
    net.on('souls', function (msg) {
      if (self.hud.setSouls) self.hud.setSouls(msg.n || 0, msg.max || 3, msg.spent || 0);
    });
    net.on('vote', function (msg) { self.hud.updateVote(msg); });
    net.on('round_end', function (msg) {
      self.hud.showEndCard(msg);
      self.audio.play('capture');
    });
    net.on('round_start', function (msg) {
      self.hud.hideEndCard();
      // a survival round (and an event world) announces its new area with
      // its own banner
      if (!self.survival && !self.arena) self.hud.toast('Round ' + msg.round + ' -- go!', 'good', true);
      if (msg.state) self.onState(msg.state);
    });
    net.on('respawned', function (msg) {
      var player = self.players[msg.id];
      if (player) { player.alive = true; player.health = msg.hp; }
    });
    net.on('flags', function (msg) {
      if (self.extras) self.extras.setFlags(msg.f);
    });
    net.on('evt', function (msg) { self.onEvent(msg); });
    net.on('notice', function (msg) {
      self.hud.toast(msg.m, msg.bad ? 'bad' : '');
    });
    // a badge earned or levelled up by something just done in this round
    net.on('badge', function (msg) {
      if (self.hud.badgeToast) self.hud.badgeToast(msg);
      if (self.audio) self.audio.play('coin');
    });
    net.on('coins', function (msg) {
      if (msg.gained) {
        self.hud.toast('+' + msg.gained.toLocaleString() + ' Noogets', 'good');
        self.particles.burst('coin', [self.local.pos[0], self.local.pos[1] + 3,
                                      self.local.pos[2]]);
        self.audio.play('coin');
      }
      self.coins = msg.c;
      self.hud.setCoins(msg.c);
    });
    net.on('tycoon_init', function (msg) {
      if (!self.extras) { self.pendingTycoonInit = msg; return; }
      self.applyTycoonInit(msg);
    });
    net.on('tycoon_state', function (msg) {
      if (self.extras) self.extras.setPlots(msg.plots);
    });
    net.on('tycoon_plot', function (msg) {
      if (!self.extras) return;
      var plots = self.extras.plots.slice();
      var found = false;
      for (var i = 0; i < plots.length; i++) {
        if (plots[i].index === msg.plot.index) { plots[i] = msg.plot; found = true; }
      }
      if (!found) plots.push(msg.plot);
      self.extras.setPlots(plots);
      if (msg.plot.geometry) {
        msg.plot.geometry.forEach(function (geo) {
          self.extras.builtGeometry[msg.plot.index + ':' + geo.id] = geo.parts || [];
        });
        self.rebuildStatic();
      }
    });
    net.on('tycoon_build', function (msg) {
      if (self.extras) self.extras.addBuilt(msg.plot, msg.upgrade, msg.geometry);
    });
    net.on('tycoon_reset', function (msg) {
      if (self.extras) self.extras.resetPlot(msg.plot);
    });
    net.on('tycoon_active', function (msg) {
      if (msg.by === BH.user.name) self.audio.play('coin', { volume: 0.6 });
    });
    net.on('tycoon_collect', function (msg) {});
    net.on('ping', function (ms) {
      var badge = document.getElementById('ping-badge');
      if (badge) badge.textContent = ms + ' ms';
    });
    /* One live session per account.  Pressing Play in a second window pulls
       this one out before the new one connects, so the round it was in never
       has two copies of the same character in it.  The card says so plainly
       rather than leaving a "disconnected" message that looks like a fault. */
    net.on('kicked', function (msg) {
      self.kicked = true;
      self.net.closedByUs = true;       // this is not a dropped connection
      self.paused = false;
      self.hud.show('pause', false);
      self.hud.show('settings', false);
      self.hud.show('helpbox', false);
      self.hud.showFocusHint(false);
      // deliberately not grabbing the mouse back: this window is finished,
      // and asking for a lock with no user gesture behind it only earns a
      // console error
      self.releaseMouse();
      self.restoreFullscreen();
      var loading = document.getElementById('loading');
      if (loading) loading.classList.remove('hide');
      var body = document.getElementById('load-msg');
      if (body && msg && msg.kind === 'family') {
        /* A child account's family rule ended the round for them: the daily
           play time is used up, quiet hours began, or the world was switched
           off.  A goodbye, not an error -- and no "play here instead". */
        body.innerHTML =
          '<b>' + self.hud.escape(msg.reason || 'That’s all for now!') + '</b><br>' +
          'Thanks for playing! Your character and everything you earned are saved.<br>' +
          '<a href="/" style="color:#ffd95e">Back to the home page</a>';
      } else if (body) {
        body.innerHTML =
          '<b>' + self.hud.escape(msg && msg.reason
            ? msg.reason : 'You started playing in another window.') + '</b><br>' +
          'This window has left the round so the other one can take over.<br>' +
          '<a href="/' + self.world.id + '" style="color:#ffd95e">Play here instead</a>' +
          ' &bull; <a href="/worlds" style="color:#ffd95e">World browser</a>';
      }
      self.net.close();
    });

    net.on('close', function (info) {
      if (info && info.byUs) return;
      if (self.kicked || self.closeHandled) return;
      self.closeHandled = true;
      document.getElementById('loading').classList.remove('hide');
      if (self.rejoin()) {
        document.getElementById('load-msg').innerHTML =
          '<b>' + (info && info.stalled ? 'The connection stalled.' : 'Lost the connection.') +
          '</b><br>Rejoining your server&hellip;';
        return;
      }
      document.getElementById('load-msg').innerHTML =
        'Disconnected from the game host.<br>' +
        '<a href="/' + self.world.id + '" style="color:#ffd95e">Rejoin</a> &bull; ' +
        '<a href="/worlds" style="color:#ffd95e">World browser</a>';
    });
  };

  /* Back into the same server after the connection dropped or stalled: the
     page reloads onto the instance it was in, which rebuilds everything
     from a clean welcome.  Three tries in two minutes, then it stops and
     offers the links instead of looping. */
  Client.prototype.rejoin = function () {
    var key = 'blockhaven.rejoins';
    var now = Date.now();
    var recent = [];
    try { recent = JSON.parse(sessionStorage.getItem(key) || '[]'); } catch (e) { recent = []; }
    recent = (recent || []).filter(function (t) { return now - t < 120000; });
    if (recent.length >= 3) return false;
    recent.push(now);
    try { sessionStorage.setItem(key, JSON.stringify(recent)); } catch (e) { /* private mode */ }
    var url = '/' + this.world.id;
    if (this.instanceId) url += '?instance=' + encodeURIComponent(this.instanceId);
    setTimeout(function () { window.location.replace(url); }, 1200);
    return true;
  };

  Client.prototype.onWelcome = function (msg) {
    this.hud.setLoading(70, 'Building ' + msg.map.name + '...');
    // the Admin Tools (app/game/admin_tools.py): only in admin_system's
    // own welcome, and the server checks again on every use anyway
    this.tools = !!msg.tools;
    if (this.tools && this.hud.setAdminKit) this.hud.setAdminKit(false, true);
    this.map = msg.map;
    this.constants = msg.constants;
    this.myId = msg.you.id;
    this.myTeam = msg.you.team;
    this.hud.setTeam(this.myTeam);
    this.myPlot = msg.you.plot;
    this.physics = new Physics(msg.map, msg.constants);
    this.renderer.setSky(msg.map.sky);
    this.renderer.setAmbient(msg.map.ambient);
    this.extras = new WorldExtras(this);
    this.staticParts = msg.map.parts;
    this.renderer.buildStatic(msg.map.parts);
    if (this.survival) this.survival.onMap(msg.map);
    if (this.arena) this.arena.onMap(msg.map);
    if (this.plugin && this.plugin.onMap) this.plugin.onMap(msg.map, true);
    this.local.pos = msg.you.pos ? msg.you.pos.slice() : [0, 20, 0];
    if (typeof msg.you.yaw === 'number') this.local.yaw = msg.you.yaw;
    this.state = msg.state || {};
    var self = this;
    (msg.players || []).forEach(function (player) {
      if (player.id !== self.myId) self.addPlayer(player);
    });
    (msg.chat || []).forEach(function (entry) { self.hud.addChat(entry); });
    this.hud.buildHotbar(this.avatar.hotbar || [], 0);
    for (var i = 0; i < 5; i++) {
      var item = (this.avatar.hotbar || [])[i];
      var stats = item && item.data && item.data.stats;
      this.ammo[i] = stats && stats.mag ? stats.mag : 0;
      this.reserve[i] = stats && stats.reserve ? stats.reserve : 0;
    }
    this.updateAmmoHud();
    if (this.state.flags && this.extras) this.extras.setFlags(this.state.flags);
    if (this.state.plots && this.extras) this.extras.setPlots(this.state.plots);
    this.onState(this.state);
    var badge = document.getElementById('instance-badge');
    if (badge) badge.textContent = 'instance #' + msg.world.instance;
    this.instanceId = msg.world.instance;
    if (this.pendingTycoonInit) {
      this.applyTycoonInit(this.pendingTycoonInit);
      this.pendingTycoonInit = null;
    }
    this.hud.setLoading(100, 'Ready. Click to play.');
    this.hud.toast('Click the screen to lock the mouse. Press <b>Y</b> to chat.', '', true);
  };

  Client.prototype.applyTycoonInit = function (msg) {
    this.myPlot = msg.your_plot;
    this.coins = msg.coins;
    this.hud.setCoins(msg.coins);
    if (!this.extras) return;
    this.extras.setPlots(msg.plots);
    var self = this;
    (msg.plots || []).forEach(function (plot) {
      (plot.geometry || []).forEach(function (geo) {
        self.extras.builtGeometry[plot.index + ':' + geo.id] = geo.parts || [];
      });
    });
    this.rebuildStatic();
  };

  Client.prototype.addPlayer = function (data) {
    if (data.id === this.myId) return;
    this.players[data.id] = {
      id: data.id, name: data.name, team: data.team, avatar: data.avatar,
      pos: (data.pos || [0, 0, 0]).slice(), target: (data.pos || [0, 0, 0]).slice(),
      yaw: 0, pitch: 0, anim: 'idle', health: data.hp, alive: data.alive,
      slot: data.slot || 0, uid: data.uid, admin: data.admin
    };
  };

  Client.prototype.onSnapshot = function (msg) {
    var rows = msg.ps || [];
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      var id = row[0];
      if (id === this.myId) {
        this.serverHealth = row[7];
        continue;
      }
      var player = this.players[id];
      if (!player) continue;
      player.target = [row[1], row[2], row[3]];
      player.yaw = row[4];
      player.pitch = row[5];
      player.anim = row[6];
      player.health = row[7];
      player.slot = row[8];
      player.alive = !!row[9];
    }
    if (this.survival) this.survival.onSnapshot(msg);
    if (this.arena) this.arena.onSnapshot(msg);
    if (this.gear) this.gear.onSnapshot(msg);
    var live = {};
    (msg.pr || []).forEach(function (row) {
      live[row[0]] = true;
      this.projectiles[row[0]] = this.projectiles[row[0]] || { born: performance.now() };
      this.projectiles[row[0]].p = [row[1], row[2], row[3]];
      if (row[4] && !this.projectiles[row[0]].k) this.projectiles[row[0]].k = row[4];
    }, this);
    Object.keys(this.projectiles).forEach(function (id) {
      if (!live[id]) delete this.projectiles[id];
    }, this);
  };

  Client.prototype.onState = function (state) {
    if (!state) return;
    this.state = state;
    if (this.survival) this.survival.onState(state);
    if (this.arena) this.arena.onState(state);
    if (this.gear) this.gear.onState(state);
    this.hud.updateObjective(state);
    if (this.hud.scoreboardOpen) this.hud.renderScoreboard(state.scoreboard);
    if (state.flags && this.extras) this.extras.setFlags(state.flags);
    if (state.plots && this.extras && this.world.mode === 'endless') {
      // the endless world sends a lighter summary here; the full plot payload
      // arrives on tycoon_state
    }
  };

  Client.prototype.onKill = function (msg) {
    this.hud.addKill(msg, BH.user.name);
    if (this.pets) this.pets.notify('kill', msg);
    if (msg.kid === this.myId) {
      this.audio.play('kill');
      if (msg.streak >= 3) {
        this.hud.toast(msg.streak + ' kill streak!', 'good');
      }
    }
    var victim = this.players[msg.vid];
    if (victim) {
      victim.alive = false;
      this.particles.burst('blood', [victim.pos[0], victim.pos[1] + 3, victim.pos[2]]);
    }
  };

  Client.prototype.onDamage = function (msg) {
    this.local.health = msg.hp;
    this.hud.setHealth(msg.hp, true);
    this.hud.flashDamage();
    this.audio.play('hurt', { volume: 0.6 });
    if (msg.from) {
      var dx = msg.from[0] - this.local.pos[0];
      var dz = msg.from[2] - this.local.pos[2];
      var angle = Math.atan2(dx, dz) - this.local.yaw;
      this.hud.hurtArrow(-angle);
    }
  };

  Client.prototype.onEffect = function (msg) {
    if (msg.k === 'shot') {
      var shooter = this.players[msg.id];
      var origin = msg.o || (shooter ? [shooter.pos[0],
                                        shooter.pos[1] + Avatar.EYE_HEIGHT,
                                        shooter.pos[2]] : null);
      if (!origin) return;
      var muzzle = this.muzzleFor(msg.id, [origin[0] + msg.d[0] * 1.6, origin[1] + msg.d[1] * 1.6,
                                           origin[2] + msg.d[2] * 1.6]);
      this.spawnTracer(origin, msg.d, 400, msg.c, muzzle);
      if (this.pets) this.pets.notify('shot', { id: msg.id });
      if (this.plugin && this.plugin.notify) this.plugin.notify('shot', { id: msg.id, from: origin });
      this.particles.burst('muzzle', muzzle);
      var weapon = msg.w || '';
      var sound = weapon.indexOf('shotgun') >= 0 ? 'shotgun'
        : weapon.indexOf('sniper') >= 0 ? 'sniper'
        : weapon.indexOf('smg') >= 0 ? 'smg'
        : weapon.indexOf('rifle') >= 0 ? 'rifle' : 'pistol';
      this.audio.play(sound, { volume: this.volumeAt(origin) });
    } else if (msg.k === 'explode') {
      if (this.pets) this.pets.notify('boom', { p: msg.p });
      if (msg.kind === 'pumpkin') {
        this.particles.burst('candy', msg.p, { radius: msg.r || 8 });
        this.audio.play('explode', { volume: this.volumeAt(msg.p) * 0.7 });
      } else if (msg.kind === 'confetti') {
        // a balloon animal going off: a bang, but a party one
        this.particles.burst('confetti', msg.p, { radius: msg.r || 6 });
        this.audio.play('pistol', { volume: this.volumeAt(msg.p) * 0.8 });
        this.audio.play('explode', { volume: this.volumeAt(msg.p) * 0.4 });
      } else {
        this.particles.burst('explosion', msg.p, { radius: msg.r || 8 });
        this.audio.play('explode', { volume: this.volumeAt(msg.p) });
      }
      delete this.projectiles[msg.id];
    } else if (msg.k === 'soul') {
      this.particles.burst('soul', msg.p);
    } else if (msg.k === 'reap') {
      var reaper = msg.id === this.myId ? this.local : this.players[msg.id];
      if (reaper && reaper.pos) {
        this.particles.burst('reap', [reaper.pos[0], reaper.pos[1] + 2.8, reaper.pos[2]],
                             { count: msg.n || 1 });
        this.audio.play('swing', { volume: this.volumeAt(reaper.pos) });
      }
    } else if (msg.k === 'swing') {
      if (this.pets) this.pets.notify('swing', { id: msg.id });
      var player = this.players[msg.id];
      if (player) this.audio.play('swing', { volume: this.volumeAt(player.pos) });
    } else if (msg.k === 'gone') {
      delete this.projectiles[msg.id];
    }
  };

  Client.prototype.onEvent = function (msg) {
    if (msg.k === 'flag_take') {
      this.hud.toast('<b>' + msg.by + '</b> took the ' + msg.team.toUpperCase() + ' flag!',
                     msg.team === this.myTeam ? 'bad' : 'good');
      this.audio.play('alarm', { volume: 0.5 });
    } else if (msg.k === 'flag_capture') {
      this.hud.toast('<b>' + msg.by + '</b> captured for ' + msg.team.toUpperCase() + '!',
                     msg.team === this.myTeam ? 'good' : 'bad', true);
      this.audio.play('capture');
    } else if (msg.k === 'flag_return') {
      this.hud.toast('The ' + msg.team.toUpperCase() + ' flag was returned.');
    } else if (msg.k === 'checkpoint') {
      this.hud.toast('Checkpoint ' + msg.n + ' captured!', 'good', true);
      this.audio.play('capture');
    } else if (msg.k === 'setup_end') {
      this.hud.toast('The gates are open!', 'good', true);
      this.audio.play('alarm');
    }
  };

  Client.prototype.volumeAt = function (position) {
    var d = Math.hypot(position[0] - this.local.pos[0],
                       position[1] - this.local.pos[1],
                       position[2] - this.local.pos[2]);
    return Math.max(0.05, Math.min(1, 1 - d / 220));
  };

  // -------------------------------------------------------------- shooting
  Client.prototype.currentWeapon = function () {
    if (this.stowed) return null;
    return (this.avatar.hotbar || [])[this.slot] || null;
  };

  Client.prototype.weaponStats = function () {
    var item = this.currentWeapon();
    if (!item || !item.data || !item.data.stats) {
      return { kind: 'hitscan', rpm: 240, mag: 12, auto: false, recoil: 1 };
    }
    return item.data.stats;
  };

  Client.prototype.tryFire = function () {
    if (!this.local.alive || this.paused || this.hud.chatOpen) return;
    if (this.stowed) return;
    var now = performance.now() / 1000;
    if (now < this.nextFire || now < this.reloadUntil) return;
    var stats = this.weaponStats();
    if (stats.admin) {
      // each tool keeps its own rate, as on the server
      this.adminNext = this.adminNext || {};
      if (now < (this.adminNext[stats.admin] || 0)) return;
      this.adminNext[stats.admin] = now + 60 / Math.max(1, stats.rpm || 240);
      var aim = this.lookDirection();
      var from = [this.local.pos[0], this.local.pos[1] + Avatar.EYE_HEIGHT, this.local.pos[2]];
      this.net.send({ t: 'fire', d: aim, o: from });
      this.adminFx(stats, from, aim);
      return;
    }
    var melee = stats.kind === 'melee';
    var gear = this.gear;
    if (gear && !gear.canFire(stats)) return;
    if (this.arena && !this.arena.canFire(stats)) return;
    var custom = this.arena && this.arena.isCustom(stats);
    var special = (gear && gear.isGear(stats)) || custom;
    var noAmmo = special && (custom || stats.kind !== 'cone' || !stats.mag);
    if (!melee && !noAmmo && stats.kind !== 'support' && this.ammo[this.slot] <= 0) {
      this.net.send({ t: 'reload' });
      return;
    }
    this.nextFire = now + 60 / Math.max(1, stats.rpm || 240);
    var dir = this.lookDirection();
    var origin = [this.local.pos[0], this.local.pos[1] + Avatar.EYE_HEIGHT,
                  this.local.pos[2]];
    var held = this.currentWeapon();
    // (naming the item, so a use the server turns down is handed back to it)
    this.net.send(special && held ? { t: 'fire', d: dir, o: origin, w: held.item_id } : { t: 'fire', d: dir, o: origin });
    if (this.pets) this.pets.notify('shot', { id: this.myId });
    if (this.plugin && this.plugin.notify) this.plugin.notify('shot', { id: this.myId, from: origin });
    if (custom) {
      this.arena.localFire(stats, origin, dir);
      return;
    }
    if (special) {
      gear.localFire(stats, origin, dir);
      return;
    }
    if (!melee && stats.kind !== 'support') {
      this.ammo[this.slot] = Math.max(0, this.ammo[this.slot] - 1);
      this.updateAmmoHud();
      this.recoil = Math.min(1.4, this.recoil + (stats.recoil || 1) * 0.16);
      this.local.pitch = Math.min(1.5, this.local.pitch + (stats.recoil || 1) * 0.006);
      var muzzle = this.muzzleFor(this.myId, [origin[0] + dir[0] * 1.8, origin[1] + dir[1] * 1.8,
                                              origin[2] + dir[2] * 1.8]);
      this.particles.burst('muzzle', muzzle);
      if (stats.kind !== 'projectile') this.spawnTracer(origin, dir, stats.range || 200, stats.tracer, muzzle);
      var sound = stats.sound || 'pistol';
      this.audio.play(sound, { volume: 0.85 });
    } else if (melee) {
      this.audio.play(stats.sound || 'swing', { volume: 0.8 });
      this.recoil = Math.min(1.4, this.recoil + 0.5);
    } else {
      this.audio.play('heal', { volume: 0.7 });
    }
  };

  /* The Admin Tools in or out of somebody's hands.  Ours: the hotbar, the
     ammo and the HUD swap over (and the hotbar we had is kept for when they
     go away again, unless the server hands back a world's own kit).
     Somebody else's: what they hold, as everyone sees it. */
  Client.prototype.onAdminKit = function (msg) {
    function clone(v) { return v ? JSON.parse(JSON.stringify(v)) : v; }
    if (msg.you || msg.id === this.myId) {
      if (msg.on && !this.kitSaved) this.kitSaved = clone(this.avatar.hotbar || []);
      // nothing in the message means "your own hotbar": in an arena world
      // that is the one Arena kept (a round's kit may have ended meanwhile)
      var own = this.arena ? clone(this.arena.ownHotbar) : this.kitSaved;
      var hotbar = msg.hotbar ? clone(msg.hotbar) : (own || this.avatar.hotbar || []);
      if (!msg.on) this.kitSaved = null;
      this.avatar.hotbar = hotbar;
      var slot = msg.slot || 0;
      this.slot = slot;
      this.stowed = !hotbar[slot];
      for (var i = 0; i < 5; i++) {
        var stats = hotbar[i] && hotbar[i].data && hotbar[i].data.stats;
        this.ammo[i] = stats && stats.mag ? stats.mag : 0;
        this.reserve[i] = stats && stats.reserve ? stats.reserve : 0;
      }
      this.hud.buildHotbar(hotbar, slot);
      this.hud.setSlot(this.stowed ? -1 : slot);
      this.updateAmmoHud();
      if (this.scoped) { this.scoped = false; this.hud.setScope(false); }
      if (this.hud.setAdminKit) this.hud.setAdminKit(!!msg.on, true);
      this.audio.play(msg.on ? 'raise' : 'ui', { volume: 0.7 });
      return;
    }
    var player = this.players[msg.id];
    if (!player) return;
    if (msg.on && !player._preKit) player._preKit = clone((player.avatar || {}).hotbar || []);
    var avatar = {};
    for (var k in player.avatar) avatar[k] = player.avatar[k];
    avatar.hotbar = msg.hotbar ? clone(msg.hotbar)
      : (player._ownHotbar || player._preKit || avatar.hotbar);
    if (!msg.on) player._preKit = null;
    player.avatar = avatar;
  };

  /* Somebody else changed up their hotbar mid-round (a bot, between fights:
     app/game/bots/brain.py _swap_hotbar).  Their own hotbar changes --
     including the one kept behind a world's kit or the admin tools -- and so
     does what they are holding, unless a kit is in their hands right now. */
  Client.prototype.onHotbar = function (msg) {
    var player = this.players[msg.id];
    if (!player || msg.id === this.myId) return;
    function clone(v) { return v ? JSON.parse(JSON.stringify(v)) : v; }
    var hotbar = clone(msg.hotbar || []);
    if (player._ownHotbar) player._ownHotbar = clone(hotbar);
    if (player._preKit) player._preKit = clone(hotbar);
    if (msg.kit) return;
    var avatar = {};
    for (var k in player.avatar) avatar[k] = player.avatar[k];
    avatar.hotbar = hotbar;
    player.avatar = avatar;
  };

  /* What each Admin Tool looks and sounds like at our end; what it does is
     the server's business (app/game/admin_tools.py). */
  Client.prototype.adminFx = function (stats, origin, dir) {
    var op = stats.admin;
    var reach = stats.range || 200;
    var distance = this.physics ? this.physics.rayDistance(origin, dir, reach) : reach;
    var at = [origin[0] + dir[0] * distance, origin[1] + dir[1] * distance, origin[2] + dir[2] * distance];
    var front = this.muzzleFor(this.myId, [origin[0] + dir[0] * 1.8, origin[1] + dir[1] * 1.8,
                                           origin[2] + dir[2] * 1.8]);
    if (op === 'smite') {
      this.spawnTracer(origin, dir, reach, stats.tracer || '#ffd23f', front);
      this.particles.burst('muzzle', front);
      this.recoil = Math.min(1.4, this.recoil + 0.25);
      this.audio.play('bolt', { volume: 0.8 });
    } else if (op === 'horde') {
      this.particles.burst('impact', at);
      this.audio.play('horn', { volume: 0.55 });
    } else if (op === 'tonic') {
      this.particles.burst('muzzle', front);
      this.audio.play('heal', { volume: 0.9 });
    } else if (op === 'blink') {
      this.particles.burst('impact', [this.local.pos[0], this.local.pos[1] + 2, this.local.pos[2]]);
      this.audio.play('whoosh', { volume: 0.9 });
    } else if (op === 'purge') {
      this.particles.burst('impact', [this.local.pos[0], this.local.pos[1] + 2, this.local.pos[2]]);
      this.audio.play('explode', { volume: 0.7 });
    }
  };

  /* One projectile, at ``proj.p``: an event weapon's own model, a pumpkin,
     or the stock rocket with its smoke. */
  Client.prototype.drawProjectile = function (proj, renderer, dt) {
    var self = this;
    if (self.gear && self.gear.drawProjectile(proj, renderer, dt)) return;
    if (proj.k === 'pumpkin') {
      // a grinning pumpkin tumbling end over end, trailing sparks of candy
      var spin = ((performance.now() - (proj.born || 0)) / 1000) * 9;
      renderer.pushRaw('pumpkin', proj.p[0], proj.p[1], proj.p[2], spin, spin * 0.6, 0,
                       1.5, 1.06, 1.5, [1, 0.55, 0.1], 1, 0, 0, 0.15, null);
      renderer.pushRaw('cyl', proj.p[0], proj.p[1] + 0.6, proj.p[2], spin, spin * 0.6, 0,
                       0.2, 0.45, 0.2, [0.3, 0.5, 0.15], 1, 0, 0, 0, null);
      if (Settings.particles && Math.random() < 0.6) {
        self.particles.spawn({
          p: proj.p, v: [0, 0.6, 0], life: 0.5, size: 0.35, grow: -0.3,
          gravity: -6, blend: 'add', shape: 'spark',
          colors: ['#ffb000', '#ff6a00', '#ffe36b'] });
      }
      return;
    }
    renderer.pushRaw('cyl', proj.p[0], proj.p[1], proj.p[2], 0, 0, 0,
                     0.8, 2.2, 0.8, [0.25, 0.25, 0.28], 1, 0, 1, 0, null);
    renderer.pushRaw('sph', proj.p[0], proj.p[1], proj.p[2], 0, 0, 0,
                     1.6, 1.6, 1.6, [1, 0.7, 0.2], 0.6, 0, 2, 0.5, null);
    if (Settings.particles && Math.random() < 0.8) {
      self.particles.spawn({
        p: proj.p, v: [0, 0.4, 0], life: 0.45, size: 0.9, grow: 1.4,
        gravity: 0.6, blend: 'normal', shape: 'puff',
        colors: ['#f2f2f2', '#9a9a9a'] });
    }
  };

  /* Where a shot by ``id`` is seen to leave from: the muzzle of the gun as
     it was drawn this frame -- the one in your hand in first person, your
     avatar's in third, another player's on their avatar -- or ``fallback``
     (the eye the shot is aimed from) when there is no gun drawn to come out
     of.  Only the picture moves: the aim and what it hits are still worked
     out along the line from the eye. */
  Client.prototype.muzzleFor = function (id, fallback) {
    var m = null, at = 0;
    if (id === this.myId || String(id) === String(this.myId)) {
      m = this.localMuzzle; at = this.localMuzzleAt || 0;
    } else if (this.players[id]) {
      m = this.players[id].muzzle; at = this.players[id].muzzleAt || 0;
    }
    if (!m || performance.now() - at > 500) return fallback;
    if (fallback && Math.hypot(m[0] - fallback[0], m[1] - fallback[1], m[2] - fallback[2]) > 9) return fallback;
    return m.slice();
  };

  Client.prototype.lookDirection = function () {
    var cp = Math.cos(this.local.pitch);
    return [Math.sin(this.local.yaw) * cp, Math.sin(this.local.pitch),
            Math.cos(this.local.yaw) * cp];
  };

  /* A tracer: where it ends is found along the line the shot was aimed
     on (from ``origin``, the eye); where it starts is ``from`` -- the
     muzzle -- when there is one. */
  Client.prototype.spawnTracer = function (origin, dir, maxRange, colour, from) {
    var distance = this.physics
      ? this.physics.rayDistance(origin, dir, maxRange) : maxRange;
    // stop the tracer at the first player it would pass through
    var self = this;
    Object.keys(this.players).forEach(function (id) {
      var player = self.players[id];
      if (!player.alive) return;
      var hit = rayBox(origin, dir,
                       [player.pos[0] - 1.6, player.pos[1], player.pos[2] - 1.0],
                       [player.pos[0] + 1.6, player.pos[1] + 5.4, player.pos[2] + 1.0]);
      if (hit !== null && hit < distance) distance = hit;
    });
    if (this.survival) distance = this.survival.rayHit(origin, dir, distance);
    if (this.arena) distance = this.arena.rayHit(origin, dir, distance);
    var end = [origin[0] + dir[0] * distance, origin[1] + dir[1] * distance,
               origin[2] + dir[2] * distance];
    // a tab in the background runs no frames to age these out, so keep only
    // the newest few rather than a pile to work through on the way back
    if (this.tracers.length >= 96) this.tracers.splice(0, this.tracers.length - 95);
    this.tracers.push({ a: (from || origin).slice(), b: end, t: 0,
                        c: colour ? GLX.mat.hexToRgb(colour) : null });
    if (distance < maxRange - 0.5) {
      this.particles.burst('impact', end);
    }
  };

  function rayBox(origin, dir, lo, hi) {
    var tmin = 0, tmax = Infinity;
    for (var axis = 0; axis < 3; axis++) {
      var o = origin[axis], d = dir[axis];
      if (Math.abs(d) < 1e-8) {
        if (o < lo[axis] || o > hi[axis]) return null;
        continue;
      }
      var inv = 1 / d;
      var t1 = (lo[axis] - o) * inv, t2 = (hi[axis] - o) * inv;
      if (t1 > t2) { var tmp = t1; t1 = t2; t2 = tmp; }
      tmin = Math.max(tmin, t1); tmax = Math.min(tmax, t2);
      if (tmin > tmax) return null;
    }
    return tmin >= 0 ? tmin : null;
  }

  Client.prototype.updateAmmoHud = function () {
    if (this.stowed) {
      this.hud.setAmmo(null, null, '', false);
      var hidden = document.querySelector('#ammo .souls');
      if (hidden) hidden.style.display = 'none';
      return;
    }
    var item = this.currentWeapon();
    var stats = this.weaponStats();
    var reloading = performance.now() / 1000 < this.reloadUntil;
    // the souls only mean anything with the blade that banks them in hand
    var souls = document.querySelector('#ammo .souls');
    if (souls) souls.style.display = stats.souls ? '' : 'none';
    else if (stats.souls && this.hud.setSouls) this.hud.setSouls(0, stats.souls, 0);
    // a blade (an event world's cutlass or glove too) has no magazine to
    // count, and a world's own kit can say its count means nothing
    if (stats.admin) {
      this.hud.setAmmo('\u221e', null, item ? item.name : '', false);
    } else if (stats.kind === 'melee' || stats.melee || stats.hide_ammo) {
      this.hud.setAmmo(null, null, item ? item.name : '', false);
    } else {
      this.hud.setAmmo(this.ammo[this.slot], this.reserve[this.slot],
                       item ? item.name : '', reloading);
    }
  };

  // ------------------------------------------------------------ simulation
  Client.prototype.step = function (dt) {
    var local = this.local;
    if (!this.physics) return;
    if (!local.alive && this.survival) {
      this.hud.setRespawn(null);      // the dead watch until the next wave
      return;
    }
    if (!local.alive && this.arena && this.arena.isWatching()) {
      this.hud.setRespawn(null);      // out of the round: watching it
      return;
    }
    if (!local.alive) {
      var remaining = this.respawnAt - performance.now() / 1000;
      this.hud.setRespawn(Math.max(0, remaining), this.deadBy);
      if (remaining <= 0) this.hud.setRespawn(0, this.deadBy);
      return;
    }
    var speed = this.constants.walk || 22;
    if (this.keys.sprint) speed *= 0.45;
    if (this.survival) speed *= this.survival.moveScale();
    if (this.arena) speed *= this.arena.moveScale();
    var gear = this.gear;
    if (gear) speed *= Math.max(0.0001, gear.moveScale());
    var held = gear && !gear.canMove();
    var forward = held ? 0 : (this.keys.forward ? 1 : 0) - (this.keys.back ? 1 : 0);
    var strafe = held ? 0 : (this.keys.right ? 1 : 0) - (this.keys.left ? 1 : 0);
    // forward is (sin yaw, cos yaw); screen-right is forward x up, which is
    // (-cos yaw, sin yaw).  Using its negative is what had A and D swapped.
    var sin = Math.sin(local.yaw), cos = Math.cos(local.yaw);
    var wishX = sin * forward - cos * strafe;
    var wishZ = cos * forward + sin * strafe;
    var length = Math.hypot(wishX, wishZ);
    if (length > 0.001) { wishX /= length; wishZ /= length; }

    var accel = local.grounded ? 90 : 26;
    var targetX = wishX * speed, targetZ = wishZ * speed;
    local.vel[0] += (targetX - local.vel[0]) * Math.min(1, accel * dt / speed);
    local.vel[2] += (targetZ - local.vel[2]) * Math.min(1, accel * dt / speed);
    if (length < 0.001 && local.grounded) {
      var friction = Math.max(0, 1 - 12 * dt);
      local.vel[0] *= friction;
      local.vel[2] *= friction;
    }
    if (this.keys.jump && local.grounded &&
        (!this.survival || this.survival.canJump()) && (!gear || gear.canJump()) &&
        (!this.arena || this.arena.canJump())) {
      local.vel[1] = (this.constants.jump || 34) * (this.arena ? this.arena.jumpScale() : 1);
      local.grounded = false;
      this.audio.play('jump', { volume: 0.35 });
    }
    local.vel[1] -= (this.constants.gravity || 62) * (gear ? gear.gravityScale() : 1) *
      (this.arena ? this.arena.gravityScale() : 1) * dt;
    if (local.vel[1] < -140) local.vel[1] = -140;

    var result = this.physics.move(local, dt);
    if (this.arena) this.arena.afterStep(local, result, dt);
    if (this.survival) this.survival.afterStep(local, dt);
    if (result.landed) {
      this.audio.play('land', { volume: 0.4 });
      this.particles.burst('dust', [local.pos[0], local.pos[1], local.pos[2]]);
    }
    local.grounded = result.grounded;

    var horizontal = Math.hypot(local.vel[0], local.vel[2]);
    if (!local.grounded) local.anim = local.vel[1] > 1 ? 'jump' : 'fall';
    else if (horizontal > speed * 0.65) local.anim = 'run';
    else if (horizontal > 1.5) local.anim = 'walk';
    else local.anim = 'idle';
    this.bob += horizontal * dt * 0.6;

    if (local.pos[1] < (this.map.kill_y || -60) + 2) {
      // the server will confirm the death; stop falling forever
      local.vel[1] = Math.max(local.vel[1], -40);
    }
    this.recoil *= Math.max(0, 1 - dt * 7);
    if (this.plugin && this.plugin.afterStep) this.plugin.afterStep(local, dt);
  };

  Client.prototype.sendInput = function () {
    this.net.send({
      t: 'in',
      p: [round2(this.local.pos[0]), round2(this.local.pos[1]), round2(this.local.pos[2])],
      v: [round2(this.local.vel[0]), round2(this.local.vel[1]), round2(this.local.vel[2])],
      y: round3(this.local.yaw), pi: round3(this.local.pitch),
      a: this.local.anim, g: this.local.grounded ? 1 : 0
    });
  };

  function round2(v) { return Math.round(v * 100) / 100; }
  function round3(v) { return Math.round(v * 1000) / 1000; }

  // ------------------------------------------------------------- rendering
  Client.prototype.rebuildStatic = function () {
    if (!this.staticParts) return;
    var parts = this.staticParts;
    if (this.extras) parts = parts.concat(this.extras.staticExtras());
    this.renderer.buildStatic(parts);
  };

  Client.prototype.cameraPosition = function () {
    if (this.survival && this.survival.isWatching()) {
      var watching = this.survival.camera();
      if (watching) return watching;
    }
    if (this.arena) {
      var view = this.arena.camera();
      if (view) return view;
    }
    if (!this.thirdPerson) {
      // EYE_HEIGHT sits a little above the middle of the head; the chase
      // camera below deliberately keeps the older, lower pivot.
      var eye = [this.local.pos[0], this.local.pos[1] + Avatar.EYE_HEIGHT,
                 this.local.pos[2]];
      var sway = Math.sin(this.bob * 2) * 0.06;
      eye[1] += sway;
      if (this.survival) eye[1] -= this.survival.eyeDrop();
      return { eye: eye, yaw: this.local.yaw, pitch: this.local.pitch };
    }
    var eye = [this.local.pos[0], this.local.pos[1] + Avatar.CHASE_PIVOT,
               this.local.pos[2]];
    // Classic over-the-shoulder chase camera, pulled in when a wall is close
    // but never so close that it ends up inside the character.
    var dir = this.lookDirection();
    var back = [-dir[0], -dir[1], -dir[2]];
    var wanted = 17;
    var minimum = 5.0;
    var side = [Math.cos(this.local.yaw), 0, -Math.sin(this.local.yaw)];
    var pivot = [eye[0] + side[0] * 1.2, eye[1] + 1.3, eye[2] + side[2] * 1.2];
    var distance = wanted;
    if (this.physics) {
      var clear = this.physics.rayDistance(pivot, back, wanted + 2) - 1.6;
      distance = Math.min(wanted, Math.max(minimum, clear));
    }
    return {
      eye: [pivot[0] + back[0] * distance, pivot[1] + back[1] * distance,
            pivot[2] + back[2] * distance],
      yaw: this.local.yaw, pitch: this.local.pitch
    };
  };

  Client.prototype.render = function (dt) {
    var renderer = this.renderer;
    renderer.resize();
    renderer.beginFrame(dt);
    var camera = this.cameraPosition();
    var jolt = this.arena ? this.arena.jolt()
      : (this.plugin && this.plugin.jolt ? this.plugin.jolt() : null);
    if (jolt) {
      camera = { eye: [camera.eye[0] + jolt[0], camera.eye[1] + jolt[1], camera.eye[2] + jolt[2]],
                 yaw: camera.yaw + (jolt[3] || 0), pitch: camera.pitch };
    }
    renderer.setCamera(camera.eye, camera.yaw, camera.pitch, this.currentFov());

    var time = this.time;
    var self = this;

    // ---- remote players
    Object.keys(this.players).forEach(function (id) {
      var player = self.players[id];
      var lerp = Math.min(1, dt * 16);
      player.pos[0] += (player.target[0] - player.pos[0]) * lerp;
      player.pos[1] += (player.target[1] - player.pos[1]) * lerp;
      player.pos[2] += (player.target[2] - player.pos[2]) * lerp;
      if (!player.alive) {
        self.renderer.dropTag('p' + player.id);
        self.particles.clearEmitter('hat' + player.id);
        return;
      }
      var holding = (player.avatar.hotbar || [])[player.slot] || null;
      var parts = Avatar.build(player.avatar, {
        position: player.pos, yaw: player.yaw, pitch: player.pitch,
        time: time, holding: holding,
        // the player record carries the pose from frame to frame, so a
        // change of animation state eases in rather than snapping
        pose: Avatar.smoothPose(player, player.anim, time + player.id, 0,
                                player.avatar, dt)
      });
      // where their gun's muzzle is this frame: their shots leave from it
      player.muzzle = parts.muzzle || null;
      player.muzzleAt = performance.now();
      if (self.survival) parts = self.survival.layDown(parts, player);
      if (self.gear && player.bits) parts = self.gear.avatarParts(player, parts, time);
      if (self.arena) {
        if (self.arena.hidden(player)) { self.renderer.dropTag('p' + player.id); return; }
        parts = self.arena.avatarParts(player, parts, false);
      }
      parts.forEach(function (part) { renderer.push(part); });
      self.drawShadow(player.pos);
      var hat = (player.avatar.items || {}).hat;
      if (self.arena && self.arena.disguised(player)) {
        self.particles.clearEmitter('hat' + player.id);
        hat = null;
      }
      if (hat && hat.tier === 'unusual' && hat.effect_def && Settings.particles) {
        self.particles.setEmitter('hat' + player.id, hat.effect_def,
                                  Avatar.hatAnchor(player.pos, player.yaw, hat));
      }
      if (Settings.showNames) {
        var distance = Math.hypot(player.pos[0] - camera.eye[0],
                                  player.pos[1] - camera.eye[1],
                                  player.pos[2] - camera.eye[2]);
        if (distance < 320) {
          var scale = Math.max(0.85, Math.min(3.4, 0.85 + distance * 0.011));
          var colour = player.team === 'red' ? '#ff9a90'
            : (player.team === 'blue' ? '#9ecbff' : '#ffe08a');
          var custom = self.arena ? self.arena.nameTag(player) : null;
          if (custom && custom.hide) return;
          if (custom && custom.colour) colour = custom.colour;
          // Whose health you may read is a per-world rule.  Worlds that set
          // ``ally_health_only`` show it for your own side and give you
          // nothing but a name for the other one, so knowing an enemy is
          // one shot from dying is something you have to be paying
          // attention to rather than something the HUD hands you.
          var ally = player.team === self.myTeam;
          var show = self.world.mode !== 'endless' && !!player.team &&
            (self.world.ally_health_only ? ally : !ally);
          var sub = show ? Math.max(0, Math.round(player.health)) + ' hp' : '';
          if (custom && custom.sub !== undefined) sub = custom.sub;
          renderer.queueTag('p' + player.id, player.name, colour, sub,
                            [player.pos[0], player.pos[1] + 7.6, player.pos[2]],
                            scale);
        }
      }
    });

    // ---- own avatar
    var holdingSelf = this.currentWeapon();
    var watching = this.survival && this.survival.isWatching();
    var forced = this.arena && this.arena.forcesThird();
    if (this.local.alive) {
      if (this.thirdPerson || watching || forced) {
        var parts = Avatar.build(this.avatar, {
          position: this.local.pos, yaw: this.local.yaw, pitch: this.local.pitch,
          time: time, holding: holdingSelf,
          pose: Avatar.smoothPose(this.local, this.local.anim, time, 0,
                                  this.avatar, dt)
        });
        this.localMuzzle = parts.muzzle || null;
        this.localMuzzleAt = performance.now();
        if (this.survival && this.survival.me.downed) {
          parts = this.survival.layDown(parts, { id: this.myId, pos: this.local.pos,
                                                 yaw: this.local.yaw }, true);
        }
        if (this.arena) {
          parts = this.arena.avatarParts({ id: this.myId, pos: this.local.pos,
                                           yaw: this.local.yaw, team: this.myTeam,
                                           avatar: this.avatar, alive: true }, parts, true);
        }
        parts.forEach(function (part) { renderer.push(part); });
      } else {
        var viewParts = Avatar.viewModel(this.avatar, holdingSelf, {
          eye: camera.eye, forward: renderer.forward, right: renderer.right,
          up: renderer.up
        }, { x: Math.sin(this.bob) * 0.03, y: Math.abs(Math.cos(this.bob)) * 0.02,
             recoil: this.recoil });
        viewParts.forEach(function (part) { renderer.push(part); });
        // in first person a shot leaves the gun in your hand, not your eye
        this.localMuzzle = holdingSelf ? viewParts.muzzle : null;
        this.localMuzzleAt = performance.now();
      }
      this.drawShadow(this.local.pos);
      var myHat = (this.avatar.items || {}).hat;
      if (forced) {
        this.particles.clearEmitter('hatme');
        myHat = null;
      }
      if (myHat && myHat.tier === 'unusual' && myHat.effect_def && Settings.particles
          && this.thirdPerson) {
        this.particles.setEmitter('hatme', myHat.effect_def,
                                  Avatar.hatAnchor(this.local.pos, this.local.yaw, myHat));
      }
    }

    // ---- pets, at their owners' sides
    if (this.pets) this.pets.frame(dt, time, camera);

    // ---- projectiles
    Object.keys(this.projectiles).forEach(function (id) {
      var proj = self.projectiles[id];
      if (!proj.p) return;
      var real = proj.p;
      if (proj.off) {
        var k = 1 - (performance.now() - (proj.born || 0)) / 300;
        if (k > 0) {
          k *= k;
          proj.p = [real[0] + proj.off[0] * k, real[1] + proj.off[1] * k, real[2] + proj.off[2] * k];
        } else {
          proj.off = null;
        }
      }
      try {
        self.drawProjectile(proj, renderer, dt);
      } finally {
        proj.p = real;
      }
    });

    // ---- tracers
    for (var i = 0; i < this.tracers.length; i++) {
      var tracer = this.tracers[i];
      tracer.t += dt;
      if (tracer.t > 0.09) { this.tracers.splice(i, 1); i--; continue; }
      var dx = tracer.b[0] - tracer.a[0];
      var dy = tracer.b[1] - tracer.a[1];
      var dz = tracer.b[2] - tracer.a[2];
      var length = Math.hypot(dx, dy, dz);
      if (length < 0.5) continue;
      var yaw = Math.atan2(dx, dz);
      var pitch = -Math.asin(dy / length);
      renderer.pushRaw('box',
        tracer.a[0] + dx * 0.5, tracer.a[1] + dy * 0.5, tracer.a[2] + dz * 0.5,
        pitch, yaw, 0, 0.09, 0.09, length,
        tracer.c || [1, 0.93, 0.6], 0.7 * (1 - tracer.t / 0.09), 0, 2, 0.9, null);
    }

    if (this.extras) this.extras.draw(renderer, this.state, time, dt);
    if (this.survival) this.survival.draw(renderer, dt);
    if (this.arena) this.arena.draw(renderer, dt, time);
    if (this.plugin && this.plugin.draw) this.plugin.draw(renderer, dt, time);
    if (this.gear) this.gear.draw(renderer, dt, time);
    this.particles.update(dt);
    renderer.render();
    this.particles.draw(renderer);
  };

  Client.prototype.drawShadow = function (position) {
    if (!this.physics) return;
    var drop = this.physics.rayDistance([position[0], position[1] + 0.4, position[2]],
                                        [0, -1, 0], 40);
    if (drop >= 40) return;
    var y = position[1] + 0.4 - drop + 0.06;
    var fade = Math.max(0.06, 0.34 - drop * 0.012);
    this.renderer.pushRaw('cyl', position[0], y, position[2], 0, 0, 0,
                          4.6, 0.06, 3.6, [0.1, 0.12, 0.14], fade, 0, 0, 0.9, null);
  };

  // ------------------------------------------------------------------ loop
  Client.prototype.loop = function (now) {
    requestAnimationFrame(this.loop);
    var dt = Math.min(0.1, (now - this.lastFrame) / 1000);
    this.lastFrame = now;
    this.time += dt;
    this.fps += ((1 / Math.max(0.0001, dt)) - this.fps) * 0.08;

    if (this.physics && !this.paused) {
      this.accumulator += dt;
      var steps = 0;
      while (this.accumulator >= 1 / 120 && steps < 8) {
        this.step(1 / 120);
        this.accumulator -= 1 / 120;
        steps++;
      }
      this.sendTimer += dt;
      if (this.sendTimer >= SEND_RATE) {
        this.sendTimer = 0;
        if (this.net.connected) this.sendInput();
      }
      if (this.firing) {
        var stats = this.weaponStats();
        if (stats.auto || stats.kind === 'melee') this.tryFire();
      }
      if (performance.now() / 1000 >= this.reloadUntil && this.wasReloading) {
        this.wasReloading = false;
        this.updateAmmoHud();
      } else if (performance.now() / 1000 < this.reloadUntil) {
        this.wasReloading = true;
      }
    }
    if (this.renderer && !this.renderer.failed && this.map) this.render(dt);
    var perf = document.getElementById('perf');
    if (perf && this.renderer && this.renderer.stats) {
      perf.textContent = Math.round(this.fps) + ' fps  ' +
        this.renderer.stats.instances + ' parts';
    }
  };

  document.addEventListener('DOMContentLoaded', function () {
    if (!window.BH || !BH.world) return;
    // Remember the page the player launched from before anything navigates,
    // so the pause menu's Quit can put them back on it.
    try {
      if (document.referrer) {
        var ref = new URL(document.referrer);
        if (ref.origin === location.origin && ref.pathname !== location.pathname) {
          sessionStorage.setItem('blockhaven.returnTo', ref.pathname + ref.search);
        }
      }
    } catch (e) {}
    window.gameClient = new Client();
  });

  // A player who leaves the tab entirely (back button, address bar) should not
  // be left stuck in fullscreen.
  window.addEventListener('pagehide', function () {
    if (window.gameClient) window.gameClient.restoreFullscreen();
  });

  global.GameClient = Client;
})(window);
