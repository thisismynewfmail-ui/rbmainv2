/* PAGE TURNER -- the story (stand-in) */
(function () {
  'use strict';
  var PK = window.PK, PT = PK.PT = PK.PT || {};
  PT.tale = function (R) {
    var A = {};
    A.start = A.update = A.draw = A.did = A.hurt = A.escaped = A.plot = A.cleared = A.chapter = A.cliff = A.free = function () {};
    A.again = function () { R.ctx.again(); };
    A.end = function () { R.over = true; R.ctx.finish({ score: R.points, won: false, lines: [['Pages', String(Math.floor(R.z / 50))]] }); };
    return A;
  };
  /* the brain that plays */
  PT.bot = function (R) {
    return { play: function () {
      var me = R.me, rows = [], i, r;
      for (i = 0; i < R.rows.length && rows.length < 6; i++) { r = R.rows[i]; if (!r.done && r.z > R.z + 1) rows.push(r); }
      if (!rows.length || R.over) return;
      var way = PT.solve(rows, me.lane * 4 + R.side * 2 + (me.y > 2 ? 1 : 0), { lanes: R.book.lanes, round: R.book.round, R: R, flip: 0.8 });
      if (!way) return;
      var s = way.steps[0], eta = R.eta(rows[0].z), fake = R.ctx.input.fake;
      if (s.lane !== me.lane) { if (eta < 0.42 + 0.16 * (Math.abs(s.lane - me.lane) - 1) && me.k >= 0.6) fake.swipe(s.lane < me.lane ? 'left' : 'right'); return; }
      if (s.side !== R.side) { if (eta < 0.24 && R.flipWait <= 0) fake.tap(); return; }
      if (s.act === PT.JUMP && eta < 0.30 && !me.air) fake.swipe('up');
      if (s.act === PT.SLIDE && eta < 0.26 && me.slide <= 0) fake.swipe('down');
    } };
  };
})();
