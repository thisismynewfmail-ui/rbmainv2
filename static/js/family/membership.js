/* The membership page (templates/family/membership.html).

   Plan buttons are ordinary form posts to /parent-membership/checkout, so
   they work with no script at all; this only stops a double click starting
   two checkouts, copies the order number, and -- straight back from Stripe,
   before the webhook has landed -- waits for the membership to show up. */
(function (global) {
  'use strict';
  var FAM = global.FAM || {};
  var boot = FAM.boot || {};
  var doc = document;

  /* one click, one checkout */
  Array.prototype.forEach.call(doc.querySelectorAll('form[data-plan], .mb-manage'), function (form) {
    form.addEventListener('submit', function (event) {
      if (form.getAttribute('data-sent')) { event.preventDefault(); return; }
      form.setAttribute('data-sent', '1');
      var button = form.querySelector('button');
      if (button) { button.classList.add('is-busy'); button.setAttribute('aria-busy', 'true'); }
      var plan = form.getAttribute('data-plan');
      if (plan && FAM.track) {
        var value = (boot.plans || {})[plan] || {};
        FAM.track('InitiateCheckout', { content_name: 'family_' + plan,
          value: value.value, currency: value.currency });
      }
      // if the browser is sent back here (the back button), let them retry
      global.setTimeout(function () {
        form.removeAttribute('data-sent');
        if (button) { button.classList.remove('is-busy'); button.removeAttribute('aria-busy'); }
      }, 8000);
    });
  });

  /* the order number copies on a click */
  Array.prototype.forEach.call(doc.querySelectorAll('[data-copy]'), function (el) {
    el.addEventListener('click', function () {
      var text = el.getAttribute('data-copy');
      var done = function () {
        el.classList.add('is-copied');
        if (FAM.toast) FAM.toast('Order number copied', 'good', 1600);
        global.setTimeout(function () { el.classList.remove('is-copied'); }, 1400);
      };
      if (global.navigator.clipboard && global.navigator.clipboard.writeText) {
        global.navigator.clipboard.writeText(text).then(done, function () {});
      }
    });
  });

  /* the ad campaign's conversion: once per order, not on every reload */
  if (boot.event && FAM.track) {
    var key = 'bh.mb.event.' + boot.event.name + '.' + (boot.event.params || {}).content_name;
    var seen = false;
    try { seen = !!global.sessionStorage.getItem(key); global.sessionStorage.setItem(key, '1'); } catch (e) {}
    if (!seen) FAM.track(boot.event.name, boot.event.params || {});
  }

  /* straight back from Stripe: wait for the membership to arrive */
  if (boot.confirming && FAM.get) {
    var started = Date.now();
    var poll = function () {
      FAM.get('/api/family/membership').then(function (res) {
        if (res && res.ok && res.has_access) { global.location.reload(); return; }
        next();
      }, next);
    };
    var next = function () {
      var waited = Date.now() - started;
      if (waited > 15000) { var slow = doc.getElementById('mb-slow'); if (slow) slow.hidden = false; }
      if (waited < 90000) global.setTimeout(poll, waited < 20000 ? 2000 : 5000);
    };
    global.setTimeout(poll, 1500);
  }
})(window);
