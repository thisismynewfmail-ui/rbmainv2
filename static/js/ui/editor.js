/* Edit Profile and Edit Avatar: the menu down the left, and the profile's Save.

   Both editors list every section of both pages.  A section on this page
   switches in place -- the others hide, and the address bar takes its #name,
   so Back, a reload and a shared link all land on it -- while a section on the
   other page is an ordinary link.  Without this script the sections simply
   stack, one under another, and the form posts the old way.

   The counts in the menu (badges shown, items pinned, hotbar slots filled)
   follow what is on screen as it changes.

   Edit Profile has one Save for all four of its sections.  This saves it
   without leaving the page, says when there is something unsaved, keeps your
   changes if you move on to another part of the editor, and warns before you
   leave the editor any other way.  Cancel is the one way to throw them out.
   Edit Avatar saves every click as it happens, so it needs none of that. */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    var root = document.getElementById('ed');
    if (!root) return;

    var sections = {};
    root.querySelectorAll('[data-ed-section]').forEach(function (sec) {
      sections[sec.dataset.edSection] = sec;
    });
    var nav = document.getElementById('ed-nav');
    var main = root.querySelector('.ed-main');
    var links = Array.prototype.slice.call(root.querySelectorAll('[data-ed-link]'));
    var fallback = root.dataset.edDefault;
    var baseTitle = document.title;
    var current = null;
    var reduceMotion = window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    root.classList.add('ed-js');

    // ------------------------------------------------------------ sections
    function here(link) {
      // a link to a section of this page, as opposed to the other editor's
      return link.pathname === location.pathname && !!sections[link.dataset.edLink];
    }

    function fromHash() {
      var name = (location.hash || '').replace(/^#/, '');
      try { name = decodeURIComponent(name); } catch (e) { /* leave it */ }
      return sections[name] ? name : null;
    }

    function keepTabInView(link, instant) {
      // the folded (phone) menu scrolls sideways; never the page itself
      if (!nav || nav.scrollWidth <= nav.clientWidth + 1) return;
      var left = link.offsetLeft - (nav.clientWidth - link.offsetWidth) / 2;
      nav.scrollTo({ left: Math.max(0, left),
                     behavior: instant || reduceMotion ? 'auto' : 'smooth' });
    }

    function folded() {
      // the menu spans the page above the sections (a phone), rather than
      // standing beside them
      return !!(nav && main) &&
        nav.getBoundingClientRect().right > main.getBoundingClientRect().left + 1;
    }

    function bringIntoView(name) {
      // Beside the menu, every section starts at the top of the editor: go
      // back up to it if the page has been scrolled past.  Under the folded
      // menu a section can start well down the page (under the character,
      // on Edit Avatar), so go to its heading, just under the row of tabs.
      var target = root;
      var gap = 8;
      if (folded()) {
        target = sections[name];
        gap = nav.offsetHeight + 8;
      }
      var box = target.getBoundingClientRect();
      var top = box.top + window.pageYOffset - gap;
      if (window.pageYOffset > top || (target !== root && box.top > window.innerHeight * 0.6)) {
        window.scrollTo({ top: top, behavior: reduceMotion ? 'auto' : 'smooth' });
      }
    }

    function show(name, scroll) {
      if (!sections[name]) name = fallback;
      if (!sections[name]) return;
      var changed = name !== current;
      Object.keys(sections).forEach(function (key) { sections[key].hidden = key !== name; });
      links.forEach(function (link) {
        var on = here(link) && link.dataset.edLink === name;
        link.classList.toggle('on', on);
        if (on) {
          link.setAttribute('aria-current', 'page');
          keepTabInView(link, !scroll);
        } else {
          link.removeAttribute('aria-current');
        }
      });
      current = name;
      document.title = sections[name].dataset.edLabel + ' · ' + baseTitle;
      if (changed && scroll) bringIntoView(name);
      if (changed) {
        document.dispatchEvent(new CustomEvent('ed:section', { detail: { name: name } }));
      }
    }

    show(fromHash() || fallback, false);
    window.addEventListener('popstate', function () { show(fromHash() || fallback, true); });
    window.addEventListener('hashchange', function () { show(fromHash() || fallback, true); });

    // ---------------------------------------------------------- the counts
    function setCount(key, used, of) {
      var el = root.querySelector('[data-ed-count="' + key + '"]');
      if (!el || !of) return;
      el.textContent = used + '/' + of;
      el.classList.toggle('full', used >= of);
    }

    // The pinned items and badge showcase are drawn on this page as they
    // change, so they are counted after any drag or click.  The hotbar is
    // the server's: it is counted when avatar_editor.js has drawn its reply.
    function recount() {
      var badgeSlots = root.querySelectorAll('#badge-slots [data-badge-slot]');
      if (badgeSlots.length) {
        setCount('badges', root.querySelectorAll('#badge-slots .bi-slot.filled').length,
                 badgeSlots.length);
      }
      var pinSlots = root.querySelectorAll('#pin-preview [data-pin-slot]');
      if (pinSlots.length) {
        setCount('pins', root.querySelectorAll('#pin-preview .pinslot.filled').length,
                 pinSlots.length);
      }
    }
    document.addEventListener('bh:hotbar', function () {
      var hotSlots = root.querySelectorAll('[data-hotslot]');
      setCount('hotbar', root.querySelectorAll('.hotslot.filled').length, hotSlots.length);
    });

    // ------------------------------------------- the face in the title strip
    // On Edit Avatar it follows the character: avatar_editor.js says when
    // the server has a new look, and the little portrait is drawn again.
    var face = document.getElementById('ed-face');
    var faceTimer = null;
    document.addEventListener('bh:avatar', function () {
      if (!face || !window.Thumbs || !window.BH || !BH.user) return;
      clearTimeout(faceTimer);
      faceTimer = setTimeout(function () {
        delete Thumbs.imageCache['avatar:' + BH.user.name];
        Thumbs.renderAvatarFor(face, BH.user.name);
      }, 350);
    });

    // ------------------------------------------------- Edit Profile's Save
    var form = document.getElementById('profile-editor');
    var bar = document.getElementById('ed-savebar');
    var saveButton = document.getElementById('ed-save');
    var state = document.getElementById('ed-save-state');
    var clean = null;           // the form as it was last saved
    var said = '';              // what the last save said, until the next change
    var saving = null;
    var leaving = false;

    function values() {
      var out = {};
      new FormData(form).forEach(function (value, key) { out[key] = value; });
      return out;
    }

    function snapshot(fields) {
      var out = {};
      Object.keys(fields).forEach(function (key) {
        if (key !== 'csrf') out[key] = fields[key];
      });
      return JSON.stringify(out);
    }

    function dirty() {
      return !!form && clean !== null && snapshot(values()) !== clean;
    }

    function paintState(text) {
      if (!bar) return;
      var unsaved = dirty();
      if (text) said = text;
      if (unsaved) said = '';
      bar.classList.toggle('is-dirty', unsaved);
      var line = unsaved ? 'You have unsaved changes.' : said;
      if (state.textContent !== line) state.textContent = line;
    }

    function checkSoon() {
      setTimeout(function () { recount(); paintState(); }, 0);
    }

    // What the server kept of each field this form sent.  It is not always
    // what was sent: a child's About Me comes back with contact details
    // masked, privacy can be held to a grown-up's rules, an item no longer
    // owned is not pinned, and the pins and badges close up their gaps.
    function keptOf(res, sent) {
      var kept = {};
      Object.keys(sent).forEach(function (name) {
        var slot = /^(pin|badge)_(\d+)$/.exec(name);
        var value;
        if (name === 'blurb' || name === 'location') value = res[name];
        else if (name.indexOf('privacy_') === 0) value = (res.privacy || {})[name.slice(8)];
        else if (slot && slot[1] === 'pin' && res.pinned) value = res.pinned[+slot[2]] || 0;
        else if (slot && slot[1] === 'badge' && res.badges) value = res.badges[+slot[2]] || '';
        if (value !== undefined && value !== null) kept[name] = String(value);
      });
      return kept;
    }

    function save() {
      if (saving) return saving;
      var sent = values();
      saveButton.disabled = true;
      saveButton.textContent = 'Saving…';
      saving = Site.post(form.getAttribute('action'), sent).then(function (res) {
        if (!res || !res.ok) {
          Site.toast((res && res.error) || 'Your profile could not be saved.', 'bad');
          return false;
        }
        // Show what was kept.  A field changed while the save was on its
        // way keeps the newer change, which is still to be saved.
        var kept = keptOf(res, sent);
        var saved = {};
        var redraw = false;
        Object.keys(sent).forEach(function (name) {
          var keep = Object.prototype.hasOwnProperty.call(kept, name);
          saved[name] = keep ? kept[name] : sent[name];
          var field = form.elements[name];
          if (!keep || !field || field.value !== sent[name] || field.value === kept[name]) return;
          field.value = kept[name];
          redraw = true;
        });
        if (redraw) {
          // the About Me count, and the pinned and badge slots, follow suit
          if (form.elements.blurb) {
            form.elements.blurb.dispatchEvent(new Event('input', { bubbles: true }));
          }
          document.dispatchEvent(new CustomEvent('ed:saved'));
        }
        clean = snapshot(saved);
        paintState('Saved. Your profile is up to date.');
        Site.toast('Profile saved.');
        return true;
      }).catch(function () {
        Site.toast('Could not reach the server. Your changes are still here; try again.', 'bad');
        return false;
      }).then(function (ok) {
        saving = null;
        saveButton.disabled = false;
        saveButton.textContent = 'Save profile';
        paintState();
        return ok;
      });
      return saving;
    }

    if (form && bar && saveButton && state && window.fetch && window.Site) {
      // after profile_edit.js has drawn the slots from the saved values
      setTimeout(function () { clean = snapshot(values()); recount(); }, 0);
      form.addEventListener('submit', function (event) {
        event.preventDefault();
        save();
      });
      form.addEventListener('input', checkSoon);
      form.addEventListener('change', checkSoon);
      // the slots are written by drags and clicks, which fire no input event
      document.addEventListener('pointerup', checkSoon);
      document.addEventListener('click', checkSoon);
      document.addEventListener('keyup', checkSoon);
      window.addEventListener('beforeunload', function (event) {
        if (leaving || !dirty()) return;
        event.preventDefault();
        event.returnValue = '';
      });
    }

    // ------------------------------------------------------- About me count
    var blurbField = document.getElementById('blurb');
    var blurbCount = document.getElementById('blurb-count');
    if (blurbField && blurbCount) {
      var max = parseInt(blurbField.getAttribute('maxlength'), 10) || 400;
      var countBlurb = function () {
        var used = blurbField.value.length;
        blurbCount.textContent = used + '/' + max;
        blurbCount.classList.toggle('near', used >= max * 0.9 && used < max);
        blurbCount.classList.toggle('full', used >= max);
      };
      blurbField.addEventListener('input', countBlurb);
      countBlurb();
    }

    // ------------------------------------------------------------ the links
    root.addEventListener('click', function (event) {
      var link = event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.button !== 0 ||
          event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
          link.target === '_blank') return;
      if (link.dataset.edLink && here(link)) {
        event.preventDefault();
        if (link.dataset.edLink !== current) {
          history.pushState(null, '', '#' + link.dataset.edLink);
        }
        show(link.dataset.edLink, true);
        return;
      }
      if (link.id === 'ed-cancel') {
        leaving = true;           // Cancel means "throw my changes away"
        return;
      }
      if (!dirty()) return;
      // anywhere else in the editor: keep the changes, then go
      event.preventDefault();
      save().then(function (ok) {
        if (!ok) return;
        leaving = true;
        window.location.href = link.href;
      });
    });
  });
})();
