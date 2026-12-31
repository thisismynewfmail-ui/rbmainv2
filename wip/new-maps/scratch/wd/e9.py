edits = [
('''    def drop(self, player: Player) -> None:
        """The floor has gone from under ``player``.  A person falls by
        themselves (their browser has heard); a bot's body has to be told."""
        moment = engine.now()
        player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + 3.0)
        brain = player.brain
        if brain is None or not player.alive:
            return
        brain.waypoints = []
        self._replan(brain)
        brain.airborne = True
        brain.vy = min(brain.vy, -1.0)
''',
'''    def drop(self, player: Player) -> None:
        """The floor has gone from under ``player``: straight down with them.
        (Nobody steers for the first of it: a body steps up onto a rim it has
        fallen less than a step below, and would be back on the edge.)  A
        person's own browser does the falling; a bot's body has to be told."""
        moment = engine.now()
        player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + 3.0)
        brain = player.brain
        if not player.alive:
            return
        if brain is None:
            player.send({"t": "wdx", "k": "fall", "for": 0.45})
            return
        player.extra["wd_held"] = max(player.extra.get("wd_held", 0.0), moment + 0.4)
        brain.waypoints = []
        self._replan(brain)
        brain.airborne = True
        brain.vy = min(brain.vy, -1.0)
'''),
]
