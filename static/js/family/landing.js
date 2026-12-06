/* /parent_signup_l -- the landing page's living parts.

   The page is one story told in a scroll, and this keeps it moving:

   * the hero's island (haven.js mounts it): every message its shield turns
     away comes here as "haven:blocked" and gets the note a parent would
     see; friendly notes come in between, and a hint says it can be tapped
   * out there (#why): the rain's lightning, each quote lit word by word as
     it is read (the marked words underlined once it has been), the tally,
     and the belt of headlines sliding past
   * in here (#safety): the clouds part, then one day under the shield --
     each hour the reader reaches relights the island (haven's setLight),
     sets the clock, and has the island act it out: a friend says hi,
     messages bounce off, balloons go up, lanterns rise at bedtime
   * Safe Chat for real, the dashboard (one tab per child), the live
     character, the road through the three steps, and the last island at
     dusk that answers a valid email with fireworks
   * the red strip lights the chapter being read and fills a thin bar

   None of it is needed to read the page or to sign up: every call to action
   is a plain link, the questions are <details>, the waiting islands keep a
   still picture until they wake, every loop stops off screen or in a hidden
   tab, and prefers-reduced-motion gets the page standing still. */
(function () {
  'use strict';
  var FAM = window.FAM;
  var $ = FAM.$;
  var $$ = FAM.$$ || function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var hasIO = 'IntersectionObserver' in window;
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
  function later(fn, ms) { return setTimeout(fn, ms); }
  /* watch an element: fn(visible) every time it comes or goes */
  function watch(el, fn, opts) {
    if (!el) return;
    if (!hasIO) { fn(true); return; }
    new IntersectionObserver(function (entries) { fn(entries[0].isIntersecting, entries[0]); }, opts || {}).observe(el);
  }

  /* ------------------------------------------------- the bar and the CTA */
  var nav = $('#lp-nav');
  var sticky = $('#lp-sticky');
  var heroCta = $('#hero-cta');
  var finalSec = $('#start');
  var heroGone = false;
  var finalHere = false;
  function stickyUpdate() {
    if (!sticky) return;
    var show = heroGone && !finalHere;
    sticky.classList.toggle('show', show);
    sticky.setAttribute('aria-hidden', show ? 'false' : 'true');
    var link = sticky.querySelector('a');
    if (link) link.tabIndex = show ? 0 : -1;
  }
  if (hasIO) {
    if (heroCta) new IntersectionObserver(function (entries) {
      heroGone = !entries[0].isIntersecting && entries[0].boundingClientRect.top < 0;
      stickyUpdate();
    }).observe(heroCta);
    if (finalSec) new IntersectionObserver(function (entries) {
      finalHere = entries[0].isIntersecting;
      stickyUpdate();
    }, { threshold: 0.15 }).observe(finalSec);
  }

  /* ------------------------------------------------------ ad conversions */
  document.addEventListener('click', function (e) {
    var cta = e.target.closest('[data-cta]');
    if (cta) FAM.track('Lead', { content_name: 'landing_' + cta.getAttribute('data-cta') });
  });

  /* ------------------------------------- in-page links glide to their place */
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var id = a.getAttribute('href').slice(1);
    var target = id && document.getElementById(id);
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    try { history.replaceState(null, '', '#' + id); } catch (err) { /* file:// */ }
  });

  /* ============================================================ the notes
     Each island's shield turns away what flies at it, and every message it
     stops arrives as "haven:blocked" with the note a parent would see. */
  var sides = {};
  function note(box, spec) {
    if (!box) return;
    var n = document.createElement('div');
    sides[box.id] = (sides[box.id] || 0) + 1;
    n.className = 'lp-note' + (sides[box.id] % 2 ? '' : ' right');
    n.innerHTML = '<span class="lp-note-ic ' + spec.ic + '"><svg class="f-ic sm"><use href="#i-' + spec.icon +
      '"/></svg></span><span><b>' + FAM.esc(spec.title) + '</b>' +
      (spec.meter ? '<span class="lp-note-meter"><i></i></span>' : '<small>' + FAM.esc(spec.sub || '') + '</small>') +
      '</span>';
    box.appendChild(n);
    while (box.children.length > 2) box.removeChild(box.firstChild);
    later(function () {
      n.classList.add('out');
      later(function () { if (n.parentNode) n.parentNode.removeChild(n); }, 460);
    }, 3800);
  }
  function listenBlocked(host, box, who) {
    if (!host) return;
    var last = 0;
    host.addEventListener('haven:blocked', function (e) {
      var spec = e.detail || {};
      var now = performance.now();
      if (now - last < 1500) return;
      last = now;
      note(box, spec.storm
        ? { ic: 'blue', icon: 'shield-check', title: spec.title, sub: 'Rain outside, sunshine in · nothing got through' }
        : { ic: 'blue', icon: 'shield-check', title: spec.title, sub: who + ' never saw it · you’ve been told' });
    });
  }

  /* =============================================================== HERO */
  var hero = $('#hero');
  var heroVisible = true;
  watch(hero, function (v) { heroVisible = v; });
  var heroNotes = $('#lp-notes');
  var heroHost = hero ? hero.querySelector('[data-haven]') : null;
  listenBlocked(heroHost, heroNotes, 'Mia');
  var GOOD = [
    { ic: 'good', icon: 'user-check', title: 'You approved Leo', sub: 'Mia’s new friend · just now' },
    { ic: 'sun', icon: 'clock', title: '42 of 60 minutes today', meter: true },
    { ic: 'grape', icon: 'moon', title: 'Quiet hours at 8:00 pm', sub: 'Games rest until morning' },
    { ic: 'good', icon: 'pulse', title: 'Mia is playing Sky Sprint', sub: 'With 2 approved friends' }
  ];
  var goodIndex = 0;
  function boot() {
    if (reduce) { note(heroNotes, GOOD[0]); return; }
    later(function tick() {
      if (heroVisible && !document.hidden) note(heroNotes, GOOD[goodIndex++ % GOOD.length]);
      later(tick, 6800 + Math.random() * 1200);
    }, 1400);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();

  /* the island answers taps: say so, once, if nobody has found out yet */
  var tapHint = $('#lp-tap');
  var stagebox = hero ? hero.querySelector('.lp-stagebox') : null;
  if (tapHint && stagebox) {
    var tapped = false;
    stagebox.addEventListener('pointerdown', function () { tapped = true; tapHint.classList.remove('show'); });
    later(function () {
      if (tapped || !heroVisible || !(heroHost && heroHost.haven)) return;
      tapHint.classList.add('show');
      later(function () { tapHint.classList.remove('show'); }, 5200);
    }, 6500);
  }

  /* the sky drifts a little with the pointer */
  if (hero && !reduce && window.matchMedia && matchMedia('(pointer: fine)').matches) {
    var skyRaf = 0, mx = 0, my = 0;
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      mx = ((e.clientX - r.left) / r.width - 0.5) * 2;
      my = ((e.clientY - r.top) / r.height - 0.5) * 2;
      if (skyRaf) return;
      skyRaf = requestAnimationFrame(function () {
        skyRaf = 0;
        hero.style.setProperty('--mx', mx.toFixed(3));
        hero.style.setProperty('--my', my.toFixed(3));
      });
    });
  }

  /* ========================================================== OUT THERE */
  var out = $('#why');
  /* lightning, now and then, while the storm is on screen */
  if (out && !reduce) {
    var outVisible = false, boltTimer = 0;
    var bolt = function () {
      boltTimer = 0;
      if (!outVisible) return;
      if (!document.hidden) {
        out.style.setProperty('--bx', (18 + Math.random() * 64).toFixed(0) + '%');
        out.classList.remove('flash');
        void out.offsetWidth;
        out.classList.add('flash');
      }
      boltTimer = later(bolt, 5200 + Math.random() * 7000);
    };
    watch(out, function (v) {
      outVisible = v;
      if (v && !boltTimer) boltTimer = later(bolt, 1600);
    });
  }

  /* each quote is lit word by word as it is read */
  var quotes = $$('[data-quote]').map(function (fig) {
    var text = fig.querySelector('[data-words]');
    var words = [];
    if (text && !reduce) {
      (function walk(node) {
        Array.prototype.slice.call(node.childNodes).forEach(function (child) {
          if (child.nodeType === 3) {
            var frag = document.createDocumentFragment();
            child.nodeValue.split(/(\s+)/).forEach(function (part) {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
              var w = document.createElement('span');
              w.className = 'lp-wd';
              w.textContent = part;
              frag.appendChild(w);
              words.push(w);
            });
            node.replaceChild(frag, child);
          } else if (child.nodeType === 1) {
            walk(child);
          }
        });
      })(text);
    }
    if (!words.length) fig.classList.add('lit');
    return { fig: fig, text: text, words: words, lit: 0 };
  });

  /* the tally counts up when it is reached */
  $$('[data-count-to]').forEach(function (b) {
    var to = parseInt(b.getAttribute('data-count-to'), 10) || 0;
    if (reduce || !hasIO) return;
    b.textContent = '0';
    var done = false;
    watch(b, function (v) {
      if (!v || done) return;
      done = true;
      FAM.countUp(b, to, 900);
    }, { threshold: 0.6 });
  });

  /* the headlines slide past on a belt (a second copy follows the first, so
     it never runs out); a hover, a focus or a touch holds it still */
  var belt = $('[data-belt]');
  if (belt && !reduce) {
    var track = belt.querySelector('.lp-belt-track');
    var items = $$('.lp-clip', track);
    items.forEach(function (li) {
      var copy = li.cloneNode(true);
      copy.setAttribute('aria-hidden', 'true');
      $$('a', copy).forEach(function (a) { a.tabIndex = -1; });
      track.appendChild(copy);
    });
    belt.classList.add('is-live');
    var setSpeed = function () {
      // the same speed on every screen: about 45 pixels a second
      belt.style.setProperty('--belt', Math.round(track.scrollWidth / 2 / 45) + 's');
    };
    setSpeed();
    window.addEventListener('resize', setSpeed);
    watch(belt, function (v) { belt.classList.toggle('is-held', !v); });
    var release = 0;
    belt.addEventListener('touchstart', function () {
      clearTimeout(release);
      belt.classList.add('is-held');
    }, { passive: true });
    belt.addEventListener('touchend', function () {
      release = later(function () { belt.classList.remove('is-held'); }, 2400);
    }, { passive: true });
  }

  /* ============================================================ IN HERE */
  var story = $('#safety');
  var part = story ? story.querySelector('.lp-part') : null;
  var beats = story ? $$('.lp-beat', story) : [];
  var storyHost = story ? story.querySelector('[data-haven-lazy]') : null;
  var storyNotes = $('#lp-story-notes');
  var clock = story ? story.querySelector('.lp-clock') : null;
  var clockTime = $('#lp-clock-time');
  var clockAmpm = $('#lp-clock-ampm');
  var clockLabel = $('#lp-clock-label');
  var beat = 0;
  var stormed = false;
  var nightTimer = 0;
  var BEAT_NOTES = {
    1: { ic: 'good', icon: 'user-check', title: 'You approved Leo', sub: 'Mia’s new friend · just now' },
    3: { ic: 'sun', icon: 'coin', title: 'Spent today: $0', sub: 'Nothing here costs real money' },
    4: { ic: 'grape', icon: 'moon', title: 'Quiet hours have started', sub: 'Games rest until 7:00 am' }
  };
  function world(host) { return host && host.haven; }
  function someKid(w) {
    var kids = (w.kids || []).filter(function (k) { return k.visible !== false; });
    return kids.length ? pick(kids) : null;
  }
  /* what the island acts out at each hour */
  function act(n) {
    var w = world(storyHost);
    var light = n >= 1 && beats[n - 1] ? beats[n - 1].getAttribute('data-light') : 'dawn';
    if (storyHost) storyHost.setAttribute('data-light', light);   // for an island not yet awake
    clearTimeout(nightTimer);
    if (!w) return;
    w.setLight(light);
    if (n === 1) {
      later(function () {
        var k = someKid(w);
        if (k) { k.vy = 14; k.happy = 1.4; w.say(k, pick(['hi Leo!', 'new friend!', 'yay!'])); w.heart(k); }
        note(storyNotes, BEAT_NOTES[1]);
      }, 500);
    } else if (n === 2) {
      w.launch();
      later(function () { w.launch(); }, 900);
      later(function () { w.launch(); }, 1900);
    } else if (n === 3) {
      w.event('balloons');
      later(function () { note(storyNotes, BEAT_NOTES[3]); }, 700);
    } else if (n === 4) {
      w.event('lanterns');
      later(function () { note(storyNotes, BEAT_NOTES[4]); }, 900);
      // and then it is night
      nightTimer = later(function () { if (beat === 4 && world(storyHost)) storyHost.haven.setLight('night'); }, 4200);
    }
  }
  function setBeat(n) {
    if (n === beat) return;
    beat = n;
    if (story) story.setAttribute('data-beat', String(n));
    beats.forEach(function (b, i) { b.classList.toggle('on', i === n - 1); });
    var b = beats[n - 1];
    if (b && clockTime) {
      clockTime.textContent = b.getAttribute('data-time');
      clockAmpm.textContent = b.getAttribute('data-ampm');
      clockLabel.textContent = b.getAttribute('data-label');
      if (clock && !reduce) {
        clock.classList.remove('tick');
        void clock.offsetWidth;
        clock.classList.add('tick');
      }
    }
    act(n);
  }
  if (storyHost) {
    listenBlocked(storyHost, storyNotes, 'Mia');
    /* the first time the island is seen, the storm from "out there" is still
       raging round it -- and stays outside */
    watch(storyHost, function (v) {
      var w = world(storyHost);
      if (!v || stormed || !w) return;
      stormed = true;
      if (beat <= 1) w.event('storm');
    }, { threshold: 0.4 });
  }

  /* the town at the foot of the story: as dusk falls, its windows come on
     house by house -- and the evening goes on in them, a light off here and
     on again there, while it's in view */
  var town = $('#safety > .lp-skyline');
  if (town) {
    var homes = $$('i', town);
    var evening = 0;
    if (reduce || !hasIO) town.classList.add('lit');
    else watch(town, function (v) {
      clearInterval(evening);
      if (!v) return;
      town.classList.add('lit');
      evening = setInterval(function () {
        if (document.hidden) return;
        var dark = homes.filter(function (h) { return h.classList.contains('off'); });
        // never more than three dark at once
        pick(dark.length >= 3 || (dark.length && Math.random() < 0.5) ? dark : homes).classList.toggle('off');
      }, 2600);
    }, { threshold: 0.5 });
  }

  /* ---------------------------------------- the islands that wait to wake */
  var finalHost = $('#start [data-haven-lazy]');
  function wake(host, then) {
    if (!host || !window.Haven || !Haven.mount) return;
    var woke = false;
    var go = function () {
      if (woke) return;
      woke = true;
      host.setAttribute('data-haven', host.getAttribute('data-haven-lazy') || 'panel');
      var w = Haven.mount(host);
      if (w && then) then(w);
    };
    if (!hasIO) { window.addEventListener('load', go); return; }
    var io = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) { io.disconnect(); go(); }
    }, { rootMargin: '700px 0px' });
    io.observe(host);
  }
  wake(storyHost, function () {
    // woken on its way into view: catch up with the hour already being read
    if (beat) act(beat);
  });
  var finalLit = false;
  wake(finalHost, function (w) {
    watch(finalHost, function (v) {
      if (!v || finalLit) return;
      finalLit = true;
      w.event('lanterns');
    }, { threshold: 0.35 });
  });

  /* ======================================================== THE SCROLL
     One pass per frame, at most: the bar, the chapter, the words, the
     clouds, the hour and the road. */
  var tabs = $$('.tabbar [data-spy]');
  var chapters = $$('[data-chapter]');
  var progress = null;
  var tabbar = $('.tabbar');
  if (tabbar) {
    progress = document.createElement('div');
    progress.className = 'lp-progress';
    progress.setAttribute('aria-hidden', 'true');
    progress.innerHTML = '<i></i>';
    tabbar.appendChild(progress);
  }
  var steps = $('[data-steps]');
  var stepEls = steps ? $$('.lp-step', steps) : [];
  var narrow = window.matchMedia ? matchMedia('(max-width: 920px)') : { matches: false };
  var phone = window.matchMedia ? matchMedia('(max-width: 640px)') : { matches: false };
  var spied = 'main';
  var frame = 0;

  function spy(id) {
    if (id === spied) return;
    var tab = null;
    tabs.forEach(function (t) { if (t.getAttribute('data-spy') === id) tab = t; });
    if (!tab) return;               // a chapter without a tab keeps the last one lit
    spied = id;
    tabs.forEach(function (t) { t.classList.toggle('on', t === tab); });
    var strip = tab.parentNode;
    if (strip && strip.scrollWidth > strip.clientWidth + 4) {
      var left = tab.offsetLeft - strip.offsetLeft - (strip.clientWidth - tab.offsetWidth) / 2;
      try { strip.scrollTo({ left: Math.max(0, left), behavior: reduce ? 'auto' : 'smooth' }); } catch (e) { strip.scrollLeft = left; }
    }
  }

  function update() {
    frame = 0;
    var vh = window.innerHeight || 800;
    var doc = document.documentElement;
    var max = Math.max(1, doc.scrollHeight - vh);
    if (progress) progress.firstChild.style.setProperty('--p', clamp(window.scrollY / max, 0, 1).toFixed(4));
    if (nav) nav.classList.toggle('is-scrolled', window.scrollY > 40);

    // the chapter being read: the last one whose top has passed a third of the way down
    var current = 'main';
    for (var i = 0; i < chapters.length; i++) {
      if (chapters[i].getBoundingClientRect().top < vh * 0.34) current = chapters[i].getAttribute('data-chapter');
    }
    spy(current);

    // the quotes, word by word (a word once lit stays lit)
    quotes.forEach(function (q) {
      if (!q.words.length || q.lit >= q.words.length) return;
      var r = q.text.getBoundingClientRect();
      if (r.top > vh || r.bottom < 0) return;
      var p = clamp((vh * 0.9 - r.top) / (r.height + vh * 0.32), 0, 1);
      var n = Math.ceil(p * q.words.length);
      while (q.lit < n) q.words[q.lit++].classList.add('on');
      if (q.lit >= q.words.length) q.fig.classList.add('lit');
    });

    if (story) {
      var sr = story.getBoundingClientRect();
      // the clouds part as the reader comes through them
      if (part && !reduce) part.style.setProperty('--part', clamp((vh * 0.75 - sr.top) / (vh * 0.55), 0, 1).toFixed(3));
      // the hour: the last beat whose top has passed the reading line
      if (sr.bottom > 0 && sr.top < vh) {
        var line = vh * (narrow.matches ? 0.72 : 0.56);
        var n = 0;
        for (var b = 0; b < beats.length; b++) if (beats[b].getBoundingClientRect().top < line) n = b + 1;
        setBeat(n);
      }
    }

    // the road through the three steps, and each brick turning green
    if (steps) {
      var tr = steps.getBoundingClientRect();
      if (tr.top < vh && tr.bottom > 0) {
        if (phone.matches) {
          stepEls.forEach(function (el) {
            if (el.getBoundingClientRect().top < vh * 0.72) el.classList.add('done');
          });
        } else {
          var road = clamp((vh * 0.86 - tr.top) / (vh * 0.46), 0, 1);
          steps.style.setProperty('--road', road.toFixed(3));
          stepEls.forEach(function (el, k) { if (road > 0.03 && road >= k / 2 - 0.001) el.classList.add('done'); });
        }
      }
    }
  }
  function onScroll() { if (!frame) frame = requestAnimationFrame(update); }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  update();

  /* ===================================================== be the stranger */
  var tryForm = $('#try-form');
  if (tryForm) {
    var thread = $('#try-thread');
    var input = $('#try-text');
    var shieldLine = $('#try-shield');
    var alertCard = $('#try-alert');
    var alertText = $('#try-alert-text');
    var alertTimer = 0;
    var busy = false;
    var scrollDown = function () { thread.scrollTop = thread.scrollHeight; };
    var send = function (text) {
      text = (text || '').trim();
      if (!text || busy) return;
      busy = true;
      var bubble = document.createElement('div');
      bubble.className = 'lp-bubble stranger checking';
      bubble.innerHTML = '<b>Stranger</b>';
      bubble.appendChild(document.createTextNode(text));
      thread.appendChild(bubble);
      scrollDown();
      FAM.post('/api/family/safechat-demo', { text: text }).then(function (res) {
        busy = false;
        bubble.classList.remove('checking');
        if (!res.ok) {
          bubble.appendChild(Object.assign(document.createElement('span'), { className: 'lp-verdict', textContent: res.error || 'Try again in a moment.' }));
          return;
        }
        if (res.action === 'block') {
          bubble.className = 'lp-bubble blocked';
          bubble.innerHTML = '<b>🛡 Blocked by Safe Chat</b>';
          bubble.appendChild(document.createTextNode('It contained ' + res.what + '. Mia never saw it.'));
          shieldLine.classList.add('flash');
          later(function () { shieldLine.classList.remove('flash'); }, 1400);
          alertText.textContent = 'Safe Chat blocked ' + res.what + ' sent to Mia.';
          alertCard.classList.add('show');
          clearTimeout(alertTimer);
          alertTimer = later(function () { alertCard.classList.remove('show'); }, 4200);
        } else if (res.action === 'mask') {
          bubble.className = 'lp-bubble stranger masked';
          bubble.innerHTML = '<b>Stranger</b>';
          bubble.appendChild(document.createTextNode(res.masked));
          bubble.insertAdjacentHTML('beforeend', '<span class="lp-verdict">••• Strong language blanked out</span>');
        } else {
          bubble.className = 'lp-bubble stranger ok';
          bubble.insertAdjacentHTML('beforeend', '<span class="lp-verdict"><svg class="f-ic sm"><use href="#i-check"/></svg>' +
            (res.action === 'flag' ? ' Delivered — and you were told' : ' Delivered — nothing risky in it') + '</span>');
        }
        while (thread.children.length > 10) thread.removeChild(thread.firstChild);
        scrollDown();
      });
    };
    tryForm.addEventListener('submit', function (e) {
      e.preventDefault();
      send(input.value);
      input.value = '';
    });
    var chips = $('#try-chips');
    if (chips) chips.addEventListener('click', function (e) {
      var chip = e.target.closest('[data-try]');
      if (!chip) return;
      chip.classList.add('sent');
      send(chip.getAttribute('data-try'));
    });
  }

  /* ================================================= the dashboard demo
     One tab per child, the way a family's dashboard has one page each. */
  var demo = $('#demo');
  if (demo) {
    var KIDS = [
      { name: 'Mia', live: true, status: 'Playing Sky Sprint', played: 42, limit: 60, bars: [46, 72, 38, 64, 58, 92, 70], feed: [
        { ask: true, title: 'Leo wants to be friends', sub: 'Waiting for your OK' },
        { title: 'Safe Chat blocked a phone number', sub: 'In a message to Mia · she never saw it' },
        { title: 'Quiet hours 8:00 pm – 7:00 am', sub: 'Games rest overnight' }] },
      { name: 'Leo', live: true, status: 'In Rail Rivals with 2 friends', played: 65, limit: 90, bars: [60, 48, 82, 55, 74, 96, 72], feed: [
        { good: true, title: 'You approved Sam', sub: 'Leo’s new friend · yesterday' },
        { title: 'Safe Chat stopped an invite to another app', sub: 'Sent to Leo · he never saw it' },
        { title: 'School days 90 min · weekends 2 hr', sub: 'A five-minute heads-up before time’s up' }] },
      { name: 'Ava', live: false, status: 'Offline · last played Prop Panic', played: 20, limit: 45, bars: [30, 44, 26, 40, 36, 62, 44], feed: [
        { good: true, title: 'Earned a badge in Prop Panic', sub: 'Hide and seek · this afternoon' },
        { title: 'Intense worlds are switched off', sub: 'Gentler worlds for under-10s' },
        { title: 'Quiet hours 7:30 pm – 7:00 am', sub: 'Games rest overnight' }] }
    ];
    var kidTabs = $$('.lp-kid[data-kid]', demo);
    var body = demo.querySelector('.lp-demo');
    var count = demo.querySelector('[data-demo-count]');
    var nameEl = demo.querySelector('[data-demo="name"]');
    var statusEl = demo.querySelector('[data-demo="status"]');
    var limitEl = demo.querySelector('[data-demo="limit"]');
    var feedEl = demo.querySelector('[data-demo="feed"]');
    var meter = demo.querySelector('.lp-demo-meter i');
    var bars = $$('.lp-demo-bars i', demo);
    var timers = [];
    var shown = 0;
    var demoVisible = false;
    var handsOn = false;
    var restart = function () {
      var moving = [meter].concat(bars);
      moving.forEach(function (el) { if (el) el.style.transition = 'none'; });
      demo.classList.remove('play');
      void demo.offsetWidth;
      moving.forEach(function (el) { if (el) el.style.transition = ''; });
      demo.classList.add('play');
    };
    var render = function (k, animate) {
      var kid = KIDS[k];
      shown = k;
      timers.forEach(clearTimeout);
      timers = [];
      kidTabs.forEach(function (t, i) {
        t.classList.toggle('on', i === k);
        t.setAttribute('aria-selected', i === k ? 'true' : 'false');
      });
      nameEl.textContent = kid.name;
      statusEl.className = kid.live ? '' : 'off';
      statusEl.innerHTML = '<span class="f-dot' + (kid.live ? ' live' : '') + '"></span> ' + FAM.esc(kid.status);
      limitEl.textContent = 'of ' + kid.limit;
      if (meter) meter.style.setProperty('--w', Math.round(kid.played / kid.limit * 100) + '%');
      bars.forEach(function (bar, i) { bar.style.setProperty('--h', kid.bars[i] + '%'); });
      feedEl.innerHTML = kid.feed.map(function (f) {
        return '<div class="lp-demo-item' + (f.ask ? ' ask' : (f.good ? ' good' : '')) + '"><span class="lp-demo-text"><b>' + FAM.esc(f.title) +
          '</b><small>' + FAM.esc(f.sub) + '</small></span>' + (f.ask
            ? '<span class="lp-demo-actions"><span class="btn small go lp-demo-yes">Approve</span><span class="btn small lp-demo-no">Decline</span>' +
              '<span class="lp-demo-done"><svg class="f-ic sm"><use href="#i-check"/></svg> Approved</span></span>'
            : '') + '</div>';
      }).join('');
      if (animate && !reduce) {
        body.classList.remove('swap');
        void body.offsetWidth;
        body.classList.add('swap');
      }
      restart();
      FAM.countUp(count, kid.played, 1300);
      var ask = feedEl.querySelector('.lp-demo-item.ask');
      if (ask && !reduce) {
        var yes = ask.querySelector('.lp-demo-yes');
        timers.push(later(function () { if (yes) yes.classList.add('press'); }, 2400));
        timers.push(later(function () { if (yes) yes.classList.remove('press'); ask.classList.add('approved'); }, 2850));
      }
    };
    kidTabs.forEach(function (t, i) {
      t.addEventListener('click', function () { handsOn = true; render(i, true); });
      t.addEventListener('keydown', function (e) {
        var to = e.key === 'ArrowRight' ? i + 1 : (e.key === 'ArrowLeft' ? i - 1 : -1);
        if (to < 0 || to >= kidTabs.length) return;
        e.preventDefault();
        handsOn = true;
        kidTabs[to].focus();
        render(to, true);
      });
    });
    var seen = false;
    watch(demo, function (v) {
      demoVisible = v;
      if (v && !seen) { seen = true; render(0, false); }
    }, { threshold: 0.35 });
    if (!hasIO) render(0, false);
    // while it is watched and nobody has picked a child, it shows each in turn
    setInterval(function () {
      if (demoVisible && !handsOn && !document.hidden && !reduce) render((shown + 1) % KIDS.length, true);
    }, 7800);
    // it leans towards the pointer, a little
    if (!reduce && window.matchMedia && matchMedia('(pointer: fine)').matches) {
      demo.addEventListener('pointermove', function (e) {
        var r = demo.getBoundingClientRect();
        demo.style.setProperty('--ry', (((e.clientX - r.left) / r.width - 0.5) * 6).toFixed(2) + 'deg');
        demo.style.setProperty('--rx', ((0.5 - (e.clientY - r.top) / r.height) * 5).toFixed(2) + 'deg');
      });
      demo.addEventListener('pointerleave', function () {
        demo.style.setProperty('--ry', '0deg');
        demo.style.setProperty('--rx', '0deg');
      });
    }
  }

  /* ================================================ the live character */
  var stage = $('#lp-stage');
  var caption = $('#lp-look');
  function webglOK() {
    try {
      var c = document.createElement('canvas');
      return !!(c.getContext('webgl') || c.getContext('experimental-webgl'));
    } catch (e) { return false; }
  }
  function loadScripts(list) {
    // the page already carries the engine for the islands; this is for when it doesn't
    if (window.Renderer && window.Thumbs && window.Avatar) return Promise.resolve();
    return list.reduce(function (chain, src) {
      return chain.then(function () {
        return new Promise(function (resolve, reject) {
          var s = document.createElement('script');
          s.src = src;
          s.async = false;
          s.onload = resolve;
          s.onerror = reject;
          document.body.appendChild(s);
        });
      });
    }, Promise.resolve());
  }
  function describe(look) {
    if (!caption || !look) return;
    var names = (look.chips || []).slice(0, 3).map(function (c) { return c.name; });
    if (look.unusual && look.unusualName) names.push(look.unusualName + ' effect');
    caption.textContent = names.length
      ? 'Today’s look: ' + names.join(' · ') + '. Every piece comes from the real catalogue.'
      : 'Hats, faces, outfits and pets to mix and match.';
  }
  function mountCharacter() {
    if (!window.Thumbs || !Thumbs.LivePreview || typeof Renderer === 'undefined') return;
    // the brand's character only: yellow skin, a blue body
    var BRAND = { brand: true };
    var look = Thumbs.randomLook(BRAND);
    var preview = new Thumbs.LivePreview(stage, look.descriptor);
    if (preview.failed) return;
    preview.skyMode = 'stage';
    preview.applyTheme();
    preview.setPose(look.pose);
    preview.margin = 0.07;
    preview.markHome();
    stage.__preview = preview;
    stage.__look = look;
    stage.classList.add('live');
    if (Thumbs.rescan) Thumbs.rescan();
    stage.addEventListener('look', function (e) { describe(e.detail); });
    Thumbs.loadCatalog().then(function () { Thumbs.dressHero(stage, BRAND); });
    var inView = true;
    var held = false;
    watch(stage, function (v) { inView = v; });
    stage.addEventListener('pointerdown', function () { held = true; });
    window.addEventListener('pointerup', function () { later(function () { held = false; }, 1500); });
    setInterval(function () {
      if (inView && !held && !document.hidden && Thumbs.dressHero) Thumbs.dressHero(stage, BRAND);
    }, 5600);
  }
  if (stage && webglOK()) {
    var list = [];
    try { list = JSON.parse(stage.getAttribute('data-engine') || '[]'); } catch (e) { list = []; }
    var started = false;
    var go = function () {
      if (started || !list.length) return;
      started = true;
      loadScripts(list).then(mountCharacter).catch(function () {});
    };
    if (hasIO) {
      var io = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { io.disconnect(); go(); }
      }, { rootMargin: '600px 0px' });
      io.observe(stage);
    } else {
      window.addEventListener('load', go);
    }
  }

  /* ========================================================= the way in
     A real email address gets fireworks over the last island. */
  var finalForm = $('[data-cta-form]');
  if (finalForm) {
    var email = finalForm.querySelector('input[type="email"]');
    var lastFire = 0;
    var cheer = function () {
      var w = world(finalHost);
      var now = performance.now();
      if (!w || now - lastFire < 5000) return;
      lastFire = now;
      w.event('fireworks');
    };
    if (email) email.addEventListener('input', function () {
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.value.trim());
      var was = finalForm.classList.contains('valid');
      finalForm.classList.toggle('valid', ok);
      if (ok && !was) cheer();
    });
    finalForm.addEventListener('submit', function () {
      FAM.track('Lead', { content_name: 'landing_final_email' });
    });
  }
})();
