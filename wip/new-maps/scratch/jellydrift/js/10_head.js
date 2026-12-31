(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  // the drift's colours (the .py's palette, for what is drawn here)
  var VIOLET = '#b06aff', INDIGO = '#7a5aff', PINK = '#ff6ac8', CYAN = '#6af0ff', PEARL = '#f6f0ff', MINT = '#8affe0',
      GOLD = '#ffe08a', CORAL = '#ff7a5a', NAVY = '#1c1450', TEAL = '#1f9aa8';
  // a jelly's four colours: its glass, the glass above that, its lights, its hem
  var JELLIES = [
    { c: VIOLET, c2: INDIGO, core: PINK, rim: CYAN },
    { c: PINK, c2: '#c85aff', core: GOLD, rim: '#ffb8e8' },
    { c: '#4ac8ff', c2: '#5a7aff', core: PEARL, rim: MINT },
    { c: '#f0e8ff', c2: '#c8d8ff', core: '#ff8ab8', rim: '#ffffff' },
    { c: MINT, c2: '#3ac8c8', core: '#fff4a8', rim: '#c8fff0' }
  ];
  // what everything washes through while the bloom is on
  var WASH = ['#ff6ac8', '#c86aff', '#7a7aff', '#4ac8ff', '#5affd8', '#b8ff8a', '#ffe08a', '#ff9a7a'];

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function sm(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mixn(a, b, k) { return a + (b - a) * k; }
  function frac(x) { return x - Math.floor(x); }
  /* A bell's squeeze through its beat: a quick clench, a long letting go. */
  function squeeze(ph) { ph = frac(ph); return ph < 0.26 ? sm(ph / 0.26) : 1 - sm((ph - 0.26) / 0.74); }
  /* ``a`` toward ``b`` by k, in sixteen steps (each shade is worked out once). */
  var shades = {};
  function blend(a, b, k) {
    var q = Math.round(clamp(k, 0, 1) * 16);
    if (q <= 0) return a;
    if (q >= 16) return b;
    var key = a + b + q;
    if (shades[key]) return shades[key];
    var x = parseInt(a.slice(1), 16), y = parseInt(b.slice(1), 16), f = q / 16;
    var r = Math.round(mixn(x >> 16, y >> 16, f)), g = Math.round(mixn((x >> 8) & 255, (y >> 8) & 255, f)),
        c = Math.round(mixn(x & 255, y & 255, f));
    return (shades[key] = '#' + ((1 << 24) | (r << 16) | (g << 8) | c).toString(16).slice(1));
  }
  function wash(i, t) {
    var u = frac(i * 0.137 + t * 0.35) * WASH.length, k = Math.floor(u);
    return blend(WASH[k], WASH[(k + 1) % WASH.length], u - k);
  }
