/* PAGE TURNER -- words (stand-in) */
(function () {
  'use strict';
  var PK = window.PK, PT = PK.PT = PK.PT || {};
  PT.words = function (R) {
    var W = { form: {} };
    W.pace = function () { return 1; }; W.flying = function () { return false; }; W.guard = function () { return false; };
    W.quiet = function () { return false; }; W.breaks = function () { return false; }; W.magnet = function () { return 0; };
    W.tall = function () { return 0; }; W.richer = function () { return 1; }; W.camBack = function () { return 1; }; W.camFov = function () { return 0; };
    W.update = function () {}; W.draw = function () {}; W.ribbons = function () {}; W.free = function () {};
    void R;
    return W;
  };
})();
