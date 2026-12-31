(function (global) {
  var T = global.Textures, TAU = Math.PI * 2;
  function rnd(seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; }
  // jelly: soft light rim, bubbles, a caustic or two -- printed over the part's own colour
  T.registerPainter('gel_a', function (ctx) {
    var r = rnd(77);
    ctx.clearRect(0, 0, 128, 128);
    var g = ctx.createLinearGradient(0, 0, 0, 128);
    g.addColorStop(0, 'rgba(255,255,255,0.30)'); g.addColorStop(0.25, 'rgba(255,255,255,0.08)');
    g.addColorStop(0.7, 'rgba(0,30,60,0.0)'); g.addColorStop(1, 'rgba(0,30,70,0.30)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 16; i++) {
      var x = 8 + r() * 112, y = 8 + r() * 112, s = 2 + r() * r() * 9;
      ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.arc(x, y, s, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(x, y, s, 0, TAU); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.beginPath(); ctx.arc(x - s * 0.35, y - s * 0.35, Math.max(0.8, s * 0.22), 0, TAU); ctx.fill();
    }
  });
})(window);
