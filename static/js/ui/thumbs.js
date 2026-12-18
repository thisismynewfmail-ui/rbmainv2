/* BLOCKHAVEN site -- 3D previews.
   One hidden WebGL canvas renders every item icon, avatar thumbnail and world
   preview on the page, then blits the result into the visible 2D canvases. */
(function (global) {
  'use strict';

  var Thumbs = {
    ready: false,
    catalog: null,
    avatarCache: {},
    imageCache: {},
    queue: [],
    working: false
  };

  var OFFSCREEN = 256;

  function ensureRenderer() {
    if (Thumbs.renderer || Thumbs.failed) return Thumbs.renderer;
    var canvas = document.createElement('canvas');
    canvas.width = OFFSCREEN;
    canvas.height = OFFSCREEN;
    // An explicit CSS size pins clientWidth, so the buffer below is exactly
    // OFFSCREEN square whatever the display's pixel ratio is.
    canvas.style.position = 'absolute';
    canvas.style.left = '-10000px';
    canvas.style.width = OFFSCREEN + 'px';
    canvas.style.height = OFFSCREEN + 'px';
    document.body.appendChild(canvas);
    var renderer = new Renderer(canvas, { preserveDrawingBuffer: true,
                                          antialias: true, transparent: true });
    if (renderer.failed) { Thumbs.failed = true; return null; }
    renderer.renderScale = 1;
    renderer.pixelRatio = 1;
    renderer.resize();
    renderer.far = 400;
    renderer.setSky({ top: '#a8cdea', horizon: '#f0f6fb', sun: [0.4, 0.8, 0.4],
                      clouds: 0.0, tint: '#ffffff' });
    renderer.fogColor = [0.94, 0.96, 0.98];
    Thumbs.renderer = renderer;
    Thumbs.particles = new Particles(renderer.gl);
    return renderer;
  }

  function fetchJSON(url) {
    return fetch(url, { headers: { 'X-Requested-With': 'fetch' } })
      .then(function (r) { return r.json(); });
  }

  Thumbs.loadCatalog = function () {
    if (Thumbs.catalogPromise) return Thumbs.catalogPromise;
    Thumbs.catalogPromise = fetchJSON('/api/catalog').then(function (data) {
      Thumbs.catalog = {};
      (data.items || []).forEach(function (item) { Thumbs.catalog[item.id] = item; });
      Thumbs.tiers = data.tiers || {};
      Thumbs.effects = data.effects || {};
      Thumbs.palette = data.palette || [];
      // random looks draw from the trimmed palette (see
      // catalog.RANDOM_EXCLUDED_COLORS); the editor keeps the full one
      Thumbs.randomPalette = data.random_palette || [];
      return Thumbs.catalog;
    }).catch(function () { Thumbs.catalog = {}; return {}; });
    return Thumbs.catalogPromise;
  };

  Thumbs.loadAvatar = function (username) {
    if (Thumbs.avatarCache[username]) return Promise.resolve(Thumbs.avatarCache[username]);
    return fetchJSON('/api/avatar/' + encodeURIComponent(username))
      .then(function (data) {
        Thumbs.avatarCache[username] = data.avatar || null;
        return data.avatar;
      }).catch(function () { return null; });
  };

  /* Characters are always shown against a night sky, in both themes.  The rig
     is lit for a dark background, the panels behind these canvases are dark in
     both palettes (see --preview-bg), and an avatar whose skin tone shifted
     every time somebody flipped the theme toggle read as a rendering fault
     rather than as a theme.  Item icons are the exception -- they sit on their
     own tier-coloured tile and keep the bright sky. */
  var AVATAR_SKY = { top: '#33455a', horizon: '#4a6180', sun: [0.4, 0.8, 0.35],
                     clouds: 0.0, tint: '#7b96b4' };
  var AVATAR_AMBIENT = '#6d86a2';

  var THUMB_FOV = 40;

  /* Place the camera so the subject's bounding box fits the frame exactly.

     Fitting a sphere (or, as before, guessing from the box's largest side)
     wastes room on a tall thin character and crops anything whose interesting
     surface sits near the camera -- a face decal is a head-radius closer than
     the centre the distance was measured from, which is what made every face
     thumbnail a close-up of one eye.  Projecting the eight corners into the
     camera basis and solving for the distance handles both: ``padding`` 1.0
     is a tight fit and anything above it is margin. */
  function frameCamera(renderer, parts, padding, angle, tilt) {
    var min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9];
    parts.forEach(function (part) {
      for (var i = 0; i < 3; i++) {
        min[i] = Math.min(min[i], part.p[i] - part.s[i] * 0.5);
        max[i] = Math.max(max[i], part.p[i] + part.s[i] * 0.5);
      }
    });
    if (min[0] > max[0]) { min = [-1, -1, -1]; max = [1, 1, 1]; }
    var centre = [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2];
    var half = [Math.max(0.05, (max[0] - min[0]) / 2),
                Math.max(0.05, (max[1] - min[1]) / 2),
                Math.max(0.05, (max[2] - min[2]) / 2)];

    angle = angle === undefined ? -0.55 : angle;
    tilt = tilt === undefined ? 0.28 : tilt;
    // unit vector from the subject towards the camera
    var away = [Math.sin(angle) * Math.cos(tilt), Math.sin(tilt),
                Math.cos(angle) * Math.cos(tilt)];
    var forward = [-away[0], -away[1], -away[2]];
    var right = [-forward[2], 0, forward[0]];
    var rlen = Math.hypot(right[0], right[2]) || 1;
    right = [right[0] / rlen, 0, right[2] / rlen];
    var up = [
      right[1] * forward[2] - right[2] * forward[1],
      right[2] * forward[0] - right[0] * forward[2],
      right[0] * forward[1] - right[1] * forward[0]
    ];

    var tanY = Math.tan((THUMB_FOV * 0.5) * Math.PI / 180);
    var tanX = tanY * Math.max(0.2, renderer.aspect || 1);
    var distance = 0.1;
    for (var cx = -1; cx <= 1; cx += 2) {
      for (var cy = -1; cy <= 1; cy += 2) {
        for (var cz = -1; cz <= 1; cz += 2) {
          var v = [cx * half[0], cy * half[1], cz * half[2]];
          var px = v[0] * right[0] + v[1] * right[1] + v[2] * right[2];
          var py = v[0] * up[0] + v[1] * up[1] + v[2] * up[2];
          var pz = v[0] * forward[0] + v[1] * forward[1] + v[2] * forward[2];
          // a corner is in shot when |px| <= (d + pz) * tanX, and likewise in y
          distance = Math.max(distance, Math.abs(px) / tanX - pz,
                              Math.abs(py) / tanY - pz);
        }
      }
    }
    distance *= (padding === undefined ? 1.05 : padding);
    distance = Math.max(distance, half[2] + 0.4);
    var eye = [centre[0] + away[0] * distance,
               centre[1] + away[1] * distance,
               centre[2] + away[2] * distance];
    renderer.setCameraMatrix(eye, centre, THUMB_FOV);
    return { centre: centre, radius: Math.hypot(half[0], half[1], half[2]),
             distance: distance };
  }

  function renderParts(parts, options) {
    var renderer = ensureRenderer();
    if (!renderer) return null;
    options = options || {};
    renderer.setSky(options.sky || { top: '#bcdcf5', horizon: '#f4f9fc',
                                     sun: [0.45, 0.8, 0.35], clouds: 0, tint: '#ffffff' });
    renderer.buildStatic([]);
    renderer.beginFrame(0.016);
    parts.forEach(function (part) { renderer.push(part); });
    // a sign ("t~...") is painted the first time a part asks for it, which
    // is after beginFrame's upload: send the atlas again or it draws blank
    renderer.refreshAtlas();
    // ``frame`` lets a tile draw the whole character but fit the camera to
    // one piece of it, which is what a belt needs: shown where it is worn,
    // close enough to see.
    frameCamera(renderer, options.frame && options.frame.length ? options.frame : parts,
                options.padding, options.angle, options.tilt);
    if (options.effect && Thumbs.particles && Thumbs.effects) {
      var def = Thumbs.scaleEffect(Thumbs.effectDef(options.effect),
                                   options.effectScale);
      if (def) {
        Thumbs.particles.count = 0;
        Thumbs.particles.emitters = {};
        var anchor = options.anchor || [0, 0, 0];
        for (var step = 0; step < 90; step++) {
          Thumbs.particles.setEmitter('thumb', def, anchor);
          Thumbs.particles.update(1 / 60);
        }
      }
    }
    renderer.render();
    if (options.effect && Thumbs.particles) Thumbs.particles.draw(renderer);
    return renderer.canvas;
  }

  /* Keep a copy of a render at the source's own size.  Hard-coding a size
     here silently crops the picture whenever the WebGL buffer is larger. */
  function snapshot(source) {
    var copy = document.createElement('canvas');
    copy.width = source.width;
    copy.height = source.height;
    copy.getContext('2d').drawImage(source, 0, 0);
    return copy;
  }

  function blit(target, source) {
    var ctx = target.getContext('2d');
    if (!ctx) return;
    ctx.clearRect(0, 0, target.width, target.height);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(source, 0, 0, target.width, target.height);
  }

  // --------------------------------------------------------- unusual effects
  /* An Unusual effect is authored for a whole character standing in a world.
     An item tile frames one hat from a couple of units away, so the same
     numbers would throw particles clean off the tile.  This shrinks the
     effect to the piece it is sitting on -- every length in the definition,
     so the plume keeps its shape instead of turning into a puff of confetti
     -- and the caller pads the camera to leave the plume somewhere to go. */
  var EFFECT_TILE_SCALE = 0.42;

  Thumbs.scaleEffect = function (def, factor) {
    if (!def) return null;
    if (!factor || factor === 1) return def;
    var out = {};
    for (var key in def) { if (def.hasOwnProperty(key)) out[key] = def[key]; }
    var size = def.size || [0.3, 0.5];
    var rise = def.rise || [0.5, 1.2];
    out.size = [size[0] * factor, size[1] * factor];
    out.rise = [rise[0] * factor, rise[1] * factor];
    out.radius = (def.radius === undefined ? 0.5 : def.radius) * factor;
    out.spread = (def.spread || 0.4) * factor;
    out.gravity = (def.gravity || 0) * factor;
    out.grow = (def.grow || 0) * factor;
    return out;
  };

  Thumbs.effectDef = function (effect) {
    if (!effect || !Thumbs.effects) return null;
    return Thumbs.effects[effect] || null;
  };

  /* Emit from the crown of the piece rather than from a fixed height, so a
     tall hat throws its flames from the top of the hat and a flat cap does
     not spit them out of its own brim. */
  function topOf(parts) {
    var top = -1e9, x = 0, z = 0, n = 0;
    parts.forEach(function (piece) {
      top = Math.max(top, piece.p[1] + piece.s[1] * 0.5);
      x += piece.p[0]; z += piece.p[2]; n++;
    });
    if (!n) return [0, 0.35, 0];
    return [x / n, top + 0.10, z / n];
  }

  // ------------------------------------------------------------ item icons
  /* Pets (static/js/engine/pet.js) and what they wear.  A pet is shown as
     herself, smiling; a piece of her wardrobe is shown worn by a pet in
     plain colours, with the camera framed on the piece -- a pin is a
     close-up of a chest, wings are seen from behind. */
  var PET_MANNEQUIN = { hair: '#6b5a4c', outfit: '#d7dde4', accent: '#b9c3cf',
                        eyes: '#5b7da8', legs: '#3a3f48', skin: '#f0cfb4' };
  // where the camera stands for each slot, and what it frames: the piece
  // and the part of her it is worn on (pet.js tags parts with ``k``)
  var PET_TILE = {
    pet_hat:  { angle: -0.5, tilt: 0.22, padding: 1.08, on: 'head' },
    pet_face: { angle: 0.22, tilt: 0.04, padding: 1.0, on: 'head' },
    // a chibi's chin hides her collar from above, so neckwear and pins are
    // shot from a little below
    pet_neck: { angle: -0.3, tilt: -0.34, padding: 1.15, on: 'torso' },
    pet_pin:  { angle: -0.28, tilt: -0.14, padding: 1.25, on: 'torso' },
    pet_back: { angle: Math.PI * 0.82, tilt: 0.02, padding: 1.12, on: 'torso' },
    pet_top:  { angle: -0.42, tilt: 0.12, padding: 1.06, on: 'all' }
  };

  Thumbs.PET_SPOT = [2.15, 0, 0.8];
  Thumbs.PET_YAW = -0.5;

  function petTilePose(species) {
    var pose = Pet.act('idle', 0.6);
    pose.eyes = species.eyes || 'happy';
    pose.mouth = species.mouth || 'smile';
    pose.blush = 0.35;
    return pose;
  }

  function petItemParts(item, slot, data) {
    if (!global.Pet) return { parts: [], angle: 0, tilt: 0, padding: 1 };
    if (slot === 'pet') {
      var pet = { species: data.species, colors: data.colors, tags: data.tags, items: {} };
      var sp = Pet.species(pet);
      var pose = petTilePose(sp);
      pose.headRoll = 0.12; pose.armRZ = 0.3;
      return { parts: Pet.build(pet, { position: [0, 0, 0], yaw: 0.25, pose: pose, time: 0.6 }),
               angle: -0.32, tilt: 0.12, padding: 1.06 };
    }
    var worn = { species: 'fern', colors: PET_MANNEQUIN, items: {} };
    worn.items[slot] = { item_id: item.id, slot: slot, data: data };
    var parts = Pet.build(worn, { position: [0, 0, 0], yaw: 0,
                                  pose: petTilePose(Pet.species(worn)) });
    var tile = PET_TILE[slot] || PET_TILE.pet_top;
    var frame = tile.on === 'all' ? null : parts.filter(function (p) {
      return p.k === 'worn' || p.k === tile.on;
    });
    return { parts: parts, frame: frame, angle: tile.angle, tilt: tile.tilt,
             padding: tile.padding };
  }

  Thumbs.itemParts = function (item, effect) {
    var slot = item.slot;
    var data = item.data || {};
    if (slot === 'pet' || (slot && slot.indexOf('pet_') === 0)) {
      return petItemParts(item, slot, data);
    }
    if (slot === 'crate' || slot === 'key') {
      // crates and keys are objects, shown on their own and from a little
      // above, the way they sit on a shelf
      var objParts = (data.parts || []).map(function (piece) {
        return { t: piece.t || 'box', p: piece.p.slice(), s: piece.s.slice(),
                 c: piece.c, r: piece.r, m: piece.m, a: piece.a, dw: piece.dw,
                 decSlot: piece.decal ? Textures.decal(piece.decal) : null };
      });
      return slot === 'crate'
        ? { parts: objParts, angle: -0.58, tilt: 0.34, padding: 1.10 }
        : { parts: objParts, angle: -0.30, tilt: 0.30, padding: 1.08 };
    }
    if (slot === 'hat' || slot === 'back') {
      var parts = (data.parts || []).map(function (piece) {
        return { t: piece.t || 'box', p: piece.p.slice(), s: piece.s.slice(),
                 c: piece.c, r: piece.r, m: piece.m, a: piece.a, dw: piece.dw,
                 decSlot: piece.decal ? Textures.decal(piece.decal) : null };
      });
      if (!parts.length) parts.push({ t: 'box', p: [0, 0, 0], s: [1, 1, 1], c: '#c8cbcd' });
      // an effect needs headroom above the piece or the plume is guillotined
      return { parts: parts, angle: -0.62, tilt: 0.15,
               padding: effect ? 1.52 : 1.12,
               effectScale: EFFECT_TILE_SCALE,
               anchor: topOf(parts) };
    }
    if (slot === 'usable') {
      var weaponParts = (data.parts || []).map(function (piece) {
        return { t: piece.t || 'box', p: piece.p.slice(), s: piece.s.slice(),
                 c: piece.c, r: piece.r, m: piece.m, dw: piece.dw,
                 decSlot: piece.decal ? Textures.decal(piece.decal) : null };
      });
      return { parts: weaponParts, angle: -1.15, tilt: 0.42, padding: 1.08 };
    }
    // wearable clothing/faces are shown on a mannequin
    var descriptor = {
      colors: { head: '#f5cd30', torso: '#c8cbcd', left_arm: '#f5cd30',
                right_arm: '#f5cd30', left_leg: '#a3a2a5', right_leg: '#a3a2a5' },
      body_type: Thumbs.mannequinBody || 'male',
      items: {}
    };
    descriptor.items[slot] = { item_id: item.id, slot: slot, data: data,
                               tier: 'normal' };
    if (slot !== 'face') {
      descriptor.items.face = { item_id: 'face_smile', slot: 'face',
                                data: (Thumbs.catalog.face_smile || {}).data };
    }
    var faceOn = slot === 'face';
    var body = Avatar.build(descriptor, { position: [0, 0, 0],
                                          yaw: faceOn ? 0 : 0.4,
                                          pose: Avatar.pose('idle', 0, 0,
                                                            descriptor) });
    if (faceOn) {
      // head only, picked by rig tag rather than a height guess so the crop
      // survives any change to the proportions
      return { parts: body.filter(function (p) { return p.k === 'head'; }),
               angle: 0.0, tilt: 0.02, padding: 1.05 };
    }
    if (slot === 'pants') {
      return { parts: body, angle: -0.4, tilt: -0.1, padding: 1.06 };
    }
    if (slot === 'hair') {
      // worn on the head, so the tile is of the head
      return { parts: body, frame: body.filter(function (p) {
                 return p.k === 'head' || p.k === 'hair'; }),
               angle: -0.28, tilt: 0.12, padding: 1.22 };
    }
    if (slot === 'belt') {
      // the whole mannequin, framed on the waist it is worn round
      return { parts: body, frame: body.filter(function (p) { return p.k === 'hips'; }),
               angle: -0.34, tilt: 0.06, padding: 1.72 };
    }
    return { parts: body, angle: -0.45, tilt: 0.18, padding: 1.06 };
  };

  Thumbs.renderItem = function (canvas, itemId, effect) {
    Thumbs.loadCatalog().then(function (catalog) {
      var item = catalog[itemId];
      if (!item) return;
      var key = 'item:' + itemId + ':' + (effect || '') + ':' +
        (Thumbs.mannequinBody || 'male');
      if (Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
      var spec = Thumbs.itemParts(item, effect);
      var source = renderParts(spec.parts, {
        angle: spec.angle, tilt: spec.tilt, padding: spec.padding,
        frame: spec.frame,
        effect: effect, effectScale: spec.effectScale, anchor: spec.anchor
      });
      if (!source) return;
      Thumbs.imageCache[key] = snapshot(source);
      blit(canvas, Thumbs.imageCache[key]);
    });
  };

  /* An item that isn't in the catalogue -- the Admin Tools -- drawn from the
     parts it carries. */
  Thumbs.renderItemData = function (canvas, item, effect) {
    if (!item || !item.data) return;
    var key = 'itemdata:' + item.item_id + ':' + (effect || '');
    if (Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
    var spec = Thumbs.itemParts(item, effect);
    var source = renderParts(spec.parts, {
      angle: spec.angle, tilt: spec.tilt, padding: spec.padding,
      frame: spec.frame, effect: effect, effectScale: spec.effectScale, anchor: spec.anchor
    });
    if (!source) return;
    Thumbs.imageCache[key] = snapshot(source);
    blit(canvas, Thumbs.imageCache[key]);
  };

  /* ---------------------------------------------------------- live effects
     A still frame is the right answer for a wall of item tiles -- it renders
     once and is cached -- but the moment a piece is the subject (the preview
     popup, a pinned item on a profile) a frozen puff of flame reads as a
     drawing rather than an effect.  These run the real emitter at frame rate
     against the shared offscreen renderer and blit it out, and they stop the
     moment the canvas leaves the page, so nothing keeps burning CPU behind a
     closed dialog. */
  var LIVE_MAX = 6;
  var live = [];
  var liveFrame = 0;
  var particlePool = [];

  function borrowParticles() {
    var renderer = ensureRenderer();
    if (!renderer) return null;
    var system = particlePool.pop();
    if (!system) system = new Particles(renderer.gl);
    system.count = 0;
    system.emitters = {};
    system.enabled = true;
    return system;
  }

  function releaseParticles(system) {
    if (!system) return;
    system.count = 0;
    system.emitters = {};
    if (particlePool.length < LIVE_MAX) particlePool.push(system);
  }

  function liveTick(now) {
    var renderer = Thumbs.renderer;
    if (!live.length || !renderer) { liveFrame = 0; return; }
    liveFrame = requestAnimationFrame(liveTick);
    for (var i = live.length - 1; i >= 0; i--) {
      var job = live[i];
      if (!job.canvas.isConnected) { Thumbs.stopLive(job.canvas); continue; }
      var dt = Math.min(0.05, (now - (job.last || now)) / 1000);
      job.last = now;
      // off-screen or in a hidden tab: keep the state, skip the work
      if (document.hidden || !job.canvas.offsetParent) continue;
      // renderWorld borrows the shared buffer at a different size; sit out
      // those frames rather than drawing an item into a 512x288 canvas
      if (renderer.canvas.width !== OFFSCREEN ||
          renderer.canvas.height !== OFFSCREEN) continue;
      renderer.setSky({ top: '#bcdcf5', horizon: '#f4f9fc',
                        sun: [0.45, 0.8, 0.35], clouds: 0, tint: '#ffffff' });
      renderer.buildStatic([]);
      renderer.beginFrame(dt);
      if (job.spin && !job.held) {
        job.angle += dt * job.spin;
        // a turntable bobs a little, so it reads as on show rather than parked
        job.bob = Math.sin(now / 900) * 0.04;
      }
      for (var n = 0; n < job.parts.length; n++) renderer.push(job.parts[n]);
      frameCamera(renderer, job.frame && job.frame.length ? job.frame : job.parts,
                  job.padding, job.angle, job.tilt + (job.bob || 0));
      if (job.def) {
        job.particles.setEmitter('fx', job.def, job.anchor);
        job.particles.update(dt);
      }
      renderer.render();
      if (job.def) job.particles.draw(renderer);
      blit(job.canvas, renderer.canvas);
    }
  }

  Thumbs.stopLive = function (canvas) {
    for (var i = 0; i < live.length; i++) {
      if (live[i].canvas !== canvas) continue;
      releaseParticles(live[i].particles);
      live.splice(i, 1);
      return true;
    }
    return false;
  };

  Thumbs.stopAllLive = function () {
    while (live.length) Thumbs.stopLive(live[live.length - 1].canvas);
  };

  /* Animate one item's Unusual effect into a canvas.  Falls back to the
     ordinary still icon when there is no effect, no WebGL, or when too many
     previews are already running. */
  Thumbs.animateItem = function (canvas, itemId, effect, options) {
    options = options || {};
    // with nothing to animate, a still is all there is to draw -- unless the
    // caller asked for a turntable
    if (!canvas || (!effect && !options.spin)) {
      if (canvas && itemId) Thumbs.renderItem(canvas, itemId, effect);
      return;
    }
    Thumbs.stopLive(canvas);
    Thumbs.loadCatalog().then(function (catalog) {
      var item = catalog[itemId];
      if (!item || !ensureRenderer()) return;
      // draw the still first so the tile is never blank while we spin up
      Thumbs.renderItem(canvas, itemId, effect);
      var def = effect ? Thumbs.effectDef(effect) : null;
      if (!def && !options.spin) return;
      if (live.length >= LIVE_MAX) {
        // the oldest turntable gives way to the one just asked for
        if (!options.spin) return;
        Thumbs.stopLive(live[0].canvas);
      }
      var spec = Thumbs.itemParts(item, effect);
      var system = borrowParticles();
      if (!system) return;
      var job = {
        canvas: canvas,
        parts: spec.parts,
        angle: spec.angle,
        tilt: spec.tilt,
        padding: spec.padding,
        anchor: spec.anchor || [0, 0.35, 0],
        frame: spec.frame,
        def: def ? Thumbs.scaleEffect(def, options.scale || spec.effectScale) : null,
        particles: system,
        spin: options.spin || 0,
        last: 0
      };
      if (options.padding) job.padding = options.padding;
      // a couple of seconds of pre-roll, so it opens mid-effect not empty
      for (var step = 0; job.def && step < 70; step++) {
        system.setEmitter('fx', job.def, job.anchor);
        system.update(1 / 60);
      }
      live.push(job);
      if (!liveFrame) liveFrame = requestAnimationFrame(liveTick);
    });
  };

  /* ------------------------------------------------------------ any parts
     Badges (and anything else that is not a catalogue item) hand over their
     own part list.  ``prepParts`` resolves the authoring keys the server
     sends (a decal by name) into what the renderer draws. */
  Thumbs.prepParts = function (raw) {
    return (raw || []).map(function (piece) {
      // parts built by a rig (a pet) arrive with their decal already resolved
      return { t: piece.t || 'box', p: piece.p.slice(), s: piece.s.slice(),
               c: piece.c, r: piece.r, m: piece.m, a: piece.a, dw: piece.dw,
               decSlot: piece.decSlot || (piece.decal ? Textures.decal(piece.decal) : null) };
    });
  };

  /* A still of a part list, cached under ``key``. */
  Thumbs.renderPartsTo = function (canvas, raw, options, key) {
    if (!canvas) return;
    if (key && Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
    options = options || {};
    var source = renderParts(Thumbs.prepParts(raw), {
      angle: options.angle, tilt: options.tilt, padding: options.padding
    });
    if (!source) return;
    var copy = snapshot(source);
    if (key) Thumbs.imageCache[key] = copy;
    blit(canvas, copy);
  };

  /* A turntable of a part list.  ``options.def`` is an effect definition
     (not an id) to run round it; ``options.anchor`` where it emits from. */
  Thumbs.animateParts = function (canvas, raw, options) {
    options = options || {};
    if (!canvas || !ensureRenderer()) return null;
    Thumbs.stopLive(canvas);
    if (live.length >= LIVE_MAX) Thumbs.stopLive(live[0].canvas);
    var system = borrowParticles();
    if (!system) return null;
    var job = {
      canvas: canvas,
      parts: Thumbs.prepParts(raw),
      angle: options.angle === undefined ? -0.4 : options.angle,
      tilt: options.tilt === undefined ? 0.1 : options.tilt,
      padding: options.padding || 1.1,
      anchor: options.anchor || [0, 0, 0],
      def: options.def || null,
      particles: system,
      spin: options.spin === undefined ? 0.6 : options.spin,
      last: 0
    };
    for (var step = 0; job.def && step < 60; step++) {
      system.setEmitter('fx', job.def, job.anchor);
      system.update(1 / 60);
    }
    live.push(job);
    if (!liveFrame) liveFrame = requestAnimationFrame(liveTick);
    return job;
  };

  /* The running job for a canvas, so a page can let people turn it. */
  Thumbs.liveJob = function (canvas) {
    for (var i = 0; i < live.length; i++) if (live[i].canvas === canvas) return live[i];
    return null;
  };

  Thumbs.renderAvatarFor = function (canvas, username) {
    var key = 'avatar:' + username;
    if (Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
    Promise.all([Thumbs.loadCatalog(), Thumbs.loadAvatar(username)])
      .then(function (results) {
        var descriptor = results[1];
        if (!descriptor) return;
        var parts = Avatar.build(descriptor, {
          position: [0, 0, 0], yaw: 0.35,
          pose: Avatar.pose('idle', 0, 0, descriptor)
        });
        if (descriptor.pet && global.Pet) {
          // their pet, at her real height, at their side
          var sp = Pet.species(descriptor.pet);
          parts = parts.concat(Pet.build(descriptor.pet, {
            position: Thumbs.PET_SPOT, yaw: Thumbs.PET_YAW + 0.25, pose: petTilePose(sp)
          }));
        }
        var hat = (descriptor.items || {}).hat;
        var source = renderParts(parts, {
          angle: -0.35, tilt: 0.12, padding: 1.07, sky: AVATAR_SKY,
          effect: hat && hat.tier === 'unusual' ? hat.effect : '',
          anchor: hat ? Avatar.hatAnchor([0, 0, 0], 0, hat) : null
        });
        if (!source) return;
        Thumbs.imageCache[key] = snapshot(source);
        blit(canvas, Thumbs.imageCache[key]);
      });
  };

  // --------------------------------------------------------- world previews
  function worldScene(kind, colors) {
    var parts = [];
    function box(p, s, c, extra) {
      var part = { t: 'box', p: p, s: s, c: c };
      if (extra) { for (var k in extra) part[k] = extra[k]; }
      parts.push(part);
    }
    function tree(x, z, scale, leaf) {
      parts.push({ t: 'cyl', p: [x, 2.4 * scale, z], s: [1.2 * scale, 5 * scale, 1.2 * scale], c: '#7c503a' });
      parts.push({ t: 'sph', p: [x, 6.6 * scale, z], s: [6 * scale, 5.4 * scale, 6 * scale], c: leaf || '#287f47' });
    }
    /* ---- Ironvale Relay diorama pieces ------------------------------
       The card is 512x288 and the camera is fixed, so this is composed for
       silhouette first: one tall relay in the middle, a lit keep at each end,
       and the road joining them.  Lit windows do the heavy lifting -- at dusk
       they are what tells you at a glance which end belongs to whom. */
    function lamp(x, z, h) {
      parts.push({ t: 'cyl', p: [x, h / 2, z], s: [0.8, h, 0.8], c: '#3e444b', m: 'metal' });
      box([x, h + 0.6, z], [2.6, 1.0, 1.8], '#fff0c4', { m: 'neon' });
    }
    function windows(x, y, z, count, step, colour, axis) {
      for (var i = 0; i < count; i++) {
        var o = (i - (count - 1) / 2) * step;
        if (axis === 'x') box([x + o, y, z], [2.6, 1.7, 0.4], colour, { m: 'neon' });
        else box([x, y, z + o], [0.4, 1.7, 2.6], colour, { m: 'neon' });
      }
    }
    function bunker(x, z) {
      box([x, 1.5, z], [13, 3, 10], '#8b9198', { st: 1 });
      box([x, 3.4, z], [13.8, 0.8, 10.8], '#c3c9ce');
      box([x, 2.4, z + 5.2], [5, 1.1, 0.4], '#20242a');
    }
    function relayBase(side, roof, dark, neon, banner, at) {
      var bx = side * (at || 27);
      var kx = bx + side * 1.2;
      box([bx, 0.7, 0], [17, 1.4, 21], '#a8aeb4', { st: 1 });
      // the wall that faces the middle, gate punched through the centre
      box([bx - side * 7.7, 3.8, -7.4], [1.8, 6.2, 6], '#c3c9ce');
      box([bx - side * 7.7, 3.8, 7.4], [1.8, 6.2, 6], '#c3c9ce');
      box([bx - side * 7.7, 6, 0], [1.8, 1.8, 9], '#c3c9ce');
      // the keep: pale walls, a roof in the team colour, windows lit for dusk
      box([kx, 4.9, 0], [11.4, 7, 12.4], '#dfe4e8', { st: 1 });
      box([kx, 9, 0], [12.6, 1.4, 13.6], roof, { st: 1 });
      // a thin parapet round the edge, not a lid: the roof has to stay the
      // colour that tells you whose end of the map this is
      box([kx, 10.2, -6.5], [12.6, 1, 0.9], dark);
      box([kx, 10.2, 6.5], [12.6, 1, 0.9], dark);
      box([kx - side * 5.9, 10.2, 0], [0.9, 1, 13.6], dark);
      // roof furniture: a lantern housing and a walkway, so the team colour
      // up there reads as a building rather than a painted rectangle
      box([kx + side * 2.6, 10.4, 0], [4.4, 1.4, 9], '#9aa0a6', { st: 1 });
      box([kx + side * 2.6, 11.2, 0], [1.6, 0.5, 6.4], neon, { m: 'neon' });
      windows(kx, 5.6, 6.4, 3, 3.6, neon, 'x');
      windows(kx - side * 5.9, 5.6, 0, 3, 3.6, neon, 'z');
      // the banner mast you navigate a flag run by
      parts.push({ t: 'cyl', p: [kx, 13.4, 0], s: [0.55, 7, 0.55], c: '#3e444b', m: 'metal' });
      box([kx, 15.2, 2.3], [4.8, 3.2, 0.35], roof, { dec: banner });
      parts.push({ t: 'sph', p: [kx, 17.3, 0], s: [1.2, 1.2, 1.2], c: neon, m: 'neon' });
      // the hatch down into the tunnels, behind the keep
      box([bx + side * 7, 1.55, 0], [4, 0.3, 5], '#f2b01e', { dec: 'hazard' });
    }
    box([0, -1, 0], [90, 2, 60], colors && colors[0] ? '#5aa84f' : '#5aa84f', { st: 1 });
    if (kind === 'ctf') {
      box([-26, 5, -8], [26, 10, 22], '#c8cbcd', { st: 1 });
      box([-26, 11, -8], [28, 2, 24], '#a3a2a5');
      box([-26, 13.5, -8], [6, 3, 6], '#c4281c');
      box([26, 5, -8], [26, 10, 22], '#c8cbcd', { st: 1 });
      box([26, 11, -8], [28, 2, 24], '#a3a2a5');
      box([26, 13.5, -8], [6, 3, 6], '#0d69ac');
      box([0, 0.2, 0], [12, 0.4, 60], '#d8d8d0');
      box([0, 3, 14], [22, 6, 22], '#a3a2a5', { st: 1 });
      box([-6, 8, 14], [2.4, 10, 2.4], '#c8cbcd');
      box([6, 8, 14], [2.4, 10, 2.4], '#c8cbcd');
      box([0, 13.5, 14], [16, 2, 3], '#c8cbcd');
      tree(-38, 18, 1.1); tree(36, 20, 0.9); tree(-14, 24, 0.8);
    } else if (kind === 'payload') {
      parts[0].c = '#c9b48b';
      box([0, 0.3, 0], [80, 0.6, 8], '#b09a72');
      for (var i = -34; i <= 34; i += 6) {
        box([i, 0.8, 0], [4.4, 0.6, 9], '#5f3d1e');
        box([i, 1.3, -3], [4.4, 0.5, 1], '#8f9296', { m: 'metal' });
        box([i, 1.3, 3], [4.4, 0.5, 1], '#8f9296', { m: 'metal' });
      }
      box([-4, 3.4, 0], [10, 5, 6], '#4a4a4a', { m: 'metal' });
      box([-4, 6.6, 0], [7, 2.4, 5], '#b8383b');
      box([-8.5, 1.6, 3.2], [2.6, 2.6, 1.2], '#22262b', { m: 'metal' });
      box([-8.5, 1.6, -3.2], [2.6, 2.6, 1.2], '#22262b', { m: 'metal' });
      box([28, 6, -16], [26, 12, 18], '#b8383b', { st: 1 });
      box([28, 12.6, -16], [28, 1.6, 20], '#8f2b2e');
      box([-30, 6, 16], [24, 12, 16], '#5885a2', { st: 1 });
      box([-30, 12.6, 16], [26, 1.6, 18], '#3f6580');
      box([12, 4, 18], [12, 8, 12], '#8a5a2b', { st: 1 });
    } else if (Thumbs.worldScenes[kind]) {
      // an event world's diorama (static/js/worlds/<id>_thumbs.js)
      parts.length = 0;
      Thumbs.worldScenes[kind].build(parts, worldKit(parts));
    } else if (kind === 'relay') {
      relayScene(parts, box, tree, lamp, windows, bunker, relayBase);
    } else if (kind === 'lastlight' || kind.indexOf('ll_') === 0) {
      lastLightScene(kind, parts, box, tree, lamp, windows);
    } else {
      box([-24, 1.2, 4], [40, 2.4, 34], '#cdd0d3', { st: 1 });
      box([-24, 8, -6], [30, 12, 16], '#c98b5e');
      box([-24, 14.6, -6], [33, 2, 19], '#c4281c', { st: 1 });
      box([-24, 18, 2], [18, 5, 1.4], '#f2b01e', { m: 'neon', dec: 'burger' });
      box([-24, 4, 10], [22, 3.4, 3], '#8a5a2b');
      box([-4, 4, 12], [6, 4, 5], '#a8adb2', { m: 'metal' });
      box([24, 1.2, 4], [36, 2.4, 30], '#cdd0d3', { st: 1 });
      box([24, 4, -2], [16, 6, 10], '#8f9296', { m: 'metal' });
      box([0, 0.4, -22], [90, 0.8, 14], '#b9b9b1');
      tree(38, 22, 1.0); tree(-44, 20, 0.9);
      box([6, 2.2, 22], [10, 4.4, 10], '#e2e2da', { st: 1 });
      box([6, 5, 22], [7, 1.6, 7], '#9fd8e8', { m: 'glass', a: 0.8 });
    }
    return parts;
  }


  /* ---- Ironvale Relay at dusk ---------------------------------------
     The card is a moment from a round rather than a model of the map, shot
     from the road the way the Last Light card is shot from Main Street: a
     red runner coming straight at you with the blue flag on their back, a
     teammate covering, two blue defenders behind them firing down the road,
     and the Relay's mast and both keeps lit up at the far end of it.  The
     ground runs to the horizon and hills close it off, so there is no edge
     of the world to see. */
  var RELAY_LOOKS = {
    red: [{ head: '#f5cd30', torso: '#c4281c', arms: '#c4281c', legs: '#5a1a14' },
          { head: '#c98b5e', torso: '#a82a1e', arms: '#c98b5e', legs: '#3a1410' }],
    blue: [{ head: '#f2d6b6', torso: '#2f86cf', arms: '#2f86cf', legs: '#1b2a55' },
           { head: '#8a5a3c', torso: '#2468a8', arms: '#8a5a3c', legs: '#16223f' }]
  };

  // Faces, so you can see which way each of them is facing: the runner
  // grinning, the defenders not.  (Copies of face_grin and face_angry -- the
  // card can draw before the catalogue has loaded.)
  var RELAY_FACES = {
    face_grin: { shapes: [
      { k: 'ellipse', x: -0.22, y: -0.16, w: 0.11, h: 0.16, c: '#1a1a1a' },
      { k: 'ellipse', x: 0.22, y: -0.16, w: 0.11, h: 0.16, c: '#1a1a1a' },
      { k: 'arc', x: 0.02, y: 0.02, r: 0.34, a0: 0.05, a1: 0.45, w: 0.06, c: '#1a1a1a' },
      { k: 'rect', x: 0.03, y: 0.12, w: 0.3, h: 0.07, c: '#ffffff' }] },
    face_angry: { shapes: [
      { k: 'rect', x: -0.22, y: -0.22, w: 0.24, h: 0.06, c: '#1a1a1a', rot: 0.35 },
      { k: 'rect', x: 0.22, y: -0.22, w: 0.24, h: 0.06, c: '#1a1a1a', rot: -0.35 },
      { k: 'ellipse', x: -0.22, y: -0.08, w: 0.11, h: 0.13, c: '#1a1a1a' },
      { k: 'ellipse', x: 0.22, y: -0.08, w: 0.11, h: 0.13, c: '#1a1a1a' },
      { k: 'arc', x: 0, y: 0.32, r: 0.26, a0: 0.58, a1: 0.92, w: 0.06, c: '#1a1a1a' }] }
  };

  function relayPlayer(parts, x, z, yaw, look, state, time, pitch, y, face) {
    var faceId = face || 'face_angry';
    var desc = { colors: { head: look.head, torso: look.torso, left_arm: look.arms,
                           right_arm: look.arms, left_leg: look.legs, right_leg: look.legs,
                           hips: look.legs },
                 items: { face: { item_id: faceId, slot: 'face', data: RELAY_FACES[faceId] } } };
    Avatar.build(desc, { position: [x, y === undefined ? 0.3 : y, z], yaw: yaw,
                         pitch: pitch || 0, time: time,
                         pose: Avatar.pose(state, time, state === 'run' ? 1 : 0, desc),
                         holding: LL_GUN })
      .forEach(function (part) { parts.push(part); });
  }

  /* A shot down the road: a thin lit streak from the muzzle towards the
     target, stopping short of it, and the flash at the muzzle. */
  function relayTracer(parts, from, to) {
    var dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    var yaw = Math.atan2(dx, dz), pitch = -Math.asin(dy / len);
    var streak = len * 0.55;
    var mid = [from[0] + dx / len * (2 + streak / 2), from[1] + dy / len * (2 + streak / 2),
               from[2] + dz / len * (2 + streak / 2)];
    parts.push({ t: 'box', p: mid, s: [0.14, 0.14, streak], c: '#ffe7a0', m: 'neon', r: [pitch, yaw, 0] });
    parts.push({ t: 'sph', p: [from[0] + dx / len * 1.2, from[1] + dy / len * 1.2, from[2] + dz / len * 1.2],
                 s: [0.9, 0.9, 0.9], c: '#fff3c0', m: 'neon' });
  }

  function relayScene(parts, box, tree, lamp, windows, bunker, relayBase) {
    var ground = parts[0];
    ground.p = [0, -1, -120];
    ground.s = [420, 2, 380];
    ground.c = '#2f5a3a';
    ground.st = 0;

    /* Build something with the shared helpers, then move and scale every
       part it made -- the keeps and the relay are modelled round the origin */
    function placed(fn, dx, dz, k) {
      var first = parts.length;
      fn();
      for (var i = first; i < parts.length; i++) {
        var q = parts[i];
        q.p = [dx + q.p[0] * k, q.p[1] * k, dz + q.p[2] * k];
        q.s = [q.s[0] * k, q.s[1] * k, q.s[2] * k];
      }
    }
    function pine(x, z, h, c) {
      parts.push({ t: 'cyl', p: [x, h * 0.18, z], s: [h * 0.09, h * 0.36, h * 0.09], c: '#3a2a1e' });
      parts.push({ t: 'cone', p: [x, h * 0.62, z], s: [h * 0.42, h * 0.78, h * 0.42], c: c || '#1f3d2a' });
    }

    // ---- the road you run, kerbs, the centre line, the verges
    box([0, 0.15, -90], [13, 0.3, 300], '#474d55');
    box([-7, 0.4, -90], [1, 0.8, 300], '#9aa0a6');
    box([7, 0.4, -90], [1, 0.8, 300], '#9aa0a6');
    for (var d = 44; d > -230; d -= 9) box([0, 0.33, d], [0.45, 0.06, 4.2], '#e8d070');
    box([-13, 0.12, -40], [11, 0.24, 160], '#3a6a44');
    box([13, 0.12, -40], [11, 0.24, 160], '#3a6a44');

    // ---- the Relay at the end of the road, mast and beacon over everything
    placed(function () {
      box([0, 0.8, 0], [26, 1.6, 22], '#a8aeb4', { st: 1 });
      box([0, 6.6, 0], [16, 10, 14.5], '#dfe4e8', { st: 1 });
      box([0, 12.1, 0], [17.2, 1, 15.7], '#9aa0a6', { st: 1 });
      windows(0, 7.6, 7.4, 4, 3.4, '#ffe6b0', 'x');
      windows(0, 3.4, 7.4, 3, 4.6, '#ffd79a', 'x');
      box([-10.3, 4.6, 0], [5, 6.2, 12], '#d8402f', { st: 1 });
      box([10.3, 4.6, 0], [5, 6.2, 12], '#3f9adf', { st: 1 });
      box([-10.3, 3.9, 6.1], [3.8, 1.4, 0.4], '#ff8d6e', { m: 'neon' });
      box([10.3, 3.9, 6.1], [3.8, 1.4, 0.4], '#8ed2ff', { m: 'neon' });
      parts.push({ t: 'cyl', p: [0, 18, 0], s: [2, 11, 2], c: '#7a8188', m: 'metal' });
      parts.push({ t: 'cyl', p: [0, 21.5, 0], s: [6.4, 0.5, 6.4], c: '#7a8188', m: 'metal' });
      parts.push({ t: 'cone', p: [0, 24, 0], s: [7, 2.8, 7], c: '#ccd2d7' });
      parts.push({ t: 'cyl', p: [0, 28.5, 0], s: [0.5, 6, 0.5], c: '#7a8188', m: 'metal' });
      parts.push({ t: 'sph', p: [0, 31.8, 0], s: [2.2, 2.2, 2.2], c: '#ff7a3d', m: 'neon' });
    }, 0, -78, 1.45);

    // ---- the keeps, one each side of the far end, team roofs and banners
    placed(function () { relayBase(-1, '#cf4030', '#b9c0c6', '#ff8d6e', 'banner_red', 0); },
           -62, -128, 1.35);
    placed(function () { relayBase(1, '#2f86cf', '#b9c0c6', '#8ed2ff', 'banner_blue', 0); },
           62, -128, 1.35);

    // ---- hills closing the horizon off
    [[-150, '#24403a', 180, 46], [-20, '#2a4a40', 150, 34], [120, '#24403a', 200, 52],
     [260, '#2a4a40', 160, 40], [-280, '#2a4a40', 160, 38]].forEach(function (h) {
      parts.push({ t: 'sph', p: [h[0], -6, -250], s: [h[2], h[3], 70], c: h[1] });
    });

    // ---- the left verge: the depot, its door lit, crates by the road
    box([-21, 3.6, -8], [12, 7.2, 15], '#c3c9ce', { st: 1 });
    box([-21, 7.6, -8], [13, 0.8, 16], '#7d6047');
    box([-14.8, 2.5, -8], [0.4, 4.6, 6.4], '#ffd79a', { m: 'neon' });
    box([-14, 5.3, -8], [2, 0.4, 8.6], '#5c4633');
    box([-10.2, 1.2, 4], [2.4, 2.4, 2.4], '#9a6a3c', { st: 1 });
    box([-10.4, 3.4, 4.2], [2, 2, 2], '#8a5a30', { st: 1 });
    box([-11.6, 1.2, 7.2], [2.4, 2.4, 2.4], '#9a6a3c', { st: 1 });
    // ---- the right verge: a bunker looking at the road, barriers along it
    placed(function () { bunker(0, 0); }, 22, -22, 1.0);
    for (var j = 0; j < 7; j++) {
      parts.push({ t: 'rbox', p: [8.6, 0.9, 30 - j * 7.5], s: [0.9, 1.6, 6.6],
                   c: j % 2 ? '#d8dde2' : '#c9ced3' });
      box([8.2, 1.2, 30 - j * 7.5], [0.2, 0.36, 6.2], j % 2 ? '#c4281c' : '#2f86cf');
    }
    box([-8.4, 0.9, 20], [1.6, 1.8, 2.4], '#b8a070', { st: 1 });
    box([-8.4, 0.9, 23], [1.6, 1.8, 2.4], '#a8905a', { st: 1 });

    // ---- streetlights down both sides, already on: an arm over the road
    // and a small warm head, not a lit box
    [16, -14, -46, -80].forEach(function (z) {
      [-1, 1].forEach(function (side) {
        var x = side * 9.6;
        parts.push({ t: 'cyl', p: [x, 4.5, z], s: [0.45, 9, 0.45], c: '#3e444b', m: 'metal' });
        box([x - side * 1.3, 9, z], [2.8, 0.3, 0.3], '#3e444b', { m: 'metal' });
        box([x - side * 2.5, 8.75, z], [1.3, 0.35, 0.8], '#ffd890', { m: 'neon' });
      });
    });

    // ---- trees: dark pines behind the verges, a couple nearer
    for (var t = 0; t < 9; t++) {
      pine(-34 - (t % 3) * 6, 30 - t * 16, 13 + (t % 4) * 2.4, t % 2 ? '#1f3d2a' : '#24462f');
      pine(36 + (t % 3) * 5, 22 - t * 17, 12 + (t % 3) * 2.6, t % 2 ? '#24462f' : '#1f3d2a');
    }
    tree(-27, 18, 0.9, '#2a5f3c');
    tree(30, 10, 1.0, '#2a5f3c');

    // ---- the run: the carrier with the blue flag, a teammate covering
    var runner = [-1.6, 24];
    relayPlayer(parts, runner[0], runner[1], 0.22, RELAY_LOOKS.red[0], 'run', 0.35, -0.1,
                undefined, 'face_grin');
    var fx = runner[0] - 0.5, fz = runner[1] - 1.0;
    parts.push({ t: 'cyl', p: [fx, 8.2, fz], s: [0.22, 7.6, 0.22], c: '#e8e8e8', m: 'metal',
                 r: [-0.22, 0, 0.12] });
    box([fx - 1.9, 10.4, fz - 1.0], [3.6, 2.4, 0.16], '#2f86cf',
        { dec: 'banner_blue', r: [-0.2, 0.25, 0.12] });
    parts.push({ t: 'sph', p: [fx + 0.4, 12.1, fz - 0.85], s: [0.7, 0.7, 0.7], c: '#8ed2ff', m: 'neon' });
    relayPlayer(parts, -6.4, 15, 0.55, RELAY_LOOKS.red[1], 'run', 0.9, 0, undefined, 'face_grin');
    // ...and one dug in behind the barriers on the right, firing back up
    // the road at the defenders
    relayPlayer(parts, 11.2, 17, Math.PI - 0.32, RELAY_LOOKS.red[1], 'idle', 0.1, 0.02);

    // ---- blue defenders behind them, firing down the road
    relayPlayer(parts, 3.4, 3, -0.12, RELAY_LOOKS.blue[0], 'idle', 0.2, 0.05);
    relayPlayer(parts, -3.6, -6, 0.1, RELAY_LOOKS.blue[1], 'run', 0.6, 0.05);
    // and one on the bunker roof
    relayPlayer(parts, 20.5, -19.5, -0.35, RELAY_LOOKS.blue[0], 'idle', 0.4, 0.1, 3.8);
    relayTracer(parts, [4.1, 4.6, 5.2], [runner[0] + 0.6, 4.3, runner[1]]);
    relayTracer(parts, [-2.8, 4.6, -3.8], [runner[0] - 1.2, 4.8, runner[1] - 1]);
    relayTracer(parts, [10.6, 4.6, 15], [3.8, 4.4, 3.6]);
  }

  /* ---- Last Light dioramas -------------------------------------------
     The world card and the four places on the world page.  Each is a corner
     of the real area at dusk or night, built from the same pieces the game
     uses for the infected (engine/zombies.js), with a horde coming at a
     handful of survivors -- the whole game in one look. */
  var LL_SURVIVORS = [
    { head: '#f5cd30', torso: '#c4281c', legs: '#1b2a35' },
    { head: '#c98b5e', torso: '#2f5fa8', legs: '#3a3a3a' },
    { head: '#f2d6b6', torso: '#4a5a34', legs: '#2f3a20' },
    { head: '#8a5a3c', torso: '#e2621b', legs: '#24345a' }
  ];
  var LL_GUN = { data: { parts: [
    { t: 'box', p: [0, 0, 0.55], s: [0.26, 0.3, 1.7], c: '#31363c' },
    { t: 'box', p: [0, -0.3, -0.2], s: [0.22, 0.5, 0.4], c: '#22262b' }] } };

  function llZombie(parts, kind, x, z, yaw, variant, area, anim, y) {
    if (!global.Zombies) return;
    var z0 = { kind: kind, variant: variant || 0, pos: [x, y || 0, z], yaw: yaw,
               anim: anim || 0, flags: 0, seed: (x * 13 + z * 7) % 1, memory: null,
               born: -9 };
    global.Zombies.build(z0, area || 'town', 0.7 + (x + z) * 0.05, 0, 0, false, null)
      .forEach(function (part) { parts.push(part); });
  }

  function llSurvivor(parts, x, z, yaw, look, y) {
    var desc = { colors: { head: look.head, torso: look.torso, left_arm: look.head,
                           right_arm: look.head, left_leg: look.legs, right_leg: look.legs,
                           hips: look.legs }, items: {} };
    Avatar.build(desc, { position: [x, y || 0, z], yaw: yaw, pitch: -0.05, time: 0.4,
                         pose: Avatar.pose('idle', 0.4, 0, desc), holding: LL_GUN })
      .forEach(function (part) { parts.push(part); });
  }

  /* A horde: commons strung out along a line, each a little off it. */
  function llHorde(parts, count, x0, z0, x1, z1, yaw, area, seed) {
    var r = seed || 1;
    function rand() { r = (r * 9301 + 49297) % 233280; return r / 233280; }
    for (var i = 0; i < count; i++) {
      var f = count > 1 ? i / (count - 1) : 0.5;
      llZombie(parts, rand() < 0.15 ? 'runner' : 'common',
               x0 + (x1 - x0) * f + (rand() - 0.5) * 4,
               z0 + (z1 - z0) * f + (rand() - 0.5) * 4,
               yaw + (rand() - 0.5) * 0.6, (rand() * 8) | 0, area,
               rand() < 0.4 ? 2 : 0);
    }
  }

  function lastLightScene(kind, parts, box, tree, lamp, windows) {
    var ground = parts[0];
    function fire(x, y, z, size) {
      parts.push({ t: 'cone', p: [x, y + size * 0.5, z], s: [size, size * 1.4, size], c: '#ff8a2a', m: 'neon' });
      parts.push({ t: 'cone', p: [x, y + size * 0.4, z], s: [size * 0.6, size, size * 0.6], c: '#ffe08a', m: 'neon' });
      parts.push({ t: 'sph', p: [x - 1, y + size * 2.6, z - 1], s: [size * 1.6, size, size * 1.6], c: '#4a4a4f', a: 0.7 });
    }
    function wreck(x, z, yaw, colour) {
      var c = Math.cos(yaw), s = Math.sin(yaw);
      function at(dx, dz) { return [x + dx * c + dz * s, z - dx * s + dz * c]; }
      var p = at(0, 0);
      parts.push({ t: 'rbox', p: [p[0], 1.6, p[1]], s: [4.6, 2.4, 9], c: colour, r: [0, yaw, 0.08] });
      parts.push({ t: 'rbox', p: [p[0], 3.4, p[1]], s: [4.0, 1.6, 4.6], c: '#2a3038', r: [0, yaw, 0.08] });
    }
    function streetlight(x, z) {
      parts.push({ t: 'cyl', p: [x, 5, z], s: [0.5, 10, 0.5], c: '#3e444b', m: 'metal' });
      box([x, 10.2, z], [2.4, 0.6, 1.4], '#ffe6a0', { m: 'neon' });
    }
    if (kind === 'lastlight' || kind === 'll_town') {
      ground.c = '#3f5a34';
      ground.s = [110, 2, 64];
      box([0, 0.15, 6], [110, 0.3, 14], '#3a3d42');              // Main Street
      for (var d = -50; d <= 50; d += 9) box([d, 0.32, 6], [4, 0.06, 0.6], '#e8d070');
      box([0, 0.25, -4], [110, 0.5, 6], '#9a9690');              // pavement
      // the storefront row, lit from inside, one of them boarded up
      var fronts = [['#8a3a2a', '#ffcf8a'], ['#5a6a7a', '#ffe6b0'], ['#7a5a3a', '#ffd79a'],
                    ['#3f5a4a', '#ffcf8a']];
      for (var f = 0; f < 4; f++) {
        var fx = -36 + f * 15;
        box([fx, 6, -14], [14, 12, 14], fronts[f][0], { st: 1 });
        box([fx, 12.6, -14], [14.8, 1.2, 14.8], '#2f3236');
        box([fx, 4, -6.9], [9, 4, 0.3], fronts[f][1], { m: 'neon' });
        box([fx, 7.4, -6.6], [11, 0.8, 1.6], f % 2 ? '#c4281c' : '#2f5fa8');
        if (f === 2) {
          for (var b = 0; b < 3; b++) box([fx, 2.8 + b * 1.3, -6.7], [9.6, 0.5, 0.3], '#a8804a');
        }
      }
      // the sheriff's roof: the team, sandbagged, and a flare burning
      box([-36, 12.9, -10], [8, 1.2, 1.4], '#b8a070', { st: 1 });
      llSurvivor(parts, -38.5, -12, 0.35, LL_SURVIVORS[0], 13.2);
      llSurvivor(parts, -33.5, -12.5, 0.15, LL_SURVIVORS[1], 13.2);
      parts.push({ t: 'sph', p: [-30, 14, -11], s: [1.2, 1.2, 1.2], c: '#ff4a3a', m: 'neon' });
      if (kind === 'lastlight') {
        // the church tower over the far end, its bell lit
        box([30, 11, -18], [10, 22, 10], '#8a8478', { st: 1 });
        parts.push({ t: 'cone', p: [30, 26, -18], s: [11, 8, 11], c: '#3a3f46' });
        box([30, 18, -12.9], [3, 3, 0.4], '#ffd27a', { m: 'neon' });
      } else {
        box([30, 6, -14], [14, 12, 14], '#6a6058', { st: 1 });
        box([30, 12.6, -14], [14.8, 1.2, 14.8], '#2f3236');
        box([30, 18, -18], [6, 12, 6], '#8a8478');
        box([30, 22, -14.9], [2.4, 2.4, 0.3], '#ffd27a', { m: 'neon' });
      }
      streetlight(-20, 0); streetlight(10, 0);
      wreck(-10, 8, 0.4, '#c8a83a');
      fire(-10, 3.6, 8, 3.2);
      wreck(42, -1, -0.9, '#3a5a6a');
      if (kind === 'lastlight') {
        // the line the team is holding: sandbags across the near pavement
        // and two of them behind it, facing the horde coming up the street
        box([-1, 0.25, 17], [70, 0.5, 8], '#8a8680');
        for (var sb = 0; sb < 5; sb++) {
          parts.push({ t: 'rbox', p: [2, 0.9, 14.5 + sb * 1.9], s: [1.6, 1.3, 2.0], c: '#b8a070' });
          parts.push({ t: 'rbox', p: [2, 2.1, 15.4 + sb * 1.9], s: [1.5, 1.1, 1.9], c: '#a8905a' });
        }
        llSurvivor(parts, -1.5, 16, 1.45, LL_SURVIVORS[2], 0.5);
        llSurvivor(parts, -3.5, 20, 1.25, LL_SURVIVORS[3], 0.5);
      }
      box([-48, 1.4, 10], [3, 2.8, 10], '#b8a070', { st: 1 });  // the barricade
      llHorde(parts, 11, 50, 14, 0, 4, -1.9, 'town', 3);
      llHorde(parts, 5, 36, -2, 12, 0, -2.2, 'town', 9);
      llZombie(parts, 'bloater', 26, 2, -1.9, 0, 'town', 0);
      llZombie(parts, 'leaper', 14, 12, -2.0, 0, 'town', 3);
      if (kind === 'lastlight') llZombie(parts, 'tank', 30, 6, -2.0, 0, 'town', 0);
      tree(-52, 22, 0.9, '#2a4a2a'); tree(48, 24, 1.0, '#2a4a2a');
    } else if (kind === 'll_hospital') {
      ground.c = '#2f3a2f';
      ground.s = [110, 2, 64];
      box([0, 0.15, 10], [110, 0.3, 12], '#34373c');
      box([-6, 13, -16], [60, 26, 18], '#d8dcd8', { st: 1 });
      box([-6, 26.6, -16], [61, 1.2, 19], '#8a9094');
      for (var row = 0; row < 4; row++) {
        for (var col = 0; col < 8; col++) {
          var lit = (row * 3 + col * 5) % 4 !== 0;
          box([-30 + col * 7, 5 + row * 5.6, -6.8], [4, 2.6, 0.3], lit ? '#bfe8ff' : '#3a4048',
              lit ? { m: 'neon' } : null);
        }
      }
      box([-6, 22, -6.6], [8, 8, 0.3], '#f4f4f4');
      box([-6, 22, -6.4], [6, 1.6, 0.2], '#d02020', { m: 'neon' });
      box([-6, 22, -6.4], [1.6, 6, 0.2], '#d02020', { m: 'neon' });
      parts.push({ t: 'cyl', p: [10, 27.4, -16], s: [12, 0.4, 12], c: '#4a5058' });
      box([10, 27.7, -16], [6, 0.1, 1.2], '#f2d23a');
      // the ER bay: ambulances, lights going
      box([30, 4, -8], [18, 8, 14], '#c8ccd0', { st: 1 });
      box([30, 8.6, -8], [19, 1.2, 15], '#8a9094');
      box([26, 2.6, 2], [5, 4.4, 10], '#f4f4f4', { st: 1 });
      box([26, 5.1, 2], [5.2, 0.6, 2], '#ff3a2a', { m: 'neon' });
      box([33, 2.6, 4], [5, 4.4, 10], '#f4f4f4', { st: 1 });
      box([33, 5.1, 4], [5.2, 0.6, 2], '#3a8aff', { m: 'neon' });
      llSurvivor(parts, -36, 6, 0.6, LL_SURVIVORS[2]);
      llSurvivor(parts, -40, 2, 0.9, LL_SURVIVORS[3]);
      box([-42, 1.2, 8], [10, 2.4, 2], '#b8a070', { st: 1 });
      llHorde(parts, 12, 48, 16, -10, 6, -2.0, 'hospital', 5);
      llZombie(parts, 'spitter', 10, 2, -1.8, 0, 'hospital', 11);
      llZombie(parts, 'screamer', 20, 14, -2.0, 0, 'hospital', 4);
      streetlight(-16, 4); streetlight(16, 4);
    } else if (kind === 'll_docks') {
      ground.c = '#3a4248';
      ground.s = [110, 2, 64];
      box([0, -0.4, 16], [110, 1.2, 30], '#1f3a4a', { a: 0.85, m: 'glass' });   // the harbour
      box([0, 0.3, -12], [110, 0.6, 26], '#5a5f66', { st: 1 });               // the quay
      box([0, 0.5, 1.2], [110, 0.6, 0.6], '#f2d23a');
      // the ship alongside, stacked with containers
      box([10, 4, 24], [62, 8, 14], '#7a2a24', { st: 1 });
      box([10, 8.6, 24], [62, 1.2, 14], '#3a3f46');
      var cc = ['#c4281c', '#2f5fa8', '#e8a01a', '#3a7a3a', '#8a8f94', '#6a3a8a'];
      for (var k = 0; k < 7; k++) {
        box([-12 + k * 7.4, 11.3, 22], [7, 4.2, 6], cc[k % cc.length], { st: 1 });
        if (k % 2) box([-12 + k * 7.4, 15.5, 22], [7, 4.2, 6], cc[(k + 2) % cc.length], { st: 1 });
      }
      box([36, 13, 24], [8, 10, 10], '#e8e8e2', { st: 1 });
      box([36, 16, 18.9], [6, 2, 0.3], '#bfe8ff', { m: 'neon' });
      // a quay crane and the yard behind
      box([-30, 14, -6], [2, 28, 2], '#e8a01a');
      box([-30, 28, 4], [2, 2, 26], '#e8a01a');
      for (var c2 = 0; c2 < 4; c2++) {
        box([-44 + c2 * 9, 4, -18], [8, 8, 16], cc[(c2 + 1) % cc.length], { st: 1 });
      }
      // the lighthouse out on the breakwater
      parts.push({ t: 'cyl', p: [48, 10, 26], s: [4, 20, 4], c: '#e8e8e2' });
      parts.push({ t: 'cyl', p: [48, 21, 26], s: [3, 2, 3], c: '#fff0a0', m: 'neon' });
      llSurvivor(parts, -14, -10, 0.4, LL_SURVIVORS[1], 0.6);
      llSurvivor(parts, -18, -6, 0.6, LL_SURVIVORS[0], 0.6);
      llHorde(parts, 10, 46, -2, 0, -10, -1.9, 'docks', 7);
      llZombie(parts, 'captain', 30, -14, -1.9, 0, 'docks', 0, 0.6);
      llZombie(parts, 'brute', 20, -4, -1.9, 0, 'docks', 10, 0.6);
    } else if (kind === 'll_camp') {
      ground.c = '#3f5a2f';
      ground.s = [110, 2, 64];
      box([10, -0.4, 22], [90, 1.2, 22], '#2f5a6a', { a: 0.85, m: 'glass' });   // the lake
      box([10, 0.15, 9], [90, 0.3, 4], '#c8b48a');                            // the beach
      // the ranger station, porch lit, and cabins round a fire
      box([-22, 5, -12], [22, 10, 14], '#7a5335', { st: 1 });
      parts.push({ t: 'wedge', p: [-22, 12, -12], s: [24, 4, 16], c: '#3f5a3a' });
      box([-22, 4, -4.8], [8, 4, 0.3], '#ffcf8a', { m: 'neon' });
      box([16, 3.5, -16], [10, 7, 9], '#8a6040', { st: 1 });
      box([32, 3.5, -12], [10, 7, 9], '#6a4a30', { st: 1 });
      parts.push({ t: 'cyl', p: [24, 0.4, -4], s: [5, 0.8, 5], c: '#6a6460' });
      parts.push({ t: 'cone', p: [24, 1.8, -4], s: [2.4, 2.4, 2.4], c: '#ff8a2a', m: 'neon' });
      // the fire lookout, stilts and a lit cab
      for (var t2 = 0; t2 < 4; t2++) {
        box([-40 + (t2 % 2) * 6, 10, -18 + (t2 > 1 ? 6 : 0)], [0.8, 20, 0.8], '#5a3a22');
      }
      box([-37, 21, -15], [8, 4, 8], '#7a5335', { st: 1 });
      box([-37, 21, -11], [6, 2, 0.3], '#ffcf8a', { m: 'neon' });
      for (var p2 = 0; p2 < 9; p2++) {
        var px = -52 + p2 * 13 + (p2 % 2) * 4;
        parts.push({ t: 'cyl', p: [px, 2.5, -26 + (p2 % 3) * 3], s: [1, 5, 1], c: '#5a3a22' });
        parts.push({ t: 'cone', p: [px, 9, -26 + (p2 % 3) * 3], s: [7, 12, 7], c: '#24402a' });
      }
      llSurvivor(parts, -20, -2, 0.5, LL_SURVIVORS[2]);
      llSurvivor(parts, -14, 0, 0.3, LL_SURVIVORS[3]);
      llHorde(parts, 10, 48, 4, 4, 6, -1.9, 'camp', 11);
      llZombie(parts, 'burrower', 10, 0, -1.9, 0, 'camp', 0);
      llZombie(parts, 'ronin', 22, 6, -2.0, 0, 'camp', 13);
      llZombie(parts, 'hive', 34, 2, -1.9, 0, 'camp', 0);
    }
  }

  // Eye, look-at and field of view.  Every card is shot from the same angle
  // so the browser reads as one set; Ironvale is simply further away,
  // because it is a long map and the run between the two keeps is the thing
  // its picture is selling.
  var WORLD_CAMERAS = {
    relay: [[8.5, 6.4, 39], [-1.8, 6.4, 6], 46],
    lastlight: [[16, 14, 46], [6, 6, -4], 46],
    ll_town: [[34, 26, 62], [4, 6, -2], 44],
    ll_hospital: [[30, 24, 64], [2, 9, -4], 46],
    ll_docks: [[30, 30, -62], [4, 5, 4], 46],
    ll_camp: [[34, 24, 60], [2, 5, -2], 44]
  };
  var DEFAULT_CAMERA = [[44, 34, 62], [0, 5, -2], 42];

  var WORLD_SKIES = {
    ctf: { top: '#7fb2e5', horizon: '#e8f0f8', sun: [0.35, 0.7, -0.25], clouds: 0.5, tint: '#ffffff' },
    payload: { top: '#e8b46a', horizon: '#f7e4bd', sun: [0.5, 0.55, 0.2], clouds: 0.7, tint: '#ffe9c4' },
    burger: { top: '#8fc4ef', horizon: '#ffeec4', sun: [0.3, 0.75, 0.4], clouds: 0.42, tint: '#fff6e0' },
    relay: { top: '#1d3463', horizon: '#e0875a', sun: [0.78, 0.17, -0.5], clouds: 0.5, tint: '#ffbf8a' },
    lastlight: { top: '#2c2748', horizon: '#d9805a', sun: [0.62, 0.22, -0.55], clouds: 0.5, tint: '#ffb27a' },
    ll_town: { top: '#2c2748', horizon: '#d9805a', sun: [0.62, 0.22, -0.55], clouds: 0.5, tint: '#ffb27a' },
    ll_hospital: { top: '#0f1a2c', horizon: '#4a6478', sun: [-0.35, 0.55, 0.6], clouds: 0.45, tint: '#c8d8ff' },
    ll_docks: { top: '#0a111d', horizon: '#3c4c5a', sun: [0.45, 0.45, -0.62], clouds: 0.6, tint: '#b8c8d8' },
    ll_camp: { top: '#35366a', horizon: '#f0a060', sun: [-0.55, 0.16, 0.62], clouds: 0.38, tint: '#ffc080' }
  };

  /* ---- the event worlds' dioramas ----------------------------------
     Each world's thumbnail script registers its card and its areas here:
       Thumbs.registerWorld('rr_dustbowl', { build: fn(parts, kit),
                                             camera: [eye, target, fov],
                                             sky: {...} });
     and is loaded the first time a canvas asks for one of them
     (data-world-script), so a page only fetches the worlds it shows.
     Players in them wear the classic default: yellow skin, red torso,
     blue legs -- teams are told apart by what they carry and wear. */
  Thumbs.worldScenes = {};
  Thumbs.registerWorld = function (kind, def) {
    Thumbs.worldScenes[kind] = def;
    if (def.camera) WORLD_CAMERAS[kind] = def.camera;
    if (def.sky) WORLD_SKIES[kind] = def.sky;
  };
  var CLASSIC = { head: '#f5cd30', torso: '#c4281c', legs: '#0d69ac' };
  var scriptLoads = {};
  Thumbs.loadScript = function (url) {
    if (!url) return Promise.reject(new Error('no script'));
    if (!scriptLoads[url]) {
      scriptLoads[url] = new Promise(function (resolve, reject) {
        var tag = document.createElement('script');
        tag.src = url;
        tag.onload = function () { resolve(); };
        tag.onerror = function () { reject(new Error('could not load ' + url)); };
        document.head.appendChild(tag);
      });
    }
    return scriptLoads[url];
  };

  function worldKit(parts) {
    function add(part) { parts.push(part); return part; }
    function box(p, s, c, extra) {
      var part = { t: 'box', p: p, s: s, c: c };
      if (extra) { for (var k in extra) part[k] = extra[k]; }
      return add(part);
    }
    function shape(t, p, s, c, extra) {
      var part = { t: t, p: p, s: s, c: c };
      if (extra) { for (var k in extra) part[k] = extra[k]; }
      return add(part);
    }
    /* A player in the classic colours.  ``o``: y, anim ('idle', 'run',
       'walk', 'jump'), time, pitch, holding (item data {parts:[...]}), face
       (a face item id from RELAY_FACES), wear: parts in the player's own
       space (+Z is the way they face; the head's top is at y 5.9) for a
       team hat, a bandana, a crown. */
    function player(x, z, yaw, o) {
      o = o || {};
      var faceId = o.face || 'face_grin';
      var desc = { colors: { head: CLASSIC.head, torso: CLASSIC.torso, left_arm: CLASSIC.head,
                             right_arm: CLASSIC.head, left_leg: CLASSIC.legs,
                             right_leg: CLASSIC.legs, hips: CLASSIC.legs },
                   items: { face: { item_id: faceId, slot: 'face', data: RELAY_FACES[faceId] ||
                                    RELAY_FACES.face_grin } } };
      var y = o.y || 0;
      var anim = o.anim || 'idle';
      var time = o.time === undefined ? 0.4 : o.time;
      Avatar.build(desc, { position: [x, y, z], yaw: yaw, pitch: o.pitch || 0, time: time,
                           pose: Avatar.pose(anim, time, anim === 'run' ? 1 : 0, desc),
                           holding: o.holding === undefined ? LL_GUN : o.holding })
        .forEach(add);
      if (o.wear) attach(x, y, z, yaw, o.wear);
    }
    /* Parts given in a local frame (+Z forward), turned by ``yaw`` and put
       at (x, y, z). */
    function attach(x, y, z, yaw, local) {
      var c = Math.cos(yaw), sn = Math.sin(yaw);
      local.forEach(function (lp) {
        var px = lp.p[0], pz = lp.p[2];
        var part = {};
        for (var k in lp) part[k] = lp[k];
        part.p = [x + px * c + pz * sn, y + lp.p[1], z - px * sn + pz * c];
        var r = lp.r || [0, 0, 0];
        part.r = [r[0], r[1] + yaw, r[2]];
        add(part);
      });
    }
    function tracer(from, to) { relayTracer(parts, from, to); }
    function tree(x, z, scale, leaf) {
      add({ t: 'cyl', p: [x, 2.4 * scale, z], s: [1.2 * scale, 5 * scale, 1.2 * scale], c: '#7c503a' });
      add({ t: 'sph', p: [x, 6.6 * scale, z], s: [6 * scale, 5.4 * scale, 6 * scale], c: leaf || '#287f47' });
    }
    function pine(x, z, scale, leaf, y) {
      y = y || 0;
      add({ t: 'cyl', p: [x, y + 1.6 * scale, z], s: [0.9 * scale, 3.2 * scale, 0.9 * scale], c: '#5a3a22' });
      for (var i = 0; i < 3; i++) {
        add({ t: 'cone', p: [x, y + (3.6 + i * 2.2) * scale, z],
              s: [(6 - i * 1.5) * scale, 3.6 * scale, (6 - i * 1.5) * scale], c: leaf || '#24502e' });
      }
    }
    /* Last Light's people: one of the infected in ``area``'s clothes, a
       strung-out horde of them, and a survivor (LL_SURVIVORS[look]). */
    function zombie(kind, x, z, yaw, variant, area, anim, y) {
      llZombie(parts, kind, x, z, yaw, variant, area, anim, y);
    }
    function horde(count, x0, z0, x1, z1, yaw, area, seed) {
      llHorde(parts, count, x0, z0, x1, z1, yaw, area, seed);
    }
    function survivor(x, z, yaw, look, y) {
      llSurvivor(parts, x, z, yaw, LL_SURVIVORS[(look || 0) % LL_SURVIVORS.length], y);
    }
    return { add: add, box: box, shape: shape, player: player, attach: attach,
             tracer: tracer, tree: tree, pine: pine, gun: LL_GUN, CLASSIC: CLASSIC,
             zombie: zombie, horde: horde, survivor: survivor };
  }
  Thumbs.worldKit = worldKit;
  /* For tools/thumbstudio, which renders the worlds' and maps' pictures
     offline: a diorama's parts, and its shot and its sky. */
  Thumbs.worldScene = worldScene;
  Thumbs.worldShot = function (kind) {
    return { camera: WORLD_CAMERAS[kind] || DEFAULT_CAMERA, sky: WORLD_SKIES[kind] || WORLD_SKIES.ctf };
  };

  /* A portrait of one of the infected, for the world page's bestiary. */
  Thumbs.renderZombie = function (canvas, kind) {
    var key = 'zombie:' + kind + ':' + canvas.width;
    if (Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
    if (!global.Zombies) return;
    var renderer = ensureRenderer();
    if (!renderer) return;
    var anim = { leaper: 3, screamer: 4, tank: 2, brute: 10, spitter: 11, ronin: 13,
                 captain: 0, riot: 0 }[kind] || 0;
    var z = { kind: kind, variant: kind === 'common' ? 0 : 1, pos: [0, 0, 0], yaw: 0,
              anim: anim, flags: kind === 'bomber' ? 8 : 0, seed: 0.2, memory: null,
              born: -9 };
    var parts = global.Zombies.build(z, 'town', 0.9, 0, 0, false, null);
    var previous = { w: renderer.canvas.width, h: renderer.canvas.height };
    renderer.canvas.width = canvas.width;
    renderer.canvas.height = canvas.height;
    renderer.width = canvas.width; renderer.height = canvas.height;
    renderer.aspect = canvas.width / canvas.height;
    renderer.transparentBackground = false;
    renderParts(parts, { sky: { top: '#1a1d24', horizon: '#4a3a3a', sun: [0.4, 0.7, 0.5],
                                clouds: 0, tint: '#ffd8b0' },
                         padding: 1.12, angle: -0.42, tilt: 0.12 });
    Thumbs.imageCache[key] = snapshot(renderer.canvas);
    blit(canvas, Thumbs.imageCache[key]);
    renderer.transparentBackground = true;
    renderer.canvas.width = previous.w;
    renderer.canvas.height = previous.h;
    renderer.width = previous.w; renderer.height = previous.h;
    renderer.aspect = previous.w / previous.h;
  };

  Thumbs.renderWorld = function (canvas, kind, colors) {
    var key = 'world:' + kind + ':' + canvas.width;
    if (Thumbs.imageCache[key]) { blit(canvas, Thumbs.imageCache[key]); return; }
    var renderer = ensureRenderer();
    if (!renderer) return;
    var parts = worldScene(kind, colors);
    renderer.transparentBackground = false;
    var previous = { w: renderer.canvas.width, h: renderer.canvas.height };
    renderer.canvas.width = 512;
    renderer.canvas.height = 288;
    renderer.width = 512; renderer.height = 288; renderer.aspect = 512 / 288;
    renderer.setSky(WORLD_SKIES[kind] || WORLD_SKIES.ctf);
    renderer.buildStatic([]);
    renderer.beginFrame(0.016);
    parts.forEach(function (part) { renderer.push(part); });
    renderer.refreshAtlas();   // the scene's signs, painted as it was pushed
    var shot = WORLD_CAMERAS[kind] || DEFAULT_CAMERA;
    renderer.setCameraMatrix(shot[0], shot[1], shot[2]);
    renderer.render();
    Thumbs.imageCache[key] = snapshot(renderer.canvas);
    blit(canvas, Thumbs.imageCache[key]);
    renderer.transparentBackground = true;
    renderer.canvas.width = previous.w;
    renderer.canvas.height = previous.h;
    renderer.width = previous.w; renderer.height = previous.h;
    renderer.aspect = previous.w / previous.h;
  };

  // ------------------------------------------------------- live 3D preview
  var PREVIEW_FOV = 42;
  var RING = 16;               // samples round each ring of the silhouette
  var RING_COS = [], RING_SIN = [];
  for (var ringStep = 0; ringStep < RING; ringStep++) {
    RING_COS.push(Math.cos(ringStep * Math.PI * 2 / RING));
    RING_SIN.push(Math.sin(ringStep * Math.PI * 2 / RING));
  }
  // The shadow the character stands on: half its width and depth.  It hugs
  // the feet -- it grounds the character without claiming the floor round
  // it, which would only push the character up the panel to make room.
  var SHADOW = [1.8, 1.4];
  // A particle sprite is ``size`` either side of its centre, but its art
  // keeps clear of the cell's edge (a candle's flame tip is at 0.88).
  var SPRITE_ART = 0.9;
  // The least room framing leaves at the edge of the panel for things that
  // may use the margin round the character (see avatarProfile).
  var EDGE_MARGIN = 0.015;

  /* Where an Unusual effect's particles go, read off the effect itself,
     relative to the hat's anchor.

     A particle starts within ``radius`` of the anchor, sets off at ``rise``
     and up to ``spread`` sideways, is pushed by ``gravity`` (an orbiting
     one is not -- it circles at its own radius and drifts up) and fades out
     over the last 45% of its life.  Its path is followed for as long as it
     is at least ``alpha`` lit: ``high``/``low``/``centre`` bound the
     centres, and ``top``/``bottom``/``radius`` add the sprite, which grows
     or shrinks on the way.  Candlelight Vigil stands a hand's width over
     the hat; a Burning flame climbs a couple of units; a Frostbite fall
     drops below the brim. */
  function effectReach(effect, alpha) {
    var lit = ((effect.life || [1, 1])[1] || 1) * (1 - 0.45 * alpha);
    var rise = effect.rise || [0.5, 1.2];
    var gravity = effect.orbit ? 0 : (effect.gravity || 0);
    var size = (effect.size || [0.4, 0.4])[1];
    var grow = effect.grow || 0;
    var start = effect.radius === undefined ? 0.5 : effect.radius;
    var drift = effect.orbit ? 0 : (effect.spread || 0.4) * Math.SQRT2;
    var reach = { high: -1e9, low: 1e9, centre: 0, top: -1e9, bottom: 1e9, radius: 0 };
    for (var k = 0; k <= 24; k++) {
      var t = lit * k / 24;
      var half = Math.max(0.01, size + grow * t) * SPRITE_ART;
      var fall = 0.5 * gravity * t * t;
      var up = 0.2 + rise[1] * t + fall;      // spawned up to 0.2 over the anchor
      var down = -0.05 + rise[0] * t + fall;  // ...and down to 0.05 under it
      var out = start + drift * t;
      reach.high = Math.max(reach.high, up);
      reach.low = Math.min(reach.low, down);
      reach.centre = Math.max(reach.centre, out);
      reach.top = Math.max(reach.top, up + half);
      reach.bottom = Math.min(reach.bottom, down - half);
      reach.radius = Math.max(reach.radius, out + half);
    }
    return reach;
  }

  /* The room a character takes up, as a lathe: at each height, how far the
     outfit reaches from the axis the preview spins it round.

     Every part's eight corners are taken with its rotation applied, so a
     narrow hat on top stays narrow instead of inheriting the width of the
     shoulders, and wings stay wide only where they are.  The pose is
     sampled across its cycle, so a walk's swinging arms are inside it too;
     and an Unusual effect adds the column its particles actually fill.
     Each ring is ``[height, reach]``, plus a third ``edge`` flag on the
     ones that may use the margin round the character (see below). */
  function avatarProfile(descriptor, poseState) {
    var M = GLX.mat, m = new Float32Array(16);
    var state = poseState || 'idle';
    var speed = state === 'run' ? 1 : (state === 'walk' ? 0.6 : 0);
    var times = speed ? [0, 0.12, 0.24, 0.36, 0.48, 0.6, 0.72, 0.84] : [0, 0.9, 1.8];
    // heights are gathered a tenth at a time, each keeping the furthest
    // reach inside it and exactly how low and high it goes
    var bands = {};
    function note(y, r) {
      var key = Math.floor(y * 10);
      var band = bands[key] || (bands[key] = { lo: y, hi: y, r: r });
      band.lo = Math.min(band.lo, y);
      band.hi = Math.max(band.hi, y);
      band.r = Math.max(band.r, r);
    }
    var pet = descriptor.pet && global.Pet ? descriptor.pet : null;
    times.forEach(function (t) {
      var parts = Avatar.build(descriptor, {
        position: [0, 0, 0], yaw: 0,
        pose: Avatar.pose(state, t, speed, descriptor)
      });
      if (pet) {
        // her reach is measured standing and with her arms up, so whatever
        // she does in the preview stays in frame
        parts = parts.concat(Pet.build(pet, { position: Thumbs.PET_SPOT, yaw: Thumbs.PET_YAW,
                                              pose: Pet.act(t > 0.5 ? 'cheer' : 'idle', 0.2) }));
      }
      parts.forEach(function (p) {
        var r = p.r || [0, 0, 0];
        M.compose(m, 0, p.p[0], p.p[1], p.p[2], r[0], r[1], r[2],
                  p.s[0], p.s[1], p.s[2]);
        for (var cx = -0.5; cx <= 0.5; cx += 1) {
          for (var cy = -0.5; cy <= 0.5; cy += 1) {
            for (var cz = -0.5; cz <= 0.5; cz += 1) {
              var x = m[0] * cx + m[4] * cy + m[8] * cz + m[12];
              var y = m[1] * cx + m[5] * cy + m[9] * cz + m[13];
              var z = m[2] * cx + m[6] * cy + m[10] * cz + m[14];
              note(y, Math.hypot(x, z));
            }
          }
        }
      });
    });
    var rings = [], low = 0, high = 0;
    function ring(y, r, edge) {
      rings.push(edge ? [y, r, 1] : [y, r]);
      low = Math.min(low, y);
      high = Math.max(high, y);
    }
    Object.keys(bands).forEach(function (key) {
      var band = bands[key];
      ring(band.lo, band.r);
      if (band.hi > band.lo) ring(band.hi, band.r);
    });
    // Rings marked ``edge`` may run into the margin, but not off the panel:
    // the shadow on the floor, and an effect's particles as they fade.  The
    // fully-lit ones stay inside the margin like the character does.
    ring(0, Math.max(SHADOW[0], SHADOW[1]), true);
    var hat = (descriptor.items || {}).hat;
    if (hat && hat.tier === 'unusual' && hat.effect_def) {
      var anchor = Avatar.hatAnchor([0, 0, 0], 0, hat)[1];
      [1, 0.5].forEach(function (alpha) {
        var plume = effectReach(hat.effect_def, alpha);
        var edge = alpha < 1;
        // a sprite faces the camera, so it adds its size to the column's
        // width, and above and below it -- not both at once
        for (var k = 0; k <= 6; k++) {
          ring(anchor + plume.low + (plume.high - plume.low) * k / 6,
               plume.radius, edge);
        }
        ring(anchor + plume.top, plume.centre, edge);
        ring(anchor + plume.bottom, plume.centre, edge);
      });
    }
    return { rings: rings, low: low, high: high };
  }

  /* Where to aim and how far back to stand so the silhouette fills
     ``1 - 2 * margin`` of the panel -- height or width, whichever runs out
     first -- and sits in the middle of it, at every angle of the spin.

     The preview's eye rises as it backs off, so there is no closed form:
     project every ring, see how much of the frame it covers and how far
     off centre it sits, correct both, and go again.  It settles in a few
     passes, and it starts from the last answer. */
  function fitView(profile, tilt, aspect, margin, guess) {
    var tanY = Math.tan(PREVIEW_FOV * 0.5 * Math.PI / 180);
    var tanX = tanY * Math.max(0.2, aspect);
    var target = 1 - 2 * margin;
    // an ``edge`` ring may come this much closer to the edge than the rest
    var slack = 2 * Math.max(0, margin - EDGE_MARGIN);
    var rings = profile.rings;
    var focus = guess ? guess.focus : (profile.low + profile.high) / 2;
    var d = guess ? guess.distance : 12;
    for (var pass = 0; pass < 12; pass++) {
      var rise = Math.sin(tilt) * d * 0.85 + 0.6;       // as in loop() below
      var len = Math.hypot(d, rise);
      var fy = -rise / len, fz = -d / len;              // looking along -z
      var uy = d / len, uz = -rise / len;
      var top = -1e9, bottom = 1e9, side = 0;
      for (var i = 0; i < rings.length; i++) {
        var vy = rings[i][0] - focus - rise;
        var r = rings[i][1];
        var giveY = rings[i][2] ? slack * tanY : 0;
        var giveX = rings[i][2] ? slack * tanX : 0;
        for (var j = 0; j < RING; j++) {
          var vz = RING_SIN[j] * r - d;
          var depth = vy * fy + vz * fz;
          if (depth < 0.1) continue;
          var sy = (vy * uy + vz * uz) / depth;
          top = Math.max(top, sy - giveY);
          bottom = Math.min(bottom, sy + giveY);
          side = Math.max(side, Math.abs(RING_COS[j] * r) / depth - giveX);
        }
      }
      var fill = Math.max((top - bottom) / (2 * tanY), side / tanX);
      // raise the camera with the aim to centre the silhouette, then back
      // off (or close in) until it fills the share of the frame it should
      var shift = ((top + bottom) / 2) * len / uy;
      var next = Math.max(3, d * fill / target);
      focus += shift;
      var settled = Math.abs(shift) < 1e-3 && Math.abs(next - d) < 1e-3;
      d = next;
      if (settled) break;
    }
    return { focus: focus, distance: d };
  }

  function LivePreview(container, descriptor) {
    this.container = container;
    this.descriptor = descriptor;
    this.canvas = document.createElement('canvas');
    this.canvas.style.width = '100%';
    this.canvas.style.height = '100%';
    container.insertBefore(this.canvas, container.firstChild);
    this.renderer = new Renderer(this.canvas, { antialias: true });
    if (this.renderer.failed) {
      container.innerHTML = '<div style="padding:20px;text-align:center;color:#6f8095">' +
        'Your browser could not start WebGL, so the 3D preview is unavailable.</div>';
      this.failed = true;
      return;
    }
    this.particles = new Particles(this.renderer.gl);
    this.applyTheme();
    this.renderer.far = 200;
    this.angle = -0.45;
    this.tilt = 0.2;
    // The camera fits the character in whatever it is wearing; ``zoom`` is
    // the viewer's scroll on top of that, and ``margin`` the share of the
    // panel left clear above and below it (or either side, if the outfit
    // is wider than it is tall for the panel).
    this.zoom = 1;
    this.margin = 0.04;
    this.poseState = 'idle';
    this.profile = avatarProfile(descriptor, this.poseState);
    this.frame = null;      // eased focus and distance, set on the first frame
    this.spin = true;
    this.time = 0;
    this.poseSpeed = 0;
    this.swapT = -1;        // >= 0 while a model swap is playing
    this.swapApply = null;
    this.glide = 0;         // easing the camera back without moving the angle
    this.markHome();
    this.bindInput();
    this.loop = this.loop.bind(this);
    requestAnimationFrame(this.loop);
  }

  LivePreview.prototype.bindInput = function () {
    var self = this;
    var dragging = false, decided = false, touch = false;
    var lastX = 0, lastY = 0, startX = 0, startY = 0;
    // On a touch screen the preview must not eat a vertical page scroll, so a
    // drag only claims the gesture once it is clearly sideways.
    this.canvas.style.touchAction = 'pan-y';
    this.canvas.addEventListener('pointerdown', function (e) {
      dragging = true;
      touch = e.pointerType === 'touch';
      decided = !touch;
      lastX = startX = e.clientX; lastY = startY = e.clientY;
      self.glide = 0;                 // the viewer takes the camera back
      if (!touch) {
        self.spin = false;
        self.canvas.setPointerCapture(e.pointerId);
      }
    });
    this.canvas.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      if (!decided) {
        var dx = Math.abs(e.clientX - startX);
        var dy = Math.abs(e.clientY - startY);
        if (dx < 6 && dy < 6) return;
        if (dy > dx) { dragging = false; return; }   // let the page scroll
        decided = true;
        self.spin = false;
        self.canvas.style.touchAction = 'none';
        try { self.canvas.setPointerCapture(e.pointerId); } catch (err) {}
      }
      self.angle -= (e.clientX - lastX) * 0.011;
      self.tilt = Math.max(-0.7, Math.min(0.95, self.tilt + (e.clientY - lastY) * 0.008));
      lastX = e.clientX; lastY = e.clientY;
    });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (name) {
      self.canvas.addEventListener(name, function () {
        dragging = false;
        decided = false;
        self.canvas.style.touchAction = 'pan-y';
      });
    });
    this.canvas.addEventListener('wheel', function (e) {
      e.preventDefault();
      self.glide = 0;
      self.zoom = Math.max(0.5, Math.min(2.1, self.zoom * (1 + e.deltaY * 0.001)));
    }, { passive: false });
  };

  LivePreview.prototype.setDescriptor = function (descriptor) {
    // A different build walks differently, so easing out of the old one's
    // pose would be easing between two gaits.  Changing build starts the new
    // character in its own pose; everything else (a colour, a hat) keeps the
    // pose it is holding.
    if (Avatar.bodyType(descriptor) !== Avatar.bodyType(this.descriptor)) {
      Avatar.resetPose(this);
    }
    this.descriptor = descriptor;
    this.profile = avatarProfile(descriptor, this.poseState);  // eased to
  };

  /* The preview paints its own sky, and it is a night one whichever theme the
     page is wearing -- see AVATAR_SKY.  The welcome stage is a deeper blue so
     it sits inside the hero panel rather than on top of it. */
  LivePreview.prototype.applyTheme = function () {
    this.dark = true;
    if (this.skyMode === 'stage') {
      this.renderer.setSky({ top: '#0f2540', horizon: '#1d4570',
                             sun: [0.35, 0.85, 0.4], clouds: 0.0,
                             tint: '#7fb0e0' });
      this.renderer.setAmbient('#5b7ea8');
      return;
    }
    this.renderer.setSky(AVATAR_SKY);
    // keep a little ambient bounce so a dark scene does not crush the model
    this.renderer.setAmbient(AVATAR_AMBIENT);
  };

  LivePreview.prototype.loop = function (now) {
    if (this.failed) return;
    requestAnimationFrame(this.loop);
    if (!this.container.offsetParent && this.container.offsetWidth === 0) return;
    var dt = Math.min(0.05, (now - (this.last || now)) / 1000);
    this.last = now;
    this.time += dt;
    if (this.spin) this.angle += dt * 0.32;
    this.stepGlide(dt);
    var swap = this.stepSwap(dt);
    this.renderer.resize();
    var parts = Avatar.build(this.descriptor, {
      position: [0, swap.lift, 0], yaw: 0, time: this.time,
      // the preview keeps its own pose between frames, so switching the
      // posed state (or rolling a look with a different gait) eases across
      // instead of cutting
      pose: Avatar.smoothPose(this, this.poseState, this.time, this.poseSpeed,
                              this.descriptor, dt)
    });
    if (swap.alpha < 0.999) {
      for (var pi = 0; pi < parts.length; pi++) {
        var pt = parts[pi];
        pt.a = (pt.a === undefined ? 1 : pt.a) * swap.alpha;
      }
    }
    var pet = this.descriptor.pet && global.Pet ? this.descriptor.pet : null;
    if (pet) {
      // the pet stands at their side and keeps herself busy
      if (!this.petShow || this.petShow.pet !== pet) this.petShow = new Pet.Showcase(pet);
      var petPose = this.petShow.step(dt);
      var petParts = Pet.build(pet, { position: [Thumbs.PET_SPOT[0], swap.lift, Thumbs.PET_SPOT[2]],
                                      yaw: Thumbs.PET_YAW, pose: petPose, time: this.time,
                                      alpha: swap.alpha < 0.999 ? swap.alpha : undefined });
      parts = parts.concat(petParts);
    }
    var hat = (this.descriptor.items || {}).hat;
    var unusual = (hat && hat.tier === 'unusual' && hat.effect_def) ? 1 : 0;
    // Aim at the middle of what the character is wearing and stand back
    // just far enough for all of it to fill the panel -- a tall hat, a
    // narrow panel, an Unusual effect's plume and a tilt from above all move
    // the camera rather than the crop.  Eased, so a new outfit slides into
    // frame instead of the camera jumping to it.
    var aspect = this.renderer.aspect || 1;
    var fit = this.fit;
    if (!fit || fit.profile !== this.profile || fit.tilt !== this.tilt ||
        fit.aspect !== aspect || fit.margin !== this.margin) {
      fit = this.fit = {
        profile: this.profile, tilt: this.tilt, aspect: aspect,
        margin: this.margin,
        view: fitView(this.profile, this.tilt, aspect, this.margin,
                      this.fit && this.fit.view)
      };
    }
    var want = fit.view;
    if (!this.frame) this.frame = { focus: want.focus, distance: want.distance };
    // backing off to make room is quicker than closing in, so a taller
    // outfit is only ever cut off for a moment on its way into frame
    var ease = Math.min(1, dt * (want.distance > this.frame.distance ? 10 : 5));
    this.frame.focus += (want.focus - this.frame.focus) * ease;
    this.frame.distance += (want.distance - this.frame.distance) * ease;
    var distance = this.frame.distance * this.zoom;
    this.renderer.beginFrame(dt);
    parts.forEach(function (part) { this.renderer.push(part); }, this);
    // Simple ground shadow.  It draws in the opaque pass, so during a swap it
    // closes up rather than fading -- same read, no see-through disc.
    var shadow = 0.25 + 0.75 * swap.alpha;
    this.renderer.pushRaw('cyl', 0, 0.02, 0, 0, 0, 0,
                          SHADOW[0] * 2 * shadow, 0.04, SHADOW[1] * 2 * shadow,
                          [0.35, 0.42, 0.5], 0.32, 0, 0, 0.8, null);
    if (pet) {
      this.renderer.pushRaw('cyl', Thumbs.PET_SPOT[0], 0.02, Thumbs.PET_SPOT[2], 0, 0, 0,
                            1.7 * shadow, 0.04, 1.4 * shadow,
                            [0.35, 0.42, 0.5], 0.28, 0, 0, 0.8, null);
    }
    var centre = [0, this.frame.focus, 0];
    var eye = [
      centre[0] + Math.sin(this.angle) * distance,
      centre[1] + Math.sin(this.tilt) * distance * 0.85 + 0.6,
      centre[2] + Math.cos(this.angle) * distance
    ];
    this.renderer.setCameraMatrix(eye, centre, PREVIEW_FOV);
    if (unusual && swap.alpha > 0.02) {
      this.particles.setEmitter('hat', hat.effect_def,
                                Avatar.hatAnchor([0, swap.lift, 0], 0, hat));
    } else {
      this.particles.clearEmitter('hat');
    }
    this.particles.update(dt);
    this.renderer.render();
    this.particles.draw(this.renderer);
  };

  /* Remember the current camera as "home".  Called once the caller has
     finished positioning the preview, so glideHome eases back to the framing
     the page asked for rather than the constructor's defaults. */
  LivePreview.prototype.markHome = function () {
    this.home = { angle: this.angle, tilt: this.tilt, zoom: this.zoom };
  };

  /* Ease the camera back to the framing the page asked for -- but leave the
     heading alone.  The turn is the one thing that must not jump: whichever
     way the character happens to be facing when the outfit changes is the way
     the next one carries on from, so the rotation reads as one unbroken take.
     A tilt or a zoom the viewer changed does come back, and it slides. */
  LivePreview.prototype.glideHome = function () {
    if (!this.home) return;
    this.glide = 1;
    this.spin = true;
  };

  LivePreview.prototype.stepGlide = function (dt) {
    if (!this.glide || !this.home) return;
    var k = Math.min(1, dt * 4.5);
    this.tilt += (this.home.tilt - this.tilt) * k;
    this.zoom += (this.home.zoom - this.zoom) * k;
    if (Math.abs(this.home.tilt - this.tilt) < 0.002 &&
        Math.abs(this.home.zoom - this.zoom) < 0.002) {
      this.tilt = this.home.tilt;
      this.zoom = this.home.zoom;
      this.glide = 0;
    }
  };

  /* Hand over a new look without touching anything but the character.  The
     model dissolves, ``apply`` swaps what it is wearing at the low point, and
     the new one settles up into place.  The canvas, the stage behind it and
     the camera's turn are all left exactly as they were -- the old CSS fade
     moved the painted sky along with the character, which is precisely what
     made a swap read as the whole panel flinching. */
  var SWAP_OUT = 0.26, SWAP_IN = 0.34;

  LivePreview.prototype.swapModel = function (apply) {
    if (typeof apply !== 'function') return;
    if (this.failed) { apply(); return; }
    if (this.swapApply) this.swapApply();      // a rapid re-roll never skips one
    this.swapApply = apply;
    this.swapT = 0;
  };

  LivePreview.prototype.stepSwap = function (dt) {
    if (this.swapT < 0) return { alpha: 1, lift: 0 };
    this.swapT += dt;
    if (this.swapT < SWAP_OUT) {
      var k = this.swapT / SWAP_OUT;
      return { alpha: 1 - k * k, lift: -0.22 * k * k };
    }
    if (this.swapApply) {
      this.swapApply();
      this.swapApply = null;
      // the outgoing hat's particles go with it rather than raining on the
      // character that replaces it
      this.particles.clearEmitter('hat');
      this.particles.count = 0;
    }
    var j = Math.min(1, (this.swapT - SWAP_OUT) / SWAP_IN);
    var e = 1 - Math.pow(1 - j, 3);
    if (j >= 1) { this.swapT = -1; return { alpha: 1, lift: 0 }; }
    return { alpha: e, lift: -0.5 * (1 - e) };
  };

  LivePreview.prototype.setPose = function (state) {
    this.poseState = state || 'idle';
    this.poseSpeed = (state === 'run') ? 1 : (state === 'walk' ? 0.6 : 0);
    this.profile = avatarProfile(this.descriptor, this.poseState);
  };

  Thumbs.LivePreview = LivePreview;

  // ----------------------------------------------------- random characters
  /* The welcome page shows one character rather than a shelf of them, so that
     character has to earn its place: every reload (and every Shuffle) rolls a
     fresh build, outfit, face and palette straight out of the live catalogue,
     with the same 3D rig the profile and the game use.  Nothing here is
     hand-drawn, so a hat added to the catalogue can turn up on the front page
     the same day. */
  // No sitting: there is no chair on the stage, so a seated pose reads as a
  // character floating in mid-air.
  var HERO_POSES = ['idle', 'walk', 'run', 'jump'];
  /* The first looks a visitor sees are the advert for the place, so they do
     not get to roll a bare head standing still: the opening two always wear
     an Unusual and are always moving.  After that the stage goes back to
     rolling honestly, which is the point of a shuffle. */
  var HERO_OPENING_LOOKS = 2;
  var HERO_MOVING_POSES = ['walk', 'run'];
  var heroLooksShown = 0;
  var HERO_POSE_LABELS = {
    idle: 'Standing by', walk: 'On the move', run: 'Sprinting',
    jump: 'Mid-jump'
  };

  function pick(list) {
    return list.length ? list[Math.floor(Math.random() * list.length)] : null;
  }

  function bySlot(slot) {
    var out = [];
    for (var id in Thumbs.catalog) {
      if (!Thumbs.catalog.hasOwnProperty(id)) continue;
      var item = Thumbs.catalog[id];
      if (item.slot !== slot) continue;
      // "No Shirt" and "No Pants" are catalogue entries meaning bare; a random
      // look that rolls them reads as an unfinished character, not a choice
      if (/_none$/.test(id)) continue;
      out.push(item);
    }
    return out;
  }

  // Used for the very first character, before /api/catalog has answered.
  var FALLBACK_PALETTE = ['#f5cd30', '#c4281c', '#0d69ac', '#2f9e55', '#8b3fd6',
                          '#d3592b', '#6d6e6c', '#a3a2a5', '#f3cf9b', '#008f9c'];
  // Never dealt to a random look, whatever the server's palette says.
  var RANDOM_EXCLUDED = { '#cc8e69': 1, '#287f47': 1, '#1b2a35': 1,
                          '#40292a': 1, '#7c503a': 1 };

  function paletteHex() {
    var list = (Thumbs.randomPalette && Thumbs.randomPalette.length)
      ? Thumbs.randomPalette : Thumbs.palette;
    if (list && list.length) {
      list = list.filter(function (entry) {
        return entry && entry.hex && !RANDOM_EXCLUDED[entry.hex.toLowerCase()];
      });
    }
    if (list && list.length) {
      var entry = pick(list);
      if (entry && entry.hex) return entry.hex;
    }
    return pick(FALLBACK_PALETTE);
  }

  /* The brand's own character, for the family pages: the classic yellow
     (a few close shades of it) and a blue body (torso a brighter blue than
     the legs), with no shirt or trousers over it to change that. */
  var BRAND_LOOK = {
    skin: ['#f5cd30', '#ffcd3c', '#f2c12e', '#ffd75e'],
    torso: ['#2b67f6', '#1d4fd6', '#0d69ac', '#3a7cf7'],
    legs: ['#1847c2', '#1d4fd6', '#0f2d7a', '#2b5fa8']
  };
  Thumbs.brandLook = BRAND_LOOK;

  Thumbs.randomLook = function (options) {
    options = options || {};
    var brand = options.brand ? (typeof options.brand === 'object' ? options.brand : BRAND_LOOK) : null;
    var skin = brand ? pick(brand.skin) : paletteHex();
    var legs = brand ? pick(brand.legs) : paletteHex();
    var torso = brand ? pick(brand.torso) : paletteHex();
    var descriptor = {
      // every build in the rig gets a turn on the welcome stage, so a new
      // one shows up out front the day it ships
      body_type: pick(Avatar.BODY_TYPES),
      colors: {
        head: skin, torso: torso, left_arm: skin, right_arm: skin,
        left_leg: legs, right_leg: legs
      },
      items: {}
    };
    var chips = [];
    function wear(slot, chance) {
      var item = pick(bySlot(slot));
      if (!item || Math.random() > chance) return null;
      descriptor.items[slot] = { item_id: item.id, slot: slot, data: item.data,
                                 tier: 'normal', effect: '' };
      chips.push({ slot: slot, name: item.name, rarity: item.rarity });
      return item;
    }
    var face = wear('face', 1);
    // An Unusual has to sit on something, so a forced one forces the hat too
    var hat = wear('hat', options.forceUnusual ? 1 : 0.92);
    if (!brand) {
      // (the brand's character keeps its blue body on show)
      wear('shirt', 0.8);
      wear('pants', 0.72);
    }
    wear('back', 0.34);
    // roughly one look in four wears an Unusual, which is the whole point of
    // the hat aisle and the thing worth showing a visitor
    var effectIds = Object.keys(Thumbs.effects || {});
    var unusual = '';
    if (hat && effectIds.length &&
        (options.forceUnusual ||
         Math.random() < (options.unusualChance || 0.28))) {
      unusual = pick(effectIds);
      descriptor.items.hat.tier = 'unusual';
      descriptor.items.hat.effect = unusual;
      descriptor.items.hat.effect_def = Thumbs.effects[unusual];
    }
    return {
      descriptor: descriptor,
      chips: chips,
      hat: hat,
      face: face,
      unusual: unusual,
      unusualName: unusual ? (Thumbs.effects[unusual] || {}).name : '',
      pose: options.pose || pick(HERO_POSES)
    };
  };

  Thumbs.heroPoses = HERO_POSES;
  Thumbs.posePreviewLabel = function (state) {
    return HERO_POSE_LABELS[state] || 'Standing by';
  };

  Thumbs.retheme = function () {
    document.querySelectorAll('.avatar-view').forEach(function (el) {
      if (el.__preview && el.__preview.applyTheme) el.__preview.applyTheme();
    });
  };

  // ---------------------------------------------------------------- boot
  function observe() {
    var observer = null;
    if (window.IntersectionObserver) {
      observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          observer.unobserve(entry.target);
          paint(entry.target);
        });
      }, { rootMargin: '160px' });
    }
    function schedule(el) {
      if (observer) observer.observe(el);
      else paint(el);
    }
    document.querySelectorAll('canvas.item-thumb[data-item]').forEach(schedule);
    document.querySelectorAll('canvas.avatar-thumb[data-user]').forEach(schedule);
    document.querySelectorAll('canvas.world-shot[data-world]').forEach(schedule);
    document.querySelectorAll('canvas.zombie-shot[data-zombie]').forEach(schedule);
  }

  function paint(el) {
    if (el.dataset.item !== undefined && el.classList.contains('item-thumb')) {
      if (!el.dataset.item) return;
      // a tile that asked for it runs the effect live instead of as a still
      if (el.dataset.liveEffect && el.dataset.effect) {
        Thumbs.animateItem(el, el.dataset.item, el.dataset.effect);
      } else {
        Thumbs.renderItem(el, el.dataset.item, el.dataset.effect);
      }
    } else if (el.dataset.user) {
      Thumbs.renderAvatarFor(el, el.dataset.user);
    } else if (el.dataset.world) {
      var kind = el.dataset.world;
      if (el.dataset.worldScript && !Thumbs.worldScenes[kind]) {
        Thumbs.loadScript(el.dataset.worldScript).then(function () {
          Thumbs.renderWorld(el, kind, null);
        }, function () { Thumbs.renderWorld(el, kind, null); });
        return;
      }
      Thumbs.renderWorld(el, kind, null);
    } else if (el.dataset.zombie) {
      Thumbs.renderZombie(el, el.dataset.zombie);
    }
  }

  Thumbs.paint = paint;
  Thumbs.rescan = observe;
  // For pages that load the engine after the fact (the family pages) and so
  // mount their previews themselves rather than on DOMContentLoaded.
  Thumbs.LivePreview = LivePreview;

  /* Hand a hero stage a freshly rolled look.  The character itself dissolves
     and settles back in -- nothing else on the stage is touched -- and the
     caption changes on the same frame the model does, so the two never
     disagree.  A tilt or zoom the viewer left behind slides home; the turn
     carries straight on from wherever it had got to. */
  Thumbs.dressHero = function (el, options) {
    var preview = el && el.__preview;
    if (!preview || preview.failed) return null;
    var opts = {};
    for (var key in (options || {})) {
      if (Object.prototype.hasOwnProperty.call(options, key)) {
        opts[key] = options[key];
      }
    }
    // Counted here rather than in randomLook, because it is the stage that
    // has an opening -- a thumbnail rolling a look is not part of it.
    if (heroLooksShown < HERO_OPENING_LOOKS) {
      if (opts.forceUnusual === undefined) opts.forceUnusual = true;
      if (!opts.pose) opts.pose = pick(HERO_MOVING_POSES);
    }
    heroLooksShown++;
    var look = Thumbs.randomLook(opts);
    function apply() {
      preview.setDescriptor(look.descriptor);
      preview.setPose(look.pose);
      el.__look = look;
      el.dispatchEvent(new CustomEvent('look', { bubbles: true, detail: look }));
    }
    if (el.__look) {
      preview.swapModel(apply);
    } else {
      apply();
    }
    preview.glideHome();
    return look;
  };

  document.addEventListener('DOMContentLoaded', function () {
    if (typeof Renderer === 'undefined') return;
    /* None of this waits on the catalogue.  Every painter below fetches it
       for itself and the hero starts on a character it can build without one,
       because hanging the whole page off a single request is what left a
       phone on a weak connection looking at empty panels. */
    observe();
    document.querySelectorAll('.avatar-view[data-avatar]').forEach(function (el) {
      var descriptor;
      try { descriptor = JSON.parse(el.dataset.avatar); } catch (e) { return; }
      el.__preview = new LivePreview(el, descriptor);
    });
    document.querySelectorAll('.avatar-view[data-avatar-hero]').forEach(function (el) {
      var look = Thumbs.randomLook();
      var preview = new LivePreview(el, look.descriptor);
      if (preview.failed) return;
      preview.skyMode = 'stage';
      preview.applyTheme();
      preview.setPose(look.pose);
      // Framed so the stage is filled rather than floated in -- and, like
      // every preview, fitted to the look it is wearing, hat, effect and
      // all, so a tall one is never cropped.
      preview.margin = 0.05;
      preview.markHome();
      el.__preview = preview;
      el.__look = look;
      el.dispatchEvent(new CustomEvent('look', { bubbles: true, detail: look }));
      // ...then dress it properly once the catalogue turns up
      Thumbs.loadCatalog().then(function () { Thumbs.dressHero(el); });
    });
    // (only on a page that has a demo stand-in: the catalogue is big, and
    // every other painter fetches it for itself when it needs it)
    if (document.querySelector('.avatar-view[data-avatar-demo]')) Thumbs.loadCatalog().then(function () {
      document.querySelectorAll('.avatar-view[data-avatar-demo]').forEach(function (el) {
        el.__preview = new LivePreview(el, {
          body_type: Avatar.RIG.bodies[el.dataset.avatarDemo]
            ? el.dataset.avatarDemo : 'male',
          colors: { head: '#f5cd30', torso: '#c4281c', left_arm: '#f5cd30',
                    right_arm: '#f5cd30', left_leg: '#1b2a35', right_leg: '#1b2a35' },
          items: {
            face: { item_id: 'face_smile', slot: 'face',
                    data: (Thumbs.catalog.face_smile || {}).data },
            hat: { item_id: 'hat_red_cap', slot: 'hat', tier: 'unusual',
                   effect: 'burning',
                   effect_def: (Thumbs.effects || {}).burning,
                   data: (Thumbs.catalog.hat_red_cap || {}).data }
          }
        });
      });
    });
  });

  global.Thumbs = Thumbs;
})(window);
