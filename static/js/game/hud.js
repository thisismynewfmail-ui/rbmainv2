/* The in-game HUD: health, ammo, hotbar, kill feed, chat, scoreboard,
   objective banner, vote panel, pause and settings menus. */
(function (global) {
  'use strict';

  function el(id) { return document.getElementById(id); }

  function HUD(client) {
    this.client = client;
    this.chatOpen = false;
    this.chatTeam = false;
    this.scoreboardOpen = false;
    this.voteOpen = false;
    this.endCardHold = false;
    this.killFeed = [];
    this.chatLines = [];
    this.toasts = [];
    this.bindMenus();
    this.buildKeybinds();
    this.syncSettings();
    this.initModern();
  }

  HUD.prototype.escape = function (text) {
    var div = document.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
  };

  // ------------------------------------------------------------- health/ammo
  HUD.prototype.setHealth = function (hp, hurt) {
    hp = Math.max(0, Math.round(hp));
    // past 100 is a Titan Tonic (the Admin Tools): a full gold bar and the
    // real number, rather than a bar ten thousand per cent long
    var titan = hp > 100;
    var fill = el('health-fill');
    if (fill) {
      fill.style.width = Math.min(100, hp) + '%';
      fill.classList.toggle('low', hp <= 30);
      fill.classList.toggle('titan', titan);
    }
    var text = el('health-text');
    if (text) text.textContent = titan ? hp.toLocaleString() : hp;
    // the modern bar's damage trail follows this (a custom property:
    // nothing in the classic sheet reads it)
    var trail = el('health-bar');
    if (trail) trail.style.setProperty('--m-hp', Math.min(100, hp));
    if (hurt) {
      // Re-trigger the CSS animation by taking the class off and forcing a
      // reflow before putting it back; without the reflow the browser sees
      // no change and the frame never flashes twice in a row.
      var bar = el('health-bar');
      if (bar) {
        bar.classList.remove('hit');
        void bar.offsetWidth;
        bar.classList.add('hit');
      }
    }
  };

  /* Paint the bar's frame in the player's own team colour.  Which team you
     are on is something you want in the corner of your eye, not something
     you should have to open the scoreboard for. */
  HUD.prototype.setTeam = function (team) {
    var wrap = el('health-wrap');
    if (!wrap) return;
    wrap.classList.remove('red', 'blue');
    if (team === 'red' || team === 'blue') wrap.classList.add(team);
  };

  HUD.prototype.setAmmo = function (mag, reserve, name, reloading) {
    var wrap = el('ammo');
    if (!wrap) return;
    wrap.classList.toggle('reloading', !!reloading);
    wrap.querySelector('.mag').textContent = (mag === null || mag === undefined)
      ? '--' : mag;
    wrap.querySelector('.res').textContent = (reserve === null || reserve === undefined)
      ? '' : '/ ' + reserve;
    wrap.querySelector('.wname').textContent = name || '';
    this.markAmmo(wrap, mag, name);
  };

  /* The Hollow Harvester's souls: three pips by the ammo counter that fill
     green as kills are banked and flare out when a swing spends them. */
  HUD.prototype.setSouls = function (n, max, spent) {
    var wrap = el('ammo');
    if (!wrap) return;
    var box = wrap.querySelector('.souls');
    if (!box) {
      box = document.createElement('div');
      box.className = 'souls';
      wrap.insertBefore(box, wrap.firstChild);
    }
    var html = '';
    for (var i = 0; i < (max || 3); i++) html += '<i class="' + (i < n ? 'on' : '') + '"></i>';
    box.innerHTML = html + '<span>' + (n ? n + ' soul' + (n === 1 ? '' : 's') : 'souls') + '</span>';
    box.classList.toggle('full', n >= (max || 3));
    box.style.display = '';
    if (spent) {
      box.classList.remove('reap'); void box.offsetWidth; box.classList.add('reap');
      this.toast('Reaped ' + spent + ' soul' + (spent === 1 ? '' : 's') + '!', 'good');
    }
  };

  HUD.prototype.hideSouls = function () {
    var box = document.querySelector('#ammo .souls');
    if (box) box.remove();
  };

  HUD.prototype.buildHotbar = function (hotbar, activeIndex) {
    var wrap = el('hotbar-hud');
    if (!wrap) return;
    wrap.innerHTML = '';
    for (var i = 0; i < 5; i++) {
      var item = hotbar[i];
      var slot = document.createElement('div');
      slot.className = 'slot' + (item ? '' : ' empty') + (i === activeIndex ? ' on' : '');
      slot.dataset.slot = i;
      slot.innerHTML = '<span class="k">' + (i + 1) + '</span>' +
        '<span class="n">' + (item ? this.escape(item.name) : '') + '</span>';
      if (item) {
        var canvas = document.createElement('canvas');
        canvas.width = 128; canvas.height = 128;
        slot.insertBefore(canvas, slot.querySelector('.n'));
        if (window.Thumbs) {
          if (item.data && item.data.admin && Thumbs.renderItemData) Thumbs.renderItemData(canvas, item);
          else Thumbs.renderItem(canvas, item.item_id, '');
        }
      }
      wrap.appendChild(slot);
    }
    // a world's kit of three things or fewer: its empty slots after the last
    // one are left out of the modern dock (.m-tail; nothing in classic)
    var filled = 0, last = -1;
    for (var j = 0; j < 5; j++) if (hotbar[j]) { filled++; last = j; }
    if (filled && filled <= 3) {
      for (var t = last + 1; t < wrap.children.length; t++) wrap.children[t].classList.add('m-tail');
    }
    this._mSlot = undefined;
    this.slotName(activeIndex);
  };

  /* The Admin Tools' badge over the hotbar: a reminder of the key while
     they are away, a gold banner while they are out. */
  HUD.prototype.setAdminKit = function (on, allowed) {
    var chip = el('admin-kit');
    if (!allowed) { if (chip) chip.remove(); return; }
    if (!chip) {
      chip = document.createElement('div');
      chip.id = 'admin-kit';
      var hud = el('hotbar-hud');
      (hud && hud.parentNode ? hud.parentNode : document.body).appendChild(chip);
    }
    chip.className = on ? 'on' : '';
    chip.innerHTML = on
      ? '<b>ADMIN TOOLS</b> <span>press <kbd>`</kbd> to put away</span>'
      : '<span>Admin tools: press <kbd>`</kbd></span>';
  };

  HUD.prototype.setSlot = function (index) {
    var wrap = el('hotbar-hud');
    if (!wrap) return;
    Array.prototype.forEach.call(wrap.children, function (slot, i) {
      slot.classList.toggle('on', i === index);
    });
    this.slotName(index);
  };

  // ---------------------------------------------------------------- killfeed
  HUD.prototype.addKill = function (data, myName) {
    var feed = el('killfeed');
    if (!feed) return;
    var mine = data.k === myName || data.v === myName;
    var line = document.createElement('div');
    line.className = 'kf' + (mine ? ' mine' : '');
    var killer = data.k
      ? '<span class="n-' + (data.kteam || 'red') + '">' + this.escape(data.k) + '</span>'
      : '<span class="w">the world</span>';
    var victim = '<span class="n-' + (data.vteam || 'blue') + '">' +
      this.escape(data.v) + '</span>';
    var weapon = '<span class="w">' + this.escape(data.w || '') + '</span>';
    line.innerHTML = killer + ' ' + weapon + (data.hs ? ' <span class="hs">&#9733;</span>' : '') +
      ' &rarr; ' + victim;
    feed.appendChild(line);
    while (feed.children.length > 6) feed.removeChild(feed.firstChild);
    if (data.k && data.k === myName && data.v !== myName) this.confirmKill(data);
    setTimeout(function () {
      line.style.transition = 'opacity .6s';
      line.style.opacity = '0';
      setTimeout(function () { line.remove(); }, 620);
    }, 7000);
  };

  // -------------------------------------------------------------------- chat
  HUD.prototype.addChat = function (entry) {
    var log = el('chat-log');
    if (!log) return;
    var line = document.createElement('div');
    var kind = entry.kind || 'all';
    line.className = 'chat-line ' + (kind === 'system' ? 'system' : (kind === 'team' ? 'team' : ''));
    if (kind === 'system') {
      line.innerHTML = this.escape(entry.m);
      // modern: the server's double hyphens set as dashes
      if (modernUI()) line.innerHTML = line.innerHTML.replace(/ -- /g, ' \u2014 ');
    } else {
      var teamClass = entry.team === 'red' ? 'red'
        : (entry.team === 'blue' ? 'blue' : 'plot');
      line.innerHTML = '<span class="name ' + teamClass + (entry.admin ? ' admin' : '') +
        '" data-username="' + this.escape(entry.from) + '" title="Double click to open profile">' +
        this.escape(entry.from) + '</span>' +
        (kind === 'team' ? ' <span style="opacity:.7">(team)</span>' : '') +
        ': ' + this.escape(entry.m);
    }
    log.appendChild(line);
    while (log.children.length > 12) log.removeChild(log.firstChild);
    this.chatLive();
    var self = this;
    setTimeout(function () {
      if (self.chatOpen || log.classList.contains('expanded')) return;
      line.classList.add('fading');
      setTimeout(function () {
        if (line.parentNode && !self.chatOpen) line.remove();
      }, 1100);
    }, 18000);
  };

  HUD.prototype.openChat = function (team) {
    this.chatOpen = true;
    this.chatTeam = !!team;
    var wrap = el('chat-input-wrap');
    var input = el('chat-input');
    var scope = el('chat-scope');
    if (scope) {
      scope.textContent = team ? 'TEAM' : 'ALL';
      scope.style.color = team ? '#9ade8f' : '#ffe08a';
      scope.setAttribute('data-scope', team ? 'team' : 'all');
    }
    if (wrap) wrap.classList.add('on');
    el('chat-log').classList.add('expanded');
    if (input) { input.value = ''; input.focus(); }
    this.freeMouse();
  };

  HUD.prototype.closeChat = function () {
    this.chatOpen = false;
    var wrap = el('chat-input-wrap');
    if (wrap) wrap.classList.remove('on');
    var input = el('chat-input');
    if (input) input.blur();
    el('chat-log').classList.remove('expanded');
    // typing is over, so the mouse comes straight back rather than leaving a
    // free cursor floating over a live round
    if (this.client && !this.client.paused && this.client.grabMouse) {
      this.client.grabMouse();
    }
  };

  /* Release the pointer through the client so it knows the unlock was the
     HUD's doing.  Going straight to document.exitPointerLock() here would
     look exactly like the player pressing Esc, and would pause the round. */
  HUD.prototype.freeMouse = function () {
    if (this.client && this.client.releaseMouse) this.client.releaseMouse();
    else if (document.pointerLockElement) document.exitPointerLock();
  };

  // -------------------------------------------------------------- scoreboard
  HUD.prototype.toggleScoreboard = function (open) {
    var wasOpen = this.scoreboardOpen;
    this.scoreboardOpen = open === undefined ? !this.scoreboardOpen : open;
    var board = el('scoreboard');
    if (board) board.classList.toggle('on', this.scoreboardOpen);
    // modern: the rows deal in when the board opens (not on Tab's repeats)
    if (board && this.scoreboardOpen && !wasOpen && modernUI()) {
      board.classList.add('m-enter');
      clearTimeout(this._boardEnter);
      this._boardEnter = setTimeout(function () { board.classList.remove('m-enter'); }, 700);
    }
    if (this.scoreboardOpen) this.renderScoreboard();
  };

  HUD.prototype.renderScoreboard = function (rows) {
    var board = el('sb-body');
    if (!board) return;
    rows = rows || this.client.state.scoreboard || [];
    var myId = this.client.myId;
    if (this.client.arena && this.client.arena.renderScoreboard(rows)) return;
    var tycoon = this.client.world.mode === 'endless';
    if (this.client.world.mode === 'survival') {
      // one team against the horde: who is up, and what they have done
      var head = document.querySelector('#scoreboard thead tr');
      if (head && !head.dataset.survival) {
        head.dataset.survival = '1';
        head.innerHTML = '<th>Player</th><th>Status</th><th>Kills</th><th>Specials</th>' +
          '<th>Revives</th><th>Score</th>';
      }
      setRows(board, rows.map(function (row) {
        var status = row.where === 'lobby' ? 'in the bunker' : (!row.alive ? 'dead'
          : (row.downed ? 'DOWN' : 'alive'));
        return '<tr class="' + (row.id === myId ? 'me' : '') + '">' +
          '<td class="who" data-username="' + row.name + '">' + row.name + '</td>' +
          '<td>' + status + '</td><td>' + row.kills + '</td><td>' + (row.specials || 0) +
          '</td><td>' + (row.revives || 0) + '</td><td>' + row.score + '</td></tr>';
      }).join(''));
      var heading = el('sb-title');
      if (heading) {
        heading.textContent = this.client.world.name + ' -- instance #' +
          (this.client.state.instance || '?') + ' (' + rows.length + ' players)';
        if (modernUI()) heading.textContent = heading.textContent.replace(/ -- /g, ' \u00b7 ');
      }
      return;
    }
    var html = rows.map(function (row) {
      var team = row.team === 'red' ? 'red' : (row.team === 'blue' ? 'blue' : '');
      return '<tr class="' + team + (row.id === myId ? ' me' : '') + '">' +
        '<td class="who" data-username="' + row.name + '">' + row.name + '</td>' +
        '<td>' + (row.team || '-') + '</td>' +
        '<td>' + row.kills + '</td><td>' + row.deaths + '</td>' +
        '<td>' + (tycoon ? row.coins : row.score) + '</td></tr>';
    }).join('');
    setRows(board, html);
    var title = el('sb-title');
    if (title) {
      title.textContent = this.client.world.name + ' -- instance #' +
        (this.client.state.instance || '?') + ' (' + rows.length + ' players)';
      if (modernUI()) title.textContent = title.textContent.replace(/ -- /g, ' \u00b7 ');
    }
  };

  // --------------------------------------------------------------- objective
  HUD.prototype.updateObjective = function (state) {
    if (!state) return;
    var mode = this.client.world.mode;
    var red = el('score-red'), blue = el('score-blue');
    var timer = el('obj-timer'), sub = el('obj-sub');
    var bar = el('cartbar');
    if (mode === 'survival' && this.client.survival) {
      if (bar) bar.style.display = 'none';
      this.client.survival.updateObjective(state);
      return;
    }
    if (this.client.arena) {
      this.client.arena.updateObjective(state);
      return;
    }
    if (mode === 'captures') {
      var captures = state.captures || { red: 0, blue: 0 };
      if (red) red.textContent = captures.red;
      if (blue) blue.textContent = captures.blue;
      // the target is the round's, not the world's: Blackout Relay's maps
      // each set their own
      var label = el('score-mode');
      if (label && state.target) label.textContent = 'First to ' + state.target + ' captures';
      var panel = el('objective');
      if (timer) {
        timer.textContent = state.sudden_death
          ? 'SUDDEN DEATH ' + formatTime(state.time_left || 0)
          : (state.overtime ? 'OVERTIME' : formatTime(state.time_left || 0));
      }
      if (panel) {
        panel.classList.toggle('urgent',
                               !!(state.overtime || state.sudden_death));
      }
      if (sub) {
        var flags = state.flags || {};
        var line = (state.sudden_death ? 'next capture wins'
                    : 'first to ' + (state.target || 3) + ' captures') +
          ' &bull; ' + flagLabel('RED', flags.red) +
          ' &bull; ' + flagLabel('BLU', flags.blue);
        // Worlds that move your spawn when your flag is out say so here --
        // where you are about to come back is worth more than a chat line
        // you have already scrolled past.
        var lockdown = state.lockdown;
        if (lockdown && lockdown[this.client.myTeam]) {
          line += ' &bull; <b style="color:#ffd95e">FALL BACK TO THE OUTPOSTS</b>';
        } else if (lockdown && lockdown[this.client.myTeam === 'red' ? 'blue' : 'red']) {
          line += ' &bull; <b style="color:#9ade8f">they are pinned back</b>';
        }
        sub.innerHTML = line;
        // modern: the flags as chips; the target is already in the label
        if (modernUI()) sub.innerHTML = flagChips(flags, state, lockdown, this.client.myTeam);
      }
      if (bar) bar.style.display = 'none';
    } else if (mode === 'payload') {
      var wins = state.round_wins || { red: 0, blue: 0 };
      if (red) red.textContent = wins.red;
      if (blue) blue.textContent = wins.blue;
      if (timer) {
        timer.textContent = state.setup_left
          ? 'SETUP ' + formatTime(state.setup_left)
          : formatTime(state.time_left || 0);
      }
      if (sub) {
        var cart = state.cart || {};
        sub.innerHTML = (state.attackers || 'blue').toUpperCase() + ' attacking &bull; ' +
          Math.round((cart.progress || 0) * 100) + '% &bull; ' +
          (cart.blocked ? '<b style="color:#ff7a6e">BLOCKED</b>'
            : (cart.pushers ? cart.pushers + ' pushing' : 'cart idle'));
      }
      if (bar) {
        bar.style.display = 'block';
        var progress = (state.cart && state.cart.progress) || 0;
        bar.querySelector('.fill').style.width = (progress * 100) + '%';
        bar.querySelector('.cart').style.left = (progress * 100) + '%';
        if (!bar.dataset.built) {
          (state.checkpoints || []).forEach(function (fraction) {
            var mark = document.createElement('div');
            mark.className = 'cp';
            mark.style.left = (fraction * 100) + '%';
            bar.appendChild(mark);
          });
          bar.dataset.built = '1';
        }
      }
    } else {
      var plots = state.plots || [];
      var mine = null;
      plots.forEach(function (plot) {
        if (plot.index === this.client.myPlot) mine = plot;
      }, this);
      if (red) red.textContent = '';
      if (blue) blue.textContent = '';
      var mode2 = el('score-mode');
      if (mode2) {
        mode2.textContent = mine
          ? mine.name + (modernUI() ? ' · ' : ' -- ') + mine.built + '/' + mine.total + ' built'
          : 'Claim a plot to begin';
        mode2.style.fontSize = '15px';
      }
      if (timer) {
        timer.textContent = mine ? Math.round(mine.income) + ' Noogets/sec' : '';
      }
      if (sub) {
        sub.textContent = plots.filter(function (p) { return p.owner; }).length +
          ' of ' + plots.length + ' plots claimed';
      }
      if (bar) bar.style.display = 'none';
    }
    this.markScores(red, blue);
  };

  /* The modern objective's flag line: each team's flag and where it is,
     then the round's own news (sudden death, the outposts lockdown). */
  function flagChips(flags, state, lockdown, myTeam) {
    function chip(team, flag) {
      var where = !flag || flag.state === 'home' ? 'home' : (flag.state === 'carried' ? 'taken' : 'dropped');
      return '<span class="m-flag is-' + team + ' is-' + where + '"><i></i>' +
        (team === 'red' ? 'Red' : 'Blue') + ' flag <b>' + where + '</b></span>';
    }
    var html = '<span class="m-flags">' + chip('red', flags.red) + chip('blue', flags.blue);
    if (state.sudden_death) html += '<span class="m-flag-alert">Next capture wins</span>';
    if (lockdown && lockdown[myTeam]) {
      html += '<span class="m-flag-alert">Fall back to the outposts</span>';
    } else if (lockdown && lockdown[myTeam === 'red' ? 'blue' : 'red']) {
      html += '<span class="m-flag-good">They are pinned back</span>';
    }
    return html + '</span>';
  }

  function flagLabel(name, flag) {
    if (!flag) return name;
    if (flag.state === 'home') return name + ' flag: home';
    if (flag.state === 'carried') return name + ' flag: <b>TAKEN</b>';
    return name + ' flag: dropped';
  }

  function formatTime(seconds) {
    seconds = Math.max(0, Math.floor(seconds));
    var m = Math.floor(seconds / 60), s = seconds % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  HUD.prototype.formatTime = formatTime;

  // -------------------------------------------------------------------- vote
  /* The shuffle vote lives inside the end-of-round card.  That card is a
     modal overlay, so the mouse is already free and the Yes/No buttons are
     actually clickable -- which they were not while the panel floated over a
     pointer-locked game. */
  HUD.prototype.updateVote = function (data) {
    var panel = el('vote');
    if (!panel) return;
    if (!data.open) {
      panel.classList.remove('on');
      this.voteOpen = false;
      if (data.result !== undefined) {
        this.toast(data.result ? 'Teams shuffled!' : 'Teams stay as they are.',
                   data.result ? 'good' : '');
        var note = el('vote-result');
        if (note) {
          note.textContent = data.result
            ? 'Teams shuffled for the next round.'
            : mText('Not enough votes -- teams stay as they are.');
          note.classList.remove('hidden');
        }
      }
      this.syncEndCard();
      return;
    }
    this.voteOpen = true;
    panel.classList.add('on');
    var note = el('vote-result');
    if (note) note.classList.add('hidden');
    el('vote-yes').textContent = data.yes;
    el('vote-need').textContent = data.needed;
    el('vote-bar').style.width =
      Math.min(100, (data.yes / Math.max(1, data.needed)) * 100) + '%';
    el('vote-timer').textContent = Math.ceil(data.ends_in || 0);
    this.syncEndCard();
  };

  /* The card stays up (and the screen stays locked) for as long as either the
     result or an open vote needs to be on screen. */
  HUD.prototype.syncEndCard = function () {
    var wantCard = this.voteOpen || this.endCardHold;
    this.show('endcard', !!wantCard);
    if (wantCard && this.client && !this.client.paused) {
      this.freeMouse();
    } else if (!wantCard && this.client && !this.client.paused &&
               !this.chatOpen && this.client.grabMouse) {
      this.client.grabMouse();
    }
  };

  // ------------------------------------------------------------------ toasts
  HUD.prototype.toast = function (text, kind, big) {
    // modern: only a round announcement takes the centre; the rest go to
    // the lane over the hotbar (modernToast, below)
    if (modernUI()) return this.modernToast(text, kind, big);
    var wrap = el('toast-wrap');
    if (!wrap) return;
    var node = document.createElement('div');
    node.className = 'toast ' + (kind || '') + (big ? ' big' : '');
    node.innerHTML = text;
    wrap.appendChild(node);
    setTimeout(function () {
      node.style.transition = 'opacity .5s, transform .5s';
      node.style.opacity = '0';
      node.style.transform = 'translateY(-8px)';
      setTimeout(function () { node.remove(); }, 520);
    }, big ? 4200 : 2600);
  };

  /* A badge earned in the middle of play: a medal drops in at the top of
     the screen with the tier's metal and the badge's emblem, holds for a
     few seconds and lifts away.  Several queue rather than stack. */
  var TIER_METAL = { bronze: '#b8743a', silver: '#c9d2da', gold: '#f0bd45',
                     platinum: '#f1eef8', diamond: '#8fe6ff', mythic: '#2c1440' };
  var FAMILY_FACE = { cog: '#173a66', shield: '#3a140c', star: '#2b1450', moon: '#1a0d26' };
  HUD.prototype.badgeToast = function (msg) {
    var self = this;
    this._badgeQueue = this._badgeQueue || [];
    this._badgeQueue.push(msg);
    if (this._badgeBusy) return;
    (function next() {
      var item = self._badgeQueue.shift();
      if (!item) { self._badgeBusy = false; return; }
      self._badgeBusy = true;
      var node = document.createElement('div');
      node.className = 'hud-badge tier-' + (item.tier || 'bronze') + (item.first ? ' first' : '');
      node.innerHTML = '<canvas width="128" height="128"></canvas><div>' +
        '<small>' + (item.first ? 'Badge earned!' : 'Badge levelled up!') + '</small>' +
        '<b>' + escapeHtml(item.name || '') + '</b>' +
        '<span>' + escapeHtml((item.tier_label || '') + ' \u2022 ' + (item.rank || '')) + '</span></div>';
      document.body.appendChild(node);
      drawMedal(node.querySelector('canvas'), item);
      requestAnimationFrame(function () { node.classList.add('in'); });
      setTimeout(function () {
        node.classList.remove('in');
        node.classList.add('out');
        setTimeout(function () { node.remove(); next(); }, 450);
      }, 4200);
    })();
  };

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
  }

  function drawMedal(canvas, info) {
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var w = canvas.width, h = canvas.height, r = w / 2 - 3;
    var metal = TIER_METAL[info.tier] || info.color || '#f0bd45';
    var g = ctx.createRadialGradient(w * 0.38, h * 0.32, r * 0.1, w / 2, h / 2, r);
    g.addColorStop(0, '#ffffff'); g.addColorStop(0.35, metal); g.addColorStop(1, 'rgba(0,0,0,0.6)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(w / 2, h / 2, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = FAMILY_FACE[info.family] || '#173a66';
    ctx.beginPath(); ctx.arc(w / 2, h / 2, r * 0.74, 0, Math.PI * 2); ctx.fill();
    if (window.Textures && Textures.paintEmblem && info.emblem) {
      var s = r * 1.2;
      Textures.paintEmblem(ctx, info.emblem, w / 2 - s / 2, h / 2 - s / 2, s);
    }
  }

  HUD.prototype.flashDamage = function () {
    var flash = el('damage-flash');
    if (!flash) return;
    flash.classList.add('on');
    setTimeout(function () { flash.classList.remove('on'); }, 60);
  };

  HUD.prototype.hurtArrow = function (angle) {
    var wrap = el('hurt-arrows');
    if (!wrap) return;
    var node = document.createElement('div');
    node.className = 'hurt-arrow';
    node.style.transform = 'rotate(' + angle + 'rad)';
    node.innerHTML = '<i></i>';
    wrap.appendChild(node);
    setTimeout(function () { node.remove(); }, 1300);
  };

  HUD.prototype.hitmarker = function () {
    var marker = el('hitmarker');
    if (!marker) return;
    marker.classList.add('show');
    clearTimeout(this._hitTimer);
    this._hitTimer = setTimeout(function () { marker.classList.remove('show'); }, 140);
  };

  HUD.prototype.setRespawn = function (seconds, by) {
    var wrap = el('respawn');
    if (!wrap) return;
    if (seconds === null) { wrap.classList.remove('on'); return; }
    wrap.classList.add('on');
    var count = Math.max(0, Math.ceil(seconds));
    var countNode = el('respawn-count');
    if (!modernUI()) countNode.textContent = count;
    else if (countNode.textContent !== String(count)) {
      // modern: the ring sweeps and the number ticks once a second
      countNode.textContent = count;
      retrigger(countNode, 'm-tick');
    }
    var reason = el('respawn-by');
    if (reason) {
      var wave = this.client.state && this.client.state.wave;
      var killer = modernUI() ? '<b>' + this.escape(by) + '</b>' : this.escape(by);
      reason.innerHTML = (by ? 'Killed by ' + killer : '') +
        (wave ? '<br><span style="opacity:.7">next deploy wave</span>' : '');
    }
  };

  HUD.prototype.setPrompt = function (text) {
    var node = el('prompt');
    if (!node) return;
    if (!text) { node.classList.remove('on'); return; }
    node.classList.add('on');
    node._mRaw = text;
    if (modernUI()) {
      // the same text every frame is left alone (its entrance plays once),
      // and the key it names sits on a key cap
      if (node._mShown === text) return;
      node._mShown = text;
      node.innerHTML = keyCaps(mText(text));
      return;
    }
    node._mShown = null;
    node.innerHTML = text;
  };

  HUD.prototype.setCoins = function (value) {
    var wrap = el('coins');
    if (!wrap) return;
    wrap.classList.add('on');
    el('coin-amount').textContent = Math.floor(value).toLocaleString();
  };

  // ------------------------------------------------------------------ menus
  HUD.prototype.bindMenus = function () {
    var self = this;
    var client = this.client;
    function show(id, on) {
      var node = el(id);
      if (node) node.classList.toggle('on', on);
    }
    this.show = show;

    el('btn-resume').addEventListener('click', function () { client.setPaused(false); });
    el('btn-settings').addEventListener('click', function () {
      show('pause', false); show('settings', true);
    });
    el('btn-settings-close').addEventListener('click', function () {
      show('settings', false); show('pause', true);
    });
    el('btn-help').addEventListener('click', function () {
      show('pause', false); show('helpbox', true);
      self.bindNote('');
      self.buildKeybinds();
      self.syncSettings();
    });
    el('btn-help-close').addEventListener('click', function () {
      self.cancelBind();
      show('helpbox', false); show('pause', true);
    });
    el('helpbox').addEventListener('click', function (event) {
      if (event.target === el('helpbox')) {
        self.cancelBind();
        show('helpbox', false); show('pause', true);
      }
    });
    el('btn-binds-default').addEventListener('click', function () {
      self.cancelBind();
      Settings.resetBinds();
      self.bindNote('');
      self.buildKeybinds();
    });
    el('btn-thirdperson').addEventListener('click', function () {
      client.toggleCamera();
      client.setPaused(false);
    });
    el('btn-quit').addEventListener('click', function () {
      client.quit();
    });
    el('btn-defaults').addEventListener('click', function () {
      // display and audio only: somebody straightening out their render scale
      // should not lose the bindings they spent ten minutes on
      ['renderScale', 'viewDistance', 'particles', 'showNames', 'showPets', 'showFps', 'volume']
        .forEach(function (key) { Settings[key] = Settings.DEFAULTS[key]; });
      Settings.save({ account: false });
      self.syncSettings();
      client.applySettings();
      if (self.markLite) self.markLite();
      if (self.markFps) self.markFps();
    });

    /* The account only ever hears about a change once it has settled, so the
       badge in the header is the honest answer to "did that stick?". */
    Settings.onSync = function (state) {
      var node = el('controls-sync');
      if (!node) return;
      node.classList.remove('warn');
      if (state === 'saving') { node.textContent = 'Saving...'; return; }
      if (state === 'saved') {
        node.textContent = 'Saved to ' + ((window.BH && BH.user && BH.user.name) || 'your account');
        return;
      }
      node.classList.add('warn');
      node.textContent = state === 'offline'
        ? 'Offline -- kept on this machine'
        : 'Could not reach your account';
    };

    bindRange('set-sens', 'val-sens', 'sensitivity', function (v) { return v.toFixed(2); });
    bindRange('set-fov', 'val-fov', 'fov', function (v) { return Math.round(v) + '&deg;'; });
    bindRange('set-scale', 'val-scale', 'renderScale', function (v) { return Math.round(v * 100) + '%'; });
    bindRange('set-far', 'val-far', 'viewDistance', function (v) { return Math.round(v); });
    bindRange('set-vol', 'val-vol', 'volume', function (v) { return Math.round(v * 100) + '%'; });
    bindCheck('set-invert', 'invertY');
    bindCheck('set-raw', 'rawMouse');
    bindCheck('set-particles', 'particles');
    bindCheck('set-names', 'showNames');
    bindCheck('set-pets', 'showPets');

    // Aim settings ride up to the account; the display and audio ones are
    // this machine's business and stay out of the network entirely.
    function saveFor(key) {
      Settings.save({ account: Settings.ACCOUNT_KEYS.indexOf(key) >= 0 });
    }
    function bindRange(inputId, labelId, key, format) {
      var input = el(inputId);
      if (!input) return;
      input.addEventListener('input', function () {
        Settings[key] = parseFloat(input.value);
        var label = el(labelId);
        if (label) label.innerHTML = format(Settings[key]);
        saveFor(key);
        client.applySettings();
      });
    }
    function bindCheck(inputId, key) {
      var input = el(inputId);
      if (!input) return;
      input.addEventListener('change', function () {
        Settings[key] = input.checked;
        saveFor(key);
        client.applySettings();
      });
    }

    el('vote-yes-btn').addEventListener('click', function () {
      client.net.send({ t: 'vote', v: true });
    });
    el('vote-no-btn').addEventListener('click', function () {
      client.net.send({ t: 'vote', v: false });
    });

    // double click a name (chat or scoreboard) opens that profile
    document.addEventListener('dblclick', function (event) {
      var node = event.target.closest('[data-username]');
      if (!node) return;
      var name = node.dataset.username;
      if (!name) return;
      window.open('/profile/' + encodeURIComponent(name), '_blank');
    });
  };

  HUD.prototype.syncSettings = function () {
    setValue('set-sens', Settings.sensitivity, 'val-sens', Settings.sensitivity.toFixed(2));
    setValue('set-fov', Settings.fov, 'val-fov', Math.round(Settings.fov) + '&deg;');
    setValue('set-scale', Settings.renderScale, 'val-scale',
             Math.round(Settings.renderScale * 100) + '%');
    setValue('set-far', Settings.viewDistance, 'val-far', Math.round(Settings.viewDistance));
    setValue('set-vol', Settings.volume, 'val-vol', Math.round(Settings.volume * 100) + '%');
    check('set-invert', Settings.invertY);
    check('set-raw', Settings.rawMouse !== false);
    check('set-particles', Settings.particles);
    check('set-names', Settings.showNames);
    check('set-pets', Settings.showPets);
    check('set-fps', Settings.showFps);
    check('set-modern', modernUI());
    fillRanges();

    function setValue(id, value, labelId, label) {
      var input = el(id);
      if (input) input.value = value;
      var node = el(labelId);
      if (node) node.innerHTML = label;
    }
    function check(id, value) {
      var input = el(id);
      if (input) input.checked = !!value;
    }
  };

  HUD.prototype.buildKeybinds = function () {
    var wrap = el('keybinds');
    if (!wrap) return;
    var self = this;
    this.bindButtons = {};
    wrap.innerHTML = '';
    Object.keys(Settings.BIND_LABELS).forEach(function (action) {
      // modern: a quiet heading over each group of keys
      if (modernUI() && BIND_GROUPS[action]) {
        var heading = document.createElement('div');
        heading.className = 'm-bindgroup m-only';
        heading.textContent = BIND_GROUPS[action];
        wrap.appendChild(heading);
      }
      var row = document.createElement('div');
      row.className = 'keyrow';
      row.innerHTML = '<span>' + self.escape(Settings.BIND_LABELS[action]) + '</span>';
      var button = document.createElement('button');
      button.type = 'button';
      button.textContent = Settings.keyLabel(Settings.binds[action]);
      button.classList.toggle('unbound', !Settings.binds[action]);
      button.addEventListener('click', function () {
        // only one row can be listening, so starting a second one drops the
        // first back to whatever it was showing
        self.cancelBind();
        button.classList.add('binding');
        button.textContent = 'press a key';
        self.awaitingBind = { action: action, button: button };
      });
      self.bindButtons[action] = button;
      row.appendChild(button);
      wrap.appendChild(row);
    });
    this.paintKeyHints();
  };

  /* Repaint one row from whatever Settings now holds. */
  HUD.prototype.paintBind = function (action) {
    var button = this.bindButtons && this.bindButtons[action];
    if (!button) return;
    button.classList.remove('binding');
    button.textContent = Settings.keyLabel(Settings.binds[action]);
    button.classList.toggle('unbound', !Settings.binds[action]);
    this.paintKeyHints();
  };

  /* Stop listening without changing anything -- used when the player leaves
     the screen, or clicks a different row, mid-rebind. */
  HUD.prototype.cancelBind = function () {
    var pending = this.awaitingBind;
    if (!pending) return;
    this.awaitingBind = null;
    this.paintBind(pending.action);
  };

  /* Take the key that was just pressed for the row that is listening. */
  HUD.prototype.captureBind = function (code) {
    var pending = this.awaitingBind;
    if (!pending) return;
    this.awaitingBind = null;
    if (code === 'Escape') {           // the universal "never mind"
      this.paintBind(pending.action);
      return;
    }
    var freed = Settings.bind(pending.action, code);
    this.paintBind(pending.action);
    freed.forEach(this.paintBind, this);
    // Not a toast: toasts render under the pause overlay, so a note taking a
    // key off something else would be delivered to a covered part of the
    // screen.  It goes inline, where the player is already looking.
    this.bindNote(freed.length
      ? Settings.keyLabel(code) + ' was ' + Settings.BIND_LABELS[freed[0]] +
        ', which is now unbound.'
      : '');
  };

  HUD.prototype.bindNote = function (text) {
    var node = el('bind-note');
    if (!node) return;
    node.textContent = text || '';
    node.classList.toggle('hidden', !text);
  };

  HUD.prototype.setLoading = function (percent, message) {
    var bar = el('load-bar');
    if (bar) bar.style.width = Math.max(4, Math.min(100, percent)) + '%';
    var msg = el('load-msg');
    if (msg && message) msg.textContent = mText(message);
    if (percent >= 100) {
      setTimeout(function () {
        var loading = el('loading');
        if (loading) loading.classList.add('hide');
      }, 260);
    }
  };

  HUD.prototype.showEndCard = function (data) {
    var body = el('end-body');
    var title = el('end-title');
    if (!body || !title) return;
    var winner = data.winner ? data.winner.toUpperCase() : 'NOBODY';
    title.textContent = data.match_over === false ? 'Round over' : 'Match over';
    var colour = data.winner === 'red' ? '#b8383b'
      : (data.winner === 'blue' ? '#2f6f9f' : '#6f8095');
    body.innerHTML = '<h2 style="font-size:26px;color:' + colour + '">' + winner +
      ' WINS</h2><p>' + this.escape(data.reason || '') + '</p>' +
      '<div style="max-height:220px;overflow:auto"><table style="width:100%;font-size:12px">' +
      (data.scores || []).slice(0, 12).map(function (row) {
        return '<tr><td style="text-align:left">' + row.name + '</td><td>' +
          row.kills + ' / ' + row.deaths + '</td><td style="text-align:right">' +
          row.score + '</td></tr>';
      }).join('') + '</table></div>';
    this.markEndCard(body, data);
    this.endCardHold = true;
    this.syncEndCard();
    var self = this;
    clearTimeout(this._endTimer);
    this._endTimer = setTimeout(function () {
      self.endCardHold = false;
      self.syncEndCard();
    }, 9000);
  };

  HUD.prototype.hideEndCard = function () {
    clearTimeout(this._endTimer);
    this.endCardHold = false;
    this.voteOpen = false;
    this.syncEndCard();
  };

  /* Shown when the mouse is free but the round is still running -- alt-tab,
     the Windows key, a click on another monitor. */
  HUD.prototype.showFocusHint = function (on) {
    var node = el('focus-hint');
    if (node) node.classList.toggle('on', !!on);
  };

  HUD.prototype.setScope = function (on, zoom) {
    var node = el('scope');
    if (node) node.classList.toggle('on', !!on);
    var crosshair = el('crosshair');
    if (crosshair) crosshair.classList.toggle('hidden', !!on);
    var badge = el('zoom-badge');
    if (badge) {
      badge.textContent = on ? (zoom || 1).toFixed(1) + 'x' : '';
      badge.classList.toggle('hidden', !on);
    }
  };

  /* ---- hud: the modern HUD's hooks (static/css/modern/game.css) ----------
     The modern sheet reads a handful of things the classic one never looks
     at: data attributes, m- classes, custom properties and a few modern-only
     elements (.m-only).  Writing those is harmless in the classic look; the
     rest of this runs only while <html data-ui="modern">, and the look can be
     switched in the middle of a round -- the Interface switch in Display &
     audio calls BHUI.set, and bh:uichange settles the HUD into the new one. */
  function modernUI() {
    return document.documentElement.getAttribute('data-ui') === 'modern';
  }

  function motionOK() {
    try {
      return !(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) { return true; }
  }

  // play a CSS entrance again: off, a reflow, back on
  function retrigger(node, cls) {
    if (!node) return;
    node.classList.remove(cls);
    void node.offsetWidth;
    node.classList.add(cls);
  }

  // the board's rows: rewritten on every state message in classic; modern
  // leaves identical rows alone so their entrance is not cut short
  function setRows(node, html) {
    if (modernUI() && node._mHtml === html) return;
    node._mHtml = html;
    node.innerHTML = html;
  }

  var BIND_GROUPS = { forward: 'Moving', reload: 'Actions', chat: 'Talking and info', slot1: 'Hotbar' };

  /* A key named in a prompt (or a toast) goes on a key cap, however the
     script wrote it: in bold (<b>E</b>), in words ("press E", "hold E") or
     with its job after a colon ("R: turn").  E is the interact action and R
     the reload one (an event world's own R -- turn, toss -- rides on it), so
     those show whatever the player has bound them to. */
  function keyCaps(text) {
    var binds = Settings.binds || {};
    function cap(key) {
      var label = key;
      if (key === 'E' && binds.interact && binds.interact !== 'KeyE') label = Settings.keyLabel(binds.interact);
      else if (key === 'R' && binds.reload && binds.reload !== 'KeyR') label = Settings.keyLabel(binds.reload);
      return '<b class="m-key">' + label + '</b>';
    }
    return String(text)
      .replace(/<b>MASH ([A-Z])<\/b>/g, '<b>MASH</b> <b>$1</b>')
      .replace(/<b>(E|F|R|G|Y|U|Q|Tab|Space|Enter|Esc)<\/b>/g, function (all, key) { return cap(key); })
      .replace(/\b([Pp]ress|[Hh]old|[Mm]ash) ([A-Z]|Space|Tab|Enter|Esc)\b(?![\w'])/g, function (all, verb, key) {
        return verb + ' ' + cap(key);
      })
      .replace(/(^|[\s(>·•])([A-Z]): (?=[a-z])/g, function (all, before, key) {
        return before + cap(key) + ' ';
      });
  }

  /* Modern copy: the double hyphens the server and the scripts write set as
     a dash in a sentence, or as a middle dot in a label.  Classic keeps its
     text as it always was. */
  function mText(text, label) {
    if (text == null || !modernUI()) return text;
    return String(text).replace(/\s+--\s+/g, label ? ' · ' : ' — ');
  }
  HUD.prototype.mText = mText;

  /* Animate a container's children from where they were to where they are
     after `mutate` (a toast arriving or leaving shifts the others): each
     child that moved slides the difference instead of jumping. */
  function flip(wrap, mutate) {
    var kids = motionOK() && wrap.animate ? Array.prototype.slice.call(wrap.children) : null;
    var before = kids ? kids.map(function (n) { return n.getBoundingClientRect().top; }) : null;
    mutate();
    if (!kids) return;
    kids.forEach(function (n, i) {
      if (!n.parentNode || n.classList.contains('m-out')) return;
      var dy = before[i] - n.getBoundingClientRect().top;
      if (Math.abs(dy) < 1) return;
      n.animate([{ transform: 'translateY(' + dy + 'px)' }, { transform: 'none' }],
                { duration: 320, easing: 'cubic-bezier(.16, 1, .3, 1)' });
    });
  }

  /* The modern toasts.  A big one is a round announcement and has the
     centre (#toast-wrap, high over the crosshair); everything else -- the
     economy, the camera, a flag, a teammate down, a pickup -- goes to a lane
     over the hotbar, out of the aim.  Each holds at most two: a third folds
     one of the older ones away (the least pressing, then the oldest).  The
     same line again is the one on screen held longer, not a second copy. */
  var TOAST_KEEP = 2;
  HUD.prototype.modernToast = function (text, kind, big) {
    var wrap = big ? el('toast-wrap') : this.toastLane();
    if (!wrap) return null;
    var html = keyCaps(mText(text));
    var cls = 'toast ' + (kind || '') + (big ? ' big' : '');
    var live = wrap.querySelectorAll('.toast:not(.m-out)');
    for (var i = 0; i < live.length; i++) {
      if (live[i]._mHtml === html && live[i]._mCls === cls) {
        retrigger(live[i], 'm-again');
        this.holdToast(live[i], big);
        return live[i];
      }
    }
    var node = document.createElement('div');
    node.className = cls;
    node.innerHTML = html;
    node._mHtml = html;
    node._mCls = cls;
    var self = this;
    flip(wrap, function () {
      wrap.appendChild(node);
      // over the limit: the newest always shows; of the ones before it the
      // least pressing folds first (a plain note before good news, good news
      // before bad -- a stolen flag outlasts "+25 Noogets"), oldest first
      var older = Array.prototype.filter.call(wrap.querySelectorAll('.toast:not(.m-out)'),
                                              function (n) { return n !== node; });
      while (older.length > TOAST_KEEP - 1) {
        var pick = 0;
        for (var j = 1; j < older.length; j++) if (toastRank(older[j]) < toastRank(older[pick])) pick = j;
        self.dropToast(older.splice(pick, 1)[0]);
      }
    });
    this.holdToast(node, big);
    return node;
  };
  function toastRank(node) {
    return node.classList.contains('bad') ? 3 : (node.classList.contains('good') ? 2 : 1);
  }
  HUD.prototype.holdToast = function (node, big) {
    var self = this;
    clearTimeout(node._mTimer);
    node._mTimer = setTimeout(function () { self.dropToast(node); }, big ? 4200 : 2600);
  };
  // fold a toast away; the ones under it in the centre slide up into place
  HUD.prototype.dropToast = function (node) {
    if (!node || node.classList.contains('m-out')) return;
    clearTimeout(node._mTimer);
    node.classList.add('m-out');
    setTimeout(function () {
      var wrap = node.parentNode;
      if (!wrap) return;
      flip(wrap, function () { node.remove(); });
    }, motionOK() ? 300 : 0);
  };
  HUD.prototype.toastLane = function () {
    var lane = el('m-toast-lane');
    if (lane) return lane;
    var host = document.querySelector('#game-root .hud');
    if (!host) return el('toast-wrap');
    lane = document.createElement('div');
    lane.id = 'm-toast-lane';
    lane.className = 'm-only';
    lane.setAttribute('role', 'status');
    host.appendChild(lane);
    return lane;
  };

  // a slider's track filled to its value (the modern sheet's --m-fill)
  function fillRanges() {
    var ranges = document.querySelectorAll('.menu input[type=range]');
    for (var i = 0; i < ranges.length; i++) fillRange(ranges[i]);
  }
  function fillRange(input) {
    var min = parseFloat(input.min), max = parseFloat(input.max), value = parseFloat(input.value);
    if (isNaN(min)) min = 0;
    if (isNaN(max) || max === min) max = min + 1;
    if (isNaN(value)) value = min;
    var pct = Math.max(0, Math.min(1, (value - min) / (max - min))) * 100;
    input.style.setProperty('--m-fill', pct.toFixed(1) + '%');
  }

  /* The ammo card: whether there is a count at all, and how low it is
     against the fullest this weapon's magazine has been seen. */
  HUD.prototype.markAmmo = function (wrap, mag, name) {
    var none = (mag === null || mag === undefined);
    // modern: a world's own kit counts nothing with its stock 99 (a taunt, a
    // decoy, a sniffer, the prop popper) -- it shows its name alone -- and
    // no kit item has a reserve to show as "/ 0"
    if (!none && modernUI() && this.client && this.client.weaponStats) {
      var stats = this.client.weaponStats() || {};
      if (stats.custom) {
        if (stats.held_item || !(stats.mag < 99)) none = true;
        if (!stats.reserve) wrap.querySelector('.res').textContent = '';
      }
    }
    wrap.setAttribute('data-mag', none ? 'none' : (mag === '∞' ? 'inf' : 'n'));
    var low = '';
    if (typeof mag === 'number') {
      var key = name || '';
      this._magMax = this._magMax || {};
      if (!this._magMax[key] || mag > this._magMax[key]) this._magMax[key] = mag;
      var max = this._magMax[key];
      if (mag === 0) low = 'out';
      else if (max >= 4 && mag <= Math.ceil(max * 0.25)) low = 'low';
      // a round left the magazine: the number kicks (modern, motion allowed)
      if (this._lastMag !== undefined && this._lastMagName === key && mag < this._lastMag &&
          modernUI() && motionOK()) {
        var number = wrap.querySelector('.mag');
        if (number && number.animate) {
          number.animate([{ transform: 'translateY(-3px) scale(1.06)' }, { transform: 'none' }],
                         { duration: 160, easing: 'cubic-bezier(.16, 1, .3, 1)' });
        }
      }
      this._lastMag = mag;
      this._lastMagName = key;
    } else {
      this._lastMag = undefined;
    }
    if (low) wrap.setAttribute('data-low', low);
    else wrap.removeAttribute('data-low');
    var nameNode = wrap.querySelector('.wname');
    if (nameNode && Settings.binds && Settings.binds.reload) {
      nameNode.setAttribute('data-reload', Settings.keyLabel(Settings.binds.reload));
    }
  };

  /* The item just drawn, named in full over the dock for a moment (modern;
     only when the slot actually changes -- every shot repeats setSlot). */
  HUD.prototype.slotName = function (index) {
    if (index === this._mSlot) return;
    this._mSlot = index;
    var old = el('m-slot-name');
    if (old) old.remove();
    clearTimeout(this._slotNameTimer);
    if (!modernUI() || index === undefined || index < 0) return;
    var wrap = el('hotbar-hud');
    var slot = wrap && wrap.children[index];
    var label = slot && slot.querySelector('.n');
    var name = label && label.textContent;
    if (!name || !wrap.parentNode) return;
    var host = wrap.parentNode;
    var hostBox = host.getBoundingClientRect(), dock = wrap.getBoundingClientRect(), box = slot.getBoundingClientRect();
    var tag = document.createElement('div');
    tag.id = 'm-slot-name';
    tag.className = 'm-only';
    tag.textContent = name;
    tag.style.left = Math.round(box.left - hostBox.left + box.width / 2) + 'px';
    tag.style.bottom = Math.round(hostBox.bottom - dock.top + 16) + 'px';
    host.appendChild(tag);
    this._slotNameTimer = setTimeout(function () { if (tag.parentNode) tag.remove(); }, 2700);
  };

  // #chat-wrap.m-live while the room is talking (a hook only: the modern
  // chat has no panel any more -- its lines are type over the world)
  HUD.prototype.chatLive = function () {
    var wrap = el('chat-wrap');
    if (!wrap) return;
    wrap.classList.add('m-live');
    clearTimeout(this._chatLive);
    // it ends when the lines go (each fades eighteen seconds on)
    this._chatLive = setTimeout(function () { wrap.classList.remove('m-live'); }, 17200);
  };

  // a team's score changed: its tile bumps and flares (modern)
  HUD.prototype.markScores = function (red, blue) {
    var self = this;
    [red, blue].forEach(function (node) {
      if (!node) return;
      var text = node.textContent;
      var key = node.id;
      self._scores = self._scores || {};
      var was = self._scores[key];
      self._scores[key] = text;
      if (was !== undefined && was !== '' && text !== '' && was !== text && modernUI()) {
        retrigger(node, 'm-bump');
      }
    });
  };

  // the round's result card: who won, which row is yours, each row's team
  HUD.prototype.markEndCard = function (body, data) {
    var card = el('endcard');
    if (card) card.setAttribute('data-winner', data.winner || '');
    var heading = body.querySelector('h2');
    if (heading) heading.classList.add('m-win');
    var me = (global.BH && BH.user && BH.user.name) || '';
    var rows = body.querySelectorAll('tr');
    var scores = (data.scores || []).slice(0, 12);
    for (var i = 0; i < rows.length; i++) {
      var row = scores[i];
      if (!row) continue;
      if (row.team) rows[i].setAttribute('data-team', row.team);
      if (row.name === me) rows[i].classList.add('me');
    }
    if (modernUI()) this.modernEndCard(body, data);
  };

  /* modern: the card also says what the round meant to *you* -- whether
     your team won (the headline only names a colour), what the columns are,
     and anything you earned while it is up (a badge, Noogets). */
  HUD.prototype.modernEndCard = function (body, data) {
    var table = body.querySelector('table');
    if (table && !table.querySelector('thead')) {
      var head = document.createElement('thead');
      head.className = 'm-only';
      head.innerHTML = '<tr><th>Player</th><th>K / D</th><th>Score</th></tr>';
      table.insertBefore(head, table.firstChild);
    }
    var mine = this.client && this.client.myTeam;
    var heading = body.querySelector('h2');
    if (heading && data.winner && (mine === 'red' || mine === 'blue')) {
      var won = mine === data.winner;
      var kicker = document.createElement('div');
      kicker.className = 'm-only m-end-me ' + (won ? 'is-won' : 'is-lost');
      kicker.textContent = won ? 'Your team won!' : 'Your team lost — next round soon';
      heading.insertAdjacentElement('afterend', kicker);
    }
    var rewards = document.createElement('div');
    rewards.id = 'm-end-rewards';
    rewards.className = 'm-only m-end-rewards';
    body.appendChild(rewards);
    this._endCoins = 0;
  };
  // a badge or Noogets earned while the result is up: onto the card too
  HUD.prototype.noteReward = function (what) {
    var box = el('m-end-rewards'), card = el('endcard');
    if (!modernUI() || !box || !card || !card.classList.contains('on')) return;
    if (what.coins) {
      this._endCoins = (this._endCoins || 0) + what.coins;
      var coins = box.querySelector('.m-reward-coins');
      if (!coins) {
        coins = document.createElement('span');
        coins.className = 'm-reward m-reward-coins';
        box.insertBefore(coins, box.firstChild);
      }
      coins.textContent = '+' + this._endCoins.toLocaleString() + ' Noogets';
    }
    if (what.badge) {
      var chip = document.createElement('span');
      chip.className = 'm-reward m-reward-badge';
      chip.textContent = (what.badge.name || 'Badge') +
        (what.badge.tier_label ? ' · ' + what.badge.tier_label : '');
      box.appendChild(chip);
    }
  };
  var baseBadgeToast = HUD.prototype.badgeToast;
  HUD.prototype.badgeToast = function (msg) {
    this.noteReward({ badge: msg || {} });
    return baseBadgeToast.apply(this, arguments);
  };
  var baseSetCoins = HUD.prototype.setCoins;
  HUD.prototype.setCoins = function (value) {
    var was = this._coinsSeen;
    this._coinsSeen = value;
    if (typeof was === 'number' && value > was) this.noteReward({ coins: value - was });
    return baseSetCoins.apply(this, arguments);
  };

  /* Every [data-m-bind] key hint (the pause menu's camera key, the loading
     screen's tips) shows the player's own binding. */
  HUD.prototype.paintKeyHints = function () {
    var hints = document.querySelectorAll('[data-m-bind]');
    for (var i = 0; i < hints.length; i++) {
      var code = Settings.binds && Settings.binds[hints[i].getAttribute('data-m-bind')];
      hints[i].textContent = code ? Settings.keyLabel(code) : '–';
    }
  };

  /* The modern settings sheet's two tabs: Display & audio, Controls. */
  HUD.prototype.settingsTab = function (id) {
    var target = el(id);
    if (!target || target.classList.contains('on')) return;
    var other = id === 'helpbox' ? 'settings' : 'helpbox';
    if (id === 'helpbox') {
      this.bindNote('');
      this.buildKeybinds();
      this.syncSettings();
    } else {
      this.cancelBind();
    }
    target.classList.add('m-tabswap');
    this.show(other, false);
    this.show(id, true);
    clearTimeout(this._tabSwap);
    this._tabSwap = setTimeout(function () { target.classList.remove('m-tabswap'); }, 420);
    var tab = target.querySelector('.m-settab[aria-selected="true"]');
    if (tab) { try { tab.focus({ preventScroll: true }); } catch (e) { tab.focus(); } }
  };

  /* Where the objective panel ends: its height changes with the world (an
     event world's progress bars, Last Light's two-line wave), so the pieces
     that hang under it (the role chip, the Tank's bar, the banners, the Tab
     board) are placed from --m-obj-bottom rather than a guess. */
  var baseUpdateObjective = HUD.prototype.updateObjective;
  HUD.prototype.updateObjective = function (state) {
    var out = baseUpdateObjective.apply(this, arguments);
    this.measureObjective();
    this.markClock(state);
    return out;
  };
  /* The round's last half minute: the clock turns amber, its last ten
     seconds rose (modern).  Only a clock that is really running down: not
     setup, not a survival wave, not overtime. */
  HUD.prototype.markClock = function (state) {
    var panel = el('objective');
    if (!panel) return;
    var left = state && state.time_left;
    var running = typeof left === 'number' && left > 0 && !state.overtime && !state.setup_left &&
      (!state.aphase || state.aphase === 'active') && this.client.world.mode !== 'survival';
    var clock = !running || !modernUI() ? '' : (left <= 10.5 ? 'final' : (left <= 30.5 ? 'low' : ''));
    if (clock) panel.setAttribute('data-clock', clock);
    else panel.removeAttribute('data-clock');
  };
  /* You got them: the name pops under the crosshair for a moment (modern). */
  HUD.prototype.confirmKill = function (data) {
    if (!modernUI()) return;
    var host = document.querySelector('#game-root .hud');
    if (!host) return;
    var old = el('m-confirm');
    if (old) old.remove();
    var chip = document.createElement('div');
    chip.id = 'm-confirm';
    chip.className = 'm-only' + (data.hs ? ' is-star' : '');
    chip.setAttribute('aria-hidden', 'true');
    chip.innerHTML = '<i></i><span class="n-' + this.escape(data.vteam || 'blue') + '">' + this.escape(data.v) + '</span>';
    host.appendChild(chip);
    clearTimeout(this._confirmTimer);
    this._confirmTimer = setTimeout(function () { if (chip.parentNode) chip.remove(); }, 1500);
  };
  HUD.prototype.measureObjective = function (force) {
    if (!modernUI()) return;
    var panel = el('objective'), root = el('game-root');
    if (!panel || !root) return;
    // a state message can arrive many times a second: a look every 400ms
    // is plenty for a panel that changes height a few times a round
    var now = Date.now();
    if (!force && now - (this._objMeasured || 0) < 400) return;
    this._objMeasured = now;
    var bottom = Math.round(panel.offsetTop + panel.offsetHeight);
    if (!bottom || bottom === this._objBottom) return;
    this._objBottom = bottom;
    root.style.setProperty('--m-obj-bottom', bottom + 'px');
  };

  /* A player who turns the render scale down is telling us the machine is
     working hard: the modern HUD then drops its live backdrop blur (every
     glass panel re-blurs the moving 3D view each frame) for plainer glass. */
  HUD.prototype.markLite = function () {
    var root = el('game-root');
    if (!root) return;
    if (Settings.renderScale < 0.75) root.setAttribute('data-m-lite', '');
    else root.removeAttribute('data-m-lite');
  };

  /* The frame counter is a tool, not part of the game: the modern HUD shows
     it only when Display & audio's "Show FPS" is on (on by default for the
     site's admins).  Classic shows it as it always has. */
  HUD.prototype.markFps = function () {
    var root = el('game-root');
    if (!root) return;
    if (Settings.showFps) root.setAttribute('data-m-fps', '');
    else root.removeAttribute('data-m-fps');
  };

  HUD.prototype.initModern = function () {
    var self = this;
    this.paintKeyHints();
    fillRanges();
    var ranges = document.querySelectorAll('.menu input[type=range]');
    for (var i = 0; i < ranges.length; i++) {
      ranges[i].addEventListener('input', function () { fillRange(this); self.markLite(); });
    }
    this.markLite();
    this.markFps();
    var fps = el('set-fps');
    if (fps) {
      fps.addEventListener('change', function () {
        Settings.showFps = fps.checked;
        Settings.save({ account: false });
        self.markFps();
      });
    }

    // Interface: the Modern HUD switch -- the M button's job, in the round
    var uiSwitch = el('set-modern');
    if (uiSwitch) {
      uiSwitch.checked = modernUI();
      uiSwitch.addEventListener('change', function () {
        var ui = uiSwitch.checked ? 'modern' : 'classic';
        if (global.BHUI) global.BHUI.set(ui, { from: uiSwitch });
        else document.documentElement.setAttribute('data-ui', ui);
      });
    }

    // The menus keep the keyboard's place (modern): into a settings screen,
    // focus lands on its selected tab; back out, on the row that opened it;
    // and Esc inside one is Back, not "close every menu and resume".
    var openers = { settings: 'btn-settings', helpbox: 'btn-help' };
    function focusOn(node) {
      if (!node) return;
      try { node.focus({ preventScroll: true }); } catch (e) { node.focus(); }
    }
    function focusTab(id) {
      var sheet = el(id);
      focusOn(sheet && sheet.querySelector('.m-settab[aria-selected="true"]'));
    }
    function backToPause(sheet) {
      self.cancelBind();
      self.show(sheet, false);
      self.show('pause', true);
      focusOn(el(openers[sheet]));
    }
    Object.keys(openers).forEach(function (sheet) {
      var opener = el(openers[sheet]);
      if (opener) opener.addEventListener('click', function () { if (modernUI()) focusTab(sheet); });
    });
    [['btn-settings-close', 'settings'], ['btn-help-close', 'helpbox']].forEach(function (pair) {
      var button = el(pair[0]);
      if (button) button.addEventListener('click', function () { if (modernUI()) focusOn(el(openers[pair[1]])); });
    });
    var helpbox = el('helpbox');
    if (helpbox) {
      helpbox.addEventListener('click', function (event) {
        if (modernUI() && event.target === helpbox) focusOn(el('btn-help'));
      });
    }
    // capture, on the window: ahead of the client's own Esc (pause/resume)
    global.addEventListener('keydown', function (event) {
      if (event.key !== 'Escape' || !modernUI() || self.awaitingBind) return;
      var sheet = ['settings', 'helpbox'].filter(function (id) {
        var node = el(id);
        return node && node.classList.contains('on');
      })[0];
      if (!sheet) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      backToPause(sheet);
    }, true);

    // the settings tabs (modern-only markup), with the arrow keys too
    var tabs = document.querySelectorAll('[data-m-tab]');
    Array.prototype.forEach.call(tabs, function (tab) {
      tab.addEventListener('click', function () { self.settingsTab(tab.getAttribute('data-m-tab')); });
      tab.addEventListener('keydown', function (event) {
        if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
        event.preventDefault();
        self.settingsTab(tab.getAttribute('data-m-tab') === 'helpbox' ? 'settings' : 'helpbox');
      });
    });

    // the objective changes height mid-round (an event world's bars arrive
    // at GO, Last Light's wave line wraps): what hangs under it follows at
    // once, not at the next measured state message
    var objective = el('objective');
    if (objective && global.ResizeObserver) {
      new global.ResizeObserver(function () { self.measureObjective(true); }).observe(objective);
    }

    // the ping's quality, for the signal bars beside it
    var ping = el('ping-badge');
    if (ping && global.MutationObserver) {
      var grade = function () {
        var ms = parseInt(ping.textContent, 10);
        if (isNaN(ms)) { ping.removeAttribute('data-q'); return; }
        ping.setAttribute('data-q', ms < 100 ? 'good' : (ms < 200 ? 'ok' : 'bad'));
      };
      new MutationObserver(grade).observe(ping, { childList: true, characterData: true, subtree: true });
      grade();
    }

    // the look switched mid-round: settle into it
    document.addEventListener('bh:uichange', function () {
      var modern = modernUI();
      if (uiSwitch) uiSwitch.checked = modern;
      var helpbox = el('helpbox');
      if (helpbox && helpbox.classList.contains('on')) { self.cancelBind(); self.buildKeybinds(); }
      self.paintKeyHints();   // the key names follow the look ("L Shift" / "Shift L")
      var prompt = el('prompt');
      if (prompt && prompt.classList.contains('on') && prompt._mRaw) {
        prompt._mShown = null;
        self.setPrompt(prompt._mRaw);
      }
      if (modern) { self._objBottom = 0; self.measureObjective(true); }
      var root = el('game-root');
      if (root && modern && motionOK()) {
        retrigger(root, 'm-reskin');
        clearTimeout(self._reskin);
        self._reskin = setTimeout(function () { root.classList.remove('m-reskin'); }, 600);
      }
    });
  };
  /* The phone card's "Save it for my computer" (modern): the world goes into
     the player's Favourites, so it is waiting for them on the home page when
     they sign in on a computer.  The site's favourite call toggles, so an
     answer of "not a favourite" (it already was one, and this just took it
     off) is asked once more -- the end state is always "saved". */
  function saveForLater(button) {
    var id = button.getAttribute('data-m-save');
    if (!id || button.getAttribute('aria-busy') === 'true' || button.classList.contains('is-saved')) return;
    var label = button.querySelector('span');
    button.setAttribute('aria-busy', 'true');
    function ask() {
      return fetch('/api/worlds/favourite', {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch',
                   'X-CSRF-Token': (global.BH && global.BH.csrf) || '' },
        body: JSON.stringify({ world_id: id })
      }).then(function (r) { return r.json(); });
    }
    ask().then(function (res) {
      return res && res.ok && res.favourite === false ? ask() : res;
    }).then(function (res) {
      button.removeAttribute('aria-busy');
      if (!res || !res.ok || !res.favourite) throw new Error('not saved');
      button.classList.add('is-saved');
      if (label) label.textContent = 'Saved — it’s in your Favourites';
    }).catch(function () {
      button.removeAttribute('aria-busy');
      if (label) label.textContent = 'Could not save it — tap to try again';
    });
  }
  document.addEventListener('click', function (event) {
    var button = event.target && event.target.closest && event.target.closest('[data-m-save]');
    if (button) saveForLater(button);
  });
  /* ---- end hud: modern hooks ---- */

  global.HUD = HUD;
})(window);
