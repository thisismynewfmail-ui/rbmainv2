/* Messages, the modern phone's way (the inbox, a conversation, the composer).

   The pages are ordinary server-rendered pages that work without this file;
   in the modern look this adds what a chat app has:

     the inbox      a search over the conversations, and the friends row
     a conversation the reply bar sends in place (no reload), new messages
                    from the other side arrive while the page is open, the
                    newest message is in view, and the bar rides above the
                    on-screen keyboard
     the composer   a friend's face fills in "To"

   Everything it touches is .m-only markup, so the classic look is
   untouched; the parts that would change a classic page (scrolling, the live
   arrivals) check for the modern look first. */
(function () {
  'use strict';
  var doc = document;
  var root = doc.documentElement;

  function modern() { return root.getAttribute('data-ui') === 'modern'; }
  function phone() { return window.matchMedia && window.matchMedia('(max-width: 860px)').matches; }
  function reduced() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  function toast(text, kind) { if (window.Site && Site.toast) Site.toast(text, kind); }
  function esc(text) {
    return window.Site && Site.escape ? Site.escape(text)
      : String(text).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; });
  }

  // ------------------------------------------------------------ the inbox
  function initInbox() {
    var input = doc.querySelector('[data-mb-filter]');
    if (!input) return;
    var rows = Array.prototype.slice.call(doc.querySelectorAll('.mb-page .msgrow[data-who]'));
    var none = doc.querySelector('.mb-nohit');
    var write = none && none.querySelector('[data-mb-write]');
    input.addEventListener('input', function () {
      var q = input.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (row) {
        var hit = !q || row.getAttribute('data-who').toLowerCase().indexOf(q) !== -1;
        row.hidden = !hit;
        if (hit) shown++;
      });
      if (none) {
        none.hidden = shown > 0;
        if (write) write.href = '/messages/compose' + (q ? '?to=' + encodeURIComponent(input.value.trim()) : '');
      }
    });
  }

  // --------------------------------------------------------- the composer
  function initCompose() {
    var to = doc.getElementById('compose-to');
    var picks = doc.querySelectorAll('[data-pick-to]');
    if (!to || !picks.length) return;
    function mark() {
      var name = to.value.trim().toLowerCase();
      for (var i = 0; i < picks.length; i++) {
        picks[i].classList.toggle('on', picks[i].getAttribute('data-pick-to').toLowerCase() === name);
      }
    }
    for (var i = 0; i < picks.length; i++) {
      picks[i].addEventListener('click', function (event) {
        event.preventDefault();
        to.value = this.getAttribute('data-pick-to');
        mark();
        var body = doc.getElementById('compose-body');
        if (body) body.focus();
      });
    }
    to.addEventListener('input', mark);
  }

  // ------------------------------------------------------- a conversation
  function initThread() {
    var thread = doc.querySelector('[data-chat-thread]');
    var form = doc.querySelector('[data-chat-composer]');
    if (!thread) return;
    var other = thread.getAttribute('data-chat-with') || '';

    function lastId() {
      var bubbles = thread.querySelectorAll('.bubble[data-id]');
      var max = 0;
      for (var i = 0; i < bubbles.length; i++) max = Math.max(max, parseInt(bubbles[i].getAttribute('data-id'), 10) || 0);
      return max;
    }
    function toBottom(smooth) {
      if (!modern() || !phone()) return;
      window.scrollTo({ top: doc.documentElement.scrollHeight, behavior: smooth && !reduced() ? 'smooth' : 'auto' });
    }
    function bubble(row) {
      var div = doc.createElement('div');
      div.className = 'bubble ' + (row.mine ? 'me' : 'them') + ' is-new';
      if (row.id) div.setAttribute('data-id', row.id);
      div.innerHTML = esc(row.body) + '<span class="stamp">' +
        esc(row.created_at && window.Site && Site.ago ? Site.ago(row.created_at) : 'just now') + '</span>';
      thread.appendChild(div);
      return div;
    }

    // the newest message in view as the page opens (after the layout and
    // the avatar canvases have settled)
    toBottom(false);
    window.addEventListener('load', function () { toBottom(false); });

    // ---- new messages from the other side, while the page is open
    var polling = 0;
    function poll() {
      if (!modern() || doc.hidden || !window.Site || !Site.get || !other) return;
      Site.get('/api/messages/thread?with=' + encodeURIComponent(other)).then(function (res) {
        if (!res || !res.ok || !res.rows) return;
        var after = lastId();
        var fresh = res.rows.filter(function (row) { return row.id > after; });
        if (!fresh.length) return;
        var nearEnd = window.innerHeight + window.scrollY >= doc.documentElement.scrollHeight - 160;
        fresh.forEach(bubble);
        if (nearEnd) toBottom(true);
        if (window.Site && Site.refreshCounts) Site.refreshCounts();
      }).catch(function () {});
    }
    polling = window.setInterval(poll, 6000);
    doc.addEventListener('visibilitychange', function () { if (!doc.hidden) poll(); });

    if (!form) return;
    var text = form.querySelector('textarea');
    var send = form.querySelector('.mt-send');
    var sending = false;

    function grow() {
      text.style.height = 'auto';
      text.style.height = Math.min(text.scrollHeight, 132) + 'px';
      if (send) send.disabled = !text.value.trim() || sending;
    }
    text.addEventListener('input', grow);
    grow();
    // a desktop keyboard sends with Enter (Shift+Enter: a new line); a
    // phone's Enter is a new line, and the round button sends
    text.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' && !event.shiftKey && !phone()) {
        event.preventDefault();
        if (form.requestSubmit) form.requestSubmit(); else form.dispatchEvent(new Event('submit', { cancelable: true }));
      }
    });
    text.addEventListener('focus', function () { window.setTimeout(function () { toBottom(true); }, 300); });

    form.addEventListener('submit', function (event) {
      if (!window.Site || !Site.post) return;           // the plain form, then
      event.preventDefault();
      var body = text.value.trim();
      if (!body || sending) return;
      sending = true;
      grow();
      var data = {
        to: form.querySelector('[name="to"]').value,
        subject: form.querySelector('[name="subject"]').value,
        body: body
      };
      var pending = bubble({ mine: true, body: body });
      pending.classList.add('is-sending');
      text.value = '';
      grow();
      toBottom(true);
      Site.post('/api/messages/send', data).then(function (res) {
        sending = false;
        if (!res || !res.ok) {
          pending.remove();
          text.value = body;
          grow();
          toast((res && res.error) || 'That did not send. Try again.', 'bad');
          return;
        }
        pending.classList.remove('is-sending');
        if (res.id) pending.setAttribute('data-id', res.id);
        grow();
      }).catch(function () {
        sending = false;
        pending.remove();
        text.value = body;
        grow();
        toast('You seem to be offline. Your message is still there.', 'bad');
      });
    });

    // ---- the reply bar rides above the on-screen keyboard: the keyboard
    // covers the bottom of the window without resizing it, and only the
    // visual viewport knows how much of it is left
    var vv = window.visualViewport;
    if (vv) {
      var seat = function () {
        var covered = Math.max(0, window.innerHeight - vv.height - vv.offsetTop);
        root.style.setProperty('--m-kb', (covered > 60 ? covered : 0) + 'px');
        root.classList.toggle('m-kb-up', covered > 60);
      };
      vv.addEventListener('resize', seat);
      vv.addEventListener('scroll', seat);
      seat();
    }
  }

  function init() {
    initInbox();
    initCompose();
    initThread();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})();
