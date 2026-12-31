edits = [
('''     scoreHead() -> html  scoreRow(row) -> html  introInfo(msg) -> info
     thirdPerson() -> bool (your own body drawn, not the view model)
''',
'''     scoreHead() -> html  scoreRow(row) -> html  introInfo(msg) -> info
     drawSolid(renderer, key, spec, on, dt) -> drawn (a switchable solid seen
     on its way in or out; without it one is drawn while it is on)
     thirdPerson() -> bool (your own body drawn, not the view model)
'''),
('''  Arena.prototype.drawDynamic = function (renderer) {
    for (var key in this.dynamic) {
      if (!this.dynOn[key]) continue;
''',
'''  Arena.prototype.drawDynamic = function (renderer, dt) {
    for (var key in this.dynamic) {
      if (this.call('drawSolid', renderer, key, this.dynamic[key], !!this.dynOn[key], dt || 0)) continue;
      if (!this.dynOn[key]) continue;
'''),
('''    this.update(dt);
    this.drawDynamic(renderer);
''',
'''    this.update(dt);
    this.drawDynamic(renderer, dt);
'''),
('''     result, dt)  canFire(stats)  isCustom(stats)
''',
'''     result, dt)  canFire(stats)  isCustom(stats)
'''),
('''     self) -> parts  hidden(player) -> bool  nameTag(player) -> {colour, sub}
''',
'''     self) -> parts  hidden(player) -> bool  nameTag(player) -> {colour, sub,
     name, hide}
'''),
]
